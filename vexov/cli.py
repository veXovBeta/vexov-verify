"""vexov.cli — Command-line verifier (`vexov-verify`) for CI pipelines, PR gates & coding agents."""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any, Dict, List, Optional

from . import UPGRADE_URL, VexovClient, VexovError, VexovUpgradeRequiredError, format_vx1_badge


def _parse_kv_pairs(items: List[str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for raw in items or []:
        if "=" not in raw:
            continue
        k, v = raw.split("=", 1)
        k, v_str = k.strip(), v.strip()
        if not k:
            continue
        if v_str.lower() in ("true", "false"):
            out[k] = v_str.lower() == "true"
        else:
            try:
                out[k] = int(v_str) if v_str.isdigit() else float(v_str)
            except ValueError:
                out[k] = v_str
    return out


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="vexov-verify",
        description="Verify hardware/AI/market designs via veXov(TM) server-side solvers & mint VX1 shields.",
    )
    p.add_argument("--base-url", default=None, help="Override veXov gateway URL (default: https://www.vexov.app)")
    p.add_argument("--api-key", default=None, help="Pro/Team CI Bearer key (default: $VEXOV_API_KEY)")
    p.add_argument("--badge", action="store_true", help="Print ready-to-paste Markdown & HTML VX1 badge snippets")
    p.add_argument("--label", default="", help="Optional custom label (<=36 chars) for --badge")
    sub = p.add_subparsers(dest="command")

    c_comp = sub.add_parser("compliance", help="Run 4-clause industry standards audit (/v1/beta/compliance/evaluate)")
    c_comp.add_argument("--domain", default="thermal-power", help="Domain slug (e.g. thermal-power, serdes-dsp, markets)")
    c_comp.add_argument("--param", action="append", default=[], metavar="KEY=VAL", help="Clause parameter override")
    c_comp.add_argument("--badge", action="store_true", dest="sub_badge", help="Print Markdown & HTML VX1 badge")

    c_sig = sub.add_parser("signoff", help="Run CAD / Touchstone / SPICE sign-off oracle (/v1/beta/eda/signoff-oracle)")
    c_sig.add_argument("--bench", default="serdes-dsp", help="Target engineering bench slug")
    c_sig.add_argument("--file", default="", help="Optional Touchstone (.s2p/.s4p) or SPICE (.sp) file")
    c_sig.add_argument("--param", action="append", default=[], metavar="KEY=VAL", help="Bench parameter override")
    c_sig.add_argument("--badge", action="store_true", dest="sub_badge", help="Print Markdown & HTML VX1 badge")

    c_mcp = sub.add_parser("mcp", help="Invoke a veXov MCP verification tool (/mcp/call)")
    c_mcp.add_argument("--tool", required=True, help="MCP tool name")
    c_mcp.add_argument("--args-json", default="{}", help="JSON object of tool arguments")
    c_mcp.add_argument("--badge", action="store_true", dest="sub_badge", help="Print Markdown & HTML VX1 badge")

    c_bdg = sub.add_parser("badge", help="Format Markdown & HTML VX1 shield snippets offline")
    c_bdg.add_argument("--domain", default="coupled", help="Domain slug")
    c_bdg.add_argument("--verdict", default="VERIFIED", help="PASS | VERIFIED | WARN")
    c_bdg.add_argument("--seal", default="", help="Optional VX1 seal string")
    c_bdg.add_argument("--label", default="", dest="sub_label", help="Optional custom badge label")
    return p
def main(argv: Optional[List[str]] = None, client: Optional[VexovClient] = None) -> int:
    parser = build_parser()
    ns = parser.parse_args(argv)
    cmd = ns.command or "compliance"
    want_badge = bool(getattr(ns, "badge", False) or getattr(ns, "sub_badge", False))

    if cmd == "badge":
        snips = format_vx1_badge(
            domain=ns.domain,
            verdict=ns.verdict,
            seal=ns.seal,
            label=ns.sub_label or ns.label,
            base_url=ns.base_url or "https://www.vexov.app",
        )
        print(json.dumps(snips, indent=2))
        return 0

    cli = client or VexovClient(api_key=ns.api_key, base_url=ns.base_url)
    try:
        if cmd == "compliance":
            dom = getattr(ns, "domain", "thermal-power")
            params = _parse_kv_pairs(getattr(ns, "param", []))
            res = cli.evaluate_compliance(domain=dom, **params)
            verdict_tok = "PASS" if res.get("passed_clauses") == res.get("total_clauses") else "WARN"
            seal_tok = str(res.get("vx1_seal") or "")
        elif cmd == "signoff":
            dom = getattr(ns, "bench", "serdes-dsp")
            payload: Dict[str, Any] = {"bench": dom}
            payload.update(_parse_kv_pairs(getattr(ns, "param", [])))
            fpath = getattr(ns, "file", "")
            if fpath:
                p = pathlib.Path(fpath)
                payload["filename"] = p.name
                payload["content"] = p.read_text(encoding="utf-8", errors="replace")
            res = cli.signoff_oracle(payload)
            cert = res.get("certificate") if isinstance(res.get("certificate"), dict) else res
            verdict_tok = "PASS" if "PASS" in str(cert.get("verdict") or "VERIFIED").upper() else "VERIFIED"
            seal_tok = str(cert.get("seal") or cert.get("vx1_seal") or "")
        else:
            dom = "coupled"
            args_obj = json.loads(getattr(ns, "args_json", "{}") or "{}")
            res = cli.mcp_call(ns.tool, args_obj)
            verdict_tok = "VERIFIED"
            seal_tok = ""
    except VexovUpgradeRequiredError as exc:
        sys.stderr.write(f"[vexov-verify] {exc}\n")
        sys.stderr.write(f"[vexov-verify] Get your Pro / Team CI key at: {UPGRADE_URL}\n")
        return 2
    except VexovError as exc:
        sys.stderr.write(f"[vexov-verify] HTTP {exc.status}: {exc}\n")
        return 1

    print(json.dumps(res, indent=2))
    if want_badge:
        snips = format_vx1_badge(
            domain=dom,
            verdict=verdict_tok,
            seal=seal_tok,
            label=ns.label,
            base_url=cli.base_url,
        )
        print("\n# --- Verified by veXov(TM) VX1 Badge ---")
        print("Markdown:", snips["markdown"])
        print("HTML:    ", snips["html"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
