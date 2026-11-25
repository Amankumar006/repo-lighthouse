"""
Read-only GitHub REST and GraphQL client over `gh api` with fail-fast mutation blocking
and automatic retries on transient errors.
"""

import json
import subprocess
import time
from typing import Any, Dict, List, Optional


class ReadOnlyViolationError(PermissionError):
    """Raised immediately if any mutating HTTP method or GraphQL mutation is attempted."""


class ReadOnlyGitHubClient:
    """Executes strictly read-only GitHub REST GET and GraphQL query calls via `gh api`."""

    def __init__(self, max_retries: int = 3, base_backoff: float = 1.5):
        self.max_retries = max_retries
        self.base_backoff = base_backoff
        self.api_calls = 0

    def get_rest(self, endpoint: str, paginate: bool = False) -> Any:
        """Issue a read-only REST GET request. Rejects non-GET paths."""
        if endpoint.startswith("POST ") or endpoint.startswith("PATCH ") or endpoint.startswith("PUT ") or endpoint.startswith("DELETE "):
            raise ReadOnlyViolationError(f"Mutating REST method blocked: {endpoint}")

        cmd = ["gh", "api", endpoint]
        if paginate:
            cmd.append("--paginate")

        raw = self._run_with_retry(cmd, endpoint, allow_404=True)
        if raw is None:
            return None
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # --paginate concatenates arrays/objects per line
            items: List[Any] = []
            for line in raw.splitlines():
                line = line.strip()
                if not line:
                    continue
                parsed = json.loads(line)
                if isinstance(parsed, list):
                    items.extend(parsed)
                else:
                    items.append(parsed)
            return items

    def graphql(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a read-only GraphQL query. Rejects GraphQL mutations."""
        stripped = query.lstrip().lower()
        if stripped.startswith("mutation") or "\nmutation" in stripped:
            raise ReadOnlyViolationError("GraphQL mutation blocked in read-only client.")

        cmd = ["gh", "api", "graphql", "-f", f"query={query}"]
        if variables:
            for k, v in variables.items():
                if isinstance(v, (int, bool)) or v is None:
                    cmd.extend(["-F", f"{k}={json.dumps(v)}"])
                else:
                    cmd.extend(["-f", f"{k}={v}"])

        raw = self._run_with_retry(cmd, "graphql", allow_404=False)
        parsed = json.loads(raw or "{}")
        if "errors" in parsed and not parsed.get("data"):
            raise RuntimeError(f"GraphQL error: {parsed['errors']}")
        return parsed.get("data", {})

    def _run_with_retry(self, cmd: List[str], label: str, allow_404: bool) -> Optional[str]:
        last_err = ""
        for attempt in range(self.max_retries + 1):
            self.api_calls += 1
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if res.returncode == 0:
                return res.stdout.strip()
            last_err = res.stderr.strip()
            if allow_404 and ("404" in last_err or "Not Found" in last_err):
                return None
            if any(transient in last_err for transient in ("502", "503", "504", "timeout", "rate limit", "EOF")):
                if attempt < self.max_retries:
                    time.sleep(self.base_backoff * (2 ** attempt))
                    continue
            raise RuntimeError(f"gh api failed on {label}: {last_err}")
        raise RuntimeError(f"gh api exhausted retries on {label}: {last_err}")
