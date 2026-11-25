"""
Read-only GitHub REST and GraphQL client over HTTPS (`urllib.request`, authorized via
`gh auth token` with automatic retry/backoff) with fail-fast mutation blocking.
"""

import json
import os
import re
import subprocess
import threading
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional


class ReadOnlyViolationError(PermissionError):
    """Raised immediately if any mutating HTTP method or GraphQL mutation is attempted."""


def _resolve_github_token() -> Optional[str]:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        return token.strip()
    try:
        out = subprocess.check_output(["gh", "auth", "token"], stderr=subprocess.DEVNULL, text=True)
        return out.strip() or None
    except Exception:
        return None


class ReadOnlyGitHubClient:
    """Executes strictly read-only GitHub REST GET and GraphQL query calls."""

    BASE_URL = "https://api.github.com"

    def __init__(self, max_retries: int = 4, base_backoff: float = 1.5, token: Optional[str] = None):
        self.max_retries = max_retries
        self.base_backoff = base_backoff
        self._token = token if token is not None else _resolve_github_token()
        self._lock = threading.Lock()
        self.api_calls = 0

    def _headers(self) -> Dict[str, str]:
        hdrs = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "repo-lighthouse-replay/1.0",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self._token:
            hdrs["Authorization"] = f"Bearer {self._token}"
        return hdrs

    def _http_request(
        self, url: str, method: str, data: Optional[bytes], label: str, allow_404: bool
    ) -> Optional[Dict[str, Any]]:
        if method not in ("GET", "POST") or (method == "POST" and not url.endswith("/graphql")):
            raise ReadOnlyViolationError(f"Non-read-only HTTP request blocked: {method} {url}")

        last_err = ""
        for attempt in range(self.max_retries + 1):
            with self._lock:
                self.api_calls += 1
            req = urllib.request.Request(url, data=data, headers=self._headers(), method=method)
            if data is not None:
                req.add_header("Content-Type", "application/json")
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    body = resp.read().decode("utf-8")
                    link_hdr = resp.headers.get("Link", "")
                    return {"body": body, "link": link_hdr}
            except urllib.error.HTTPError as e:
                err_body = ""
                try:
                    err_body = e.read().decode("utf-8", errors="replace")
                except Exception:
                    pass
                last_err = f"HTTP {e.code}: {err_body or e.reason}"
                if allow_404 and e.code == 404:
                    return None
                if e.code in (403, 429, 502, 503, 504):
                    retry_after = e.headers.get("Retry-After")
                    is_rate = e.code in (403, 429) and ("rate limit" in last_err.lower() or retry_after is not None)
                    if e.code in (429, 502, 503, 504) or is_rate:
                        if attempt < self.max_retries:
                            sleep_s = float(retry_after) if retry_after and retry_after.isdigit() else self.base_backoff * (2 ** attempt)
                            time.sleep(min(sleep_s, 60.0))
                            continue
                raise RuntimeError(f"GitHub API failed on {label}: {last_err}")
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                last_err = str(e)
                if attempt < self.max_retries:
                    time.sleep(self.base_backoff * (2 ** attempt))
                    continue
                raise RuntimeError(f"GitHub API transport failed on {label}: {last_err}")
        raise RuntimeError(f"GitHub API exhausted retries on {label}: {last_err}")

    def get_rest(self, endpoint: str, paginate: bool = False) -> Any:
        """Issue a read-only REST GET request. Rejects mutating paths."""
        stripped = endpoint.lstrip()
        if any(stripped.startswith(m) for m in ("POST ", "PATCH ", "PUT ", "DELETE ")):
            raise ReadOnlyViolationError(f"Mutating REST method blocked: {endpoint}")

        clean_ep = stripped.lstrip("/")
        if clean_ep.startswith("GET "):
            clean_ep = clean_ep[4:].lstrip("/")
        url: Optional[str] = f"{self.BASE_URL}/{clean_ep}" if not clean_ep.startswith("https://") else clean_ep

        if not paginate:
            res = self._http_request(url, "GET", None, endpoint, allow_404=True)
            if res is None:
                return None
            return json.loads(res["body"] or "null")

        pages: List[Any] = []
        while url:
            res = self._http_request(url, "GET", None, endpoint, allow_404=True)
            if res is None:
                return None if not pages else pages
            parsed = json.loads(res["body"] or "null")
            if isinstance(parsed, list):
                pages.extend(parsed)
            else:
                pages.append(parsed)
            m = re.search(r'<([^>]+)>;\s*rel="next"', res.get("link", ""))
            url = m.group(1) if m else None
        return pages

    def graphql(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a read-only GraphQL query. Rejects GraphQL mutations."""
        stripped = query.lstrip().lower()
        if stripped.startswith("mutation") or "\nmutation" in stripped:
            raise ReadOnlyViolationError("GraphQL mutation blocked in read-only client.")

        payload = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
        res = self._http_request(f"{self.BASE_URL}/graphql", "POST", payload, "graphql", allow_404=False)
        parsed = json.loads((res or {}).get("body") or "{}")
        if "errors" in parsed and not parsed.get("data"):
            raise RuntimeError(f"GraphQL error: {parsed['errors']}")
        return parsed.get("data", {})
