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
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional


class ReadOnlyViolationError(PermissionError):
    """Raised immediately if any mutating HTTP method or GraphQL mutation is attempted."""


def _assert_readonly_graphql(query: str) -> None:
    """Reject non-string, mutation, or subscription GraphQL operations at any boundary."""
    if not isinstance(query, str):
        raise ReadOnlyViolationError("GraphQL query must be a string in read-only client.")

    n = len(query)
    i = 0
    brace_depth = 0
    paren_depth = 0
    expecting_def_start = True

    while i < n:
        ch = query[i]

        # Ignored GraphQL tokens: Unicode BOM, commas, whitespace
        if ch == "\ufeff" or ch == "," or ch.isspace():
            i += 1
            continue

        # GraphQL line comment (# ... until newline)
        if ch == "#":
            while i < n and query[i] not in ("\n", "\r"):
                i += 1
            continue

        # Block string literal (""" ... """), skipping escaped \"""
        if query.startswith('"""', i):
            i += 3
            while i < n:
                if query.startswith('\\"""', i):
                    i += 4
                elif query.startswith('"""', i):
                    i += 3
                    break
                else:
                    i += 1
            continue

        # Single-line string literal (" ... "), handling backslash escapes
        if ch == '"':
            i += 1
            while i < n:
                c = query[i]
                if c == "\\":
                    i += 2
                elif c == '"':
                    i += 1
                    break
                elif c in ("\n", "\r"):
                    # Fail-closed on unclosed single-line string across newline
                    break
                else:
                    i += 1
            continue

        if ch == "(":
            paren_depth += 1
            i += 1
            continue

        if ch == ")":
            if paren_depth > 0:
                paren_depth -= 1
            i += 1
            continue

        if ch == "{":
            brace_depth += 1
            expecting_def_start = False
            i += 1
            continue

        if ch == "}":
            if brace_depth > 0:
                brace_depth -= 1
            if brace_depth == 0 and paren_depth == 0:
                expecting_def_start = True
            i += 1
            continue

        # GraphQL Name token: /[_A-Za-z][_0-9A-Za-z]*/
        if ch == "_" or ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
            start = i
            i += 1
            while i < n and (
                query[i] == "_"
                or ("A" <= query[i] <= "Z")
                or ("a" <= query[i] <= "z")
                or ("0" <= query[i] <= "9")
            ):
                i += 1
            if brace_depth == 0 and paren_depth == 0 and expecting_def_start:
                tok = query[start:i].lower()
                if tok in ("mutation", "subscription"):
                    raise ReadOnlyViolationError(f"GraphQL {tok} blocked in read-only client.")
                if tok in ("query", "fragment"):
                    expecting_def_start = False
            continue

        i += 1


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

    def _validate_url(self, url: str) -> urllib.parse.ParseResult:
        """Enforce HTTPS scheme and exact hostname/port parity with BASE_URL before sending auth tokens."""
        if not isinstance(url, str) or not url:
            raise ReadOnlyViolationError("Empty or non-string URL blocked in read-only client.")
        if any(ch.isspace() or ord(ch) < 32 for ch in url):
            raise ReadOnlyViolationError(f"Control/whitespace character in URL blocked: {url!r}")

        parsed = urllib.parse.urlparse(url)
        expected = urllib.parse.urlparse(self.BASE_URL)
        if "\\" in (parsed.netloc or ""):
            raise ReadOnlyViolationError(f"Malformed netloc blocked: {url}")

        parsed_port = parsed.port or (443 if parsed.scheme == "https" else None)
        expected_port = expected.port or (443 if expected.scheme == "https" else None)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.hostname != expected.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed_port != expected_port
        ):
            raise ReadOnlyViolationError(
                f"Untrusted URL scheme or external host blocked: {url}"
            )
        return parsed

    def _http_request(
        self, url: str, method: str, data: Optional[bytes], label: str, allow_404: bool
    ) -> Optional[Dict[str, Any]]:
        parsed = self._validate_url(url)
        expected_graphql_path = f"{urllib.parse.urlparse(self.BASE_URL).path.rstrip('/')}/graphql"
        if method not in ("GET", "POST") or (
            method == "POST"
            and (parsed.path != expected_graphql_path or bool(parsed.query) or bool(parsed.fragment))
        ):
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
        """Issue a read-only REST GET request. Rejects mutating paths and untrusted URLs."""
        if not isinstance(endpoint, str):
            raise ReadOnlyViolationError("REST endpoint must be a string in read-only client.")

        stripped = endpoint.lstrip()
        if re.match(r"^(POST|PATCH|PUT|DELETE)\s", stripped, re.IGNORECASE):
            raise ReadOnlyViolationError(f"Mutating REST method blocked: {endpoint}")

        clean_ep = stripped.lstrip("/")
        if re.match(r"^GET\s", clean_ep, re.IGNORECASE):
            clean_ep = re.sub(r"^GET\s+", "", clean_ep, count=1, flags=re.IGNORECASE).lstrip("/")
        if re.match(r"^(POST|PATCH|PUT|DELETE)\s", clean_ep, re.IGNORECASE):
            raise ReadOnlyViolationError(f"Mutating REST method blocked: {endpoint}")

        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", clean_ep):
            url: Optional[str] = clean_ep
        else:
            url = f"{self.BASE_URL}/{clean_ep}"
        self._validate_url(url)

        if not paginate:
            res = self._http_request(url, "GET", None, endpoint, allow_404=True)
            if res is None:
                return None
            return json.loads(res["body"] or "null")

        pages: List[Any] = []
        while url:
            self._validate_url(url)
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
            if url is not None:
                self._validate_url(url)
        return pages

    def graphql(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a read-only GraphQL query. Rejects GraphQL mutations and subscriptions."""
        _assert_readonly_graphql(query)

        payload = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
        res = self._http_request(f"{self.BASE_URL}/graphql", "POST", payload, "graphql", allow_404=False)
        parsed = json.loads((res or {}).get("body") or "{}")
        if "errors" in parsed and not parsed.get("data"):
            raise RuntimeError(f"GraphQL error: {parsed['errors']}")
        return parsed.get("data", {})
