"""vexov — Zero-IP, zero-dependency thin HTTP client for veXov(TM) verification APIs.

Stdlib only (urllib.request, json, os, urllib.parse). No solver math, no compliance
thresholds, and no internal calibration parameters exist in this package; every
evaluation is computed and VX1-sealed server-side at https://www.vexov.app.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, Optional, Tuple

__version__ = "0.1.0"
DEFAULT_BASE_URL = "https://www.vexov.app"
UPGRADE_URL = "https://www.vexov.app/developers"
USER_AGENT = f"veXovVerifySDK/{__version__} (+{UPGRADE_URL})"

DOMAIN_CANONICAL_URLS: Dict[str, str] = {
    "markets": "https://www.vexov.app/",
    "coupled": "https://eda.vexov.app/",
    "packaging": "https://packaging.vexov.app/",
    "serdes-dsp": "https://serdes.vexov.app/",
    "process-gaa": "https://silicon.vexov.app/",
    "memory-arch": "https://memory.vexov.app/",
    "thermal-power": "https://thermal.vexov.app/",
    "photonics-quantum": "https://photonics.vexov.app/",
    "ai-models": "https://models.vexov.app/",
}


class VexovError(RuntimeError):
    """Base error returned by the veXov HTTP verification gateway."""

    def __init__(self, status: int, message: str, payload: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.status = int(status)
        self.payload = payload or {}


class VexovUpgradeRequiredError(VexovError):
    """Raised on HTTP 402 / 429 when anonymous free preview quota is exhausted."""

    def __init__(self, status: int, message: str, upgrade_url: str = UPGRADE_URL, payload: Optional[Dict[str, Any]] = None) -> None:
        self.upgrade_url = upgrade_url or UPGRADE_URL
        prompt = (
            f"{message}\n"
            f"Upgrade / CI Bearer Key: set VEXOV_API_KEY from {self.upgrade_url} for unlimited CI & agent verification."
        )
        super().__init__(status, prompt, payload=payload)


def format_vx1_badge(
    domain: str = "coupled",
    verdict: str = "VERIFIED",
    seal: str = "",
    label: str = "",
    target_url: str = "",
    base_url: str = DEFAULT_BASE_URL,
) -> Dict[str, str]:
    """Build ready-to-paste Markdown and HTML 'Verified by veXov(TM) VX1' badge snippets."""
    dom = "".join(ch if (ch.isalnum() or ch in "-_") else "-" for ch in str(domain or "coupled").strip().lower()).strip("-_")[:32] or "coupled"
    v_up = str(verdict or "VERIFIED").strip().upper()
    if v_up not in ("PASS", "VERIFIED", "WARN"):
        v_up = "PASS" if ("PASS" in v_up or "COMPLIANT" in v_up) else ("WARN" if ("FAIL" in v_up or "NON" in v_up or "WARN" in v_up) else "VERIFIED")
    short_seal = ""
    raw_s = str(seal or "").strip()
    if raw_s:
        if raw_s.startswith("VX1.") and len(raw_s) > 12:
            pts = raw_s.split(".")
            short_seal = "VX1-" + (pts[-1][:6] if len(pts) >= 3 and pts[-1] else raw_s[4:10])
        else:
            short_seal = "".join(ch for ch in raw_s if ch.isalnum() or ch in "._-")[:14]
    params: Dict[str, str] = {"verdict": v_up}
    if label:
        params["label"] = str(label).strip()[:36]
    if short_seal:
        params["seal"] = short_seal
    root = str(base_url or DEFAULT_BASE_URL).rstrip("/")
    svg_url = f"{root}/badge/vx1/{urllib.parse.quote(dom)}.svg?{urllib.parse.urlencode(params)}"
    canon = target_url or DOMAIN_CANONICAL_URLS.get(dom, "https://www.vexov.app/")
    esc_svg = svg_url.replace("&", "&amp;").replace('"', "&quot;")
    esc_canon = canon.replace("&", "&amp;").replace('"', "&quot;")
    return {
        "domain": dom,
        "verdict": v_up,
        "svg_url": svg_url,
        "target_url": canon,
        "markdown": f"[![Verified by veXov\u2122 VX1]({svg_url})]({canon})",
        "html": f'<a href="{esc_canon}" title="Verified by veXov\u2122 Deterministic Physics &amp; Compliance"><img src="{esc_svg}" alt="Verified by veXov VX1" height="22"/></a>',
    }
TransportFn = Callable[[str, bytes, Dict[str, str], float], Tuple[int, bytes]]


def _urllib_transport(url: str, body: bytes, headers: Dict[str, str], timeout: float) -> Tuple[int, bytes]:
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return int(resp.status), resp.read()
    except urllib.error.HTTPError as exc:
        return int(exc.code), exc.read()


class VexovClient:
    """Thin JSON-over-HTTPS client for veXov(TM) compliance, sign-off oracle, and MCP calls."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = 15.0,
        transport: Optional[TransportFn] = None,
    ) -> None:
        self.api_key = (api_key if api_key is not None else os.environ.get("VEXOV_API_KEY", "")).strip()
        self.base_url = (base_url or os.environ.get("VEXOV_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = float(timeout)
        self._transport: TransportFn = transport or _urllib_transport

    def _post_json(self, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        raw = json.dumps(payload or {}).encode("utf-8")
        headers: Dict[str, str] = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        status, resp_bytes = self._transport(url, raw, headers, self.timeout)
        try:
            data = json.loads(resp_bytes.decode("utf-8", "replace") or "{}")
            if not isinstance(data, dict):
                data = {"result": data}
        except Exception:
            data = {"raw": resp_bytes.decode("utf-8", "replace")[:400]}
        if status in (402, 429):
            msg = str(data.get("message") or data.get("error") or f"Preview limit reached (HTTP {status}).")
            upg = str(data.get("upgrade_url") or UPGRADE_URL)
            raise VexovUpgradeRequiredError(status, msg, upgrade_url=upg, payload=data)
        if status >= 400:
            msg = str(data.get("message") or data.get("note") or data.get("error") or f"HTTP {status}")
            raise VexovError(status, msg, payload=data)
        return data

    def evaluate_compliance(self, domain: str = "thermal-power", **parameters: Any) -> Dict[str, Any]:
        payload: Dict[str, Any] = {"domain": domain}
        payload.update(parameters)
        return self._post_json("/v1/beta/compliance/evaluate", payload)

    def signoff_oracle(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._post_json("/v1/beta/eda/signoff-oracle", dict(payload or {}))

    def mcp_call(self, name: str, arguments: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        rpc = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": str(name), "arguments": dict(arguments or {})},
        }
        return self._post_json("/mcp/call", rpc)
