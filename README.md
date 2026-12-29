# `vexov-verify` — Official Thin Client, CLI & Agent Skills for veXov™ (`VX1`)

[![PyPI version](https://img.shields.io/pypi/v/vexov-verify.svg)](https://pypi.org/project/vexov-verify/) [![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20(pure%20stdlib)-brightgreen.svg)](https://pypi.org/project/vexov-verify/) [![VX1 Thermal Sign-Off](https://www.vexov.app/badge/vx1/thermal-power.svg?verdict=PASS)](https://www.vexov.app/tools/liquid-cooling-pue-calculator) [![VX1 HBM4 Memory](https://www.vexov.app/badge/vx1/memory-arch.svg?verdict=PASS)](https://www.vexov.app/tools/hbm4-sram-memory-calculator) [![VX1 224G SerDes](https://www.vexov.app/badge/vx1/serdes-dsp.svg?verdict=PASS)](https://www.vexov.app/tools/224g-pam4-serdes-calculator)

## Pre-Flux CD & ArgoCD GitOps Admission Gate

Run `vexov-verify` in pull-request CI so oversized LLM GPU pods (`OOMKilled`), thermal throttle violations, and regulatory compliance failures are blocked **before** Flux CD or ArgoCD syncs manifests to production clusters:

```mermaid
flowchart LR
    A[PR / Claude Code / Cursor] --> B[vexov-verify CI Gate]
    B -->|PASS + VX1 Seal| C[Git Merge to main]
    B -->|FAIL OOM / Thermal / JEDEC| X[Block Bad Manifest]
    C --> D[Flux CD / ArgoCD Sync]
    D --> E[Production GPU Cluster]
```


[![Verified by veXov™ VX1 — Coupled EDA](https://www.vexov.app/badge/vx1/coupled.svg?verdict=PASS&label=Coupled+EDA)](https://eda.vexov.app/)
[![Verified by veXov™ VX1 — 224G SerDes](https://www.vexov.app/badge/vx1/serdes-dsp.svg?verdict=PASS&label=224G+SerDes)](https://serdes.vexov.app/)
[![Verified by veXov™ VX1 — Thermal & Power](https://www.vexov.app/badge/vx1/thermal-power.svg?verdict=PASS&label=130kW+Cooling)](https://thermal.vexov.app/)
[![Verified by veXov™ VX1 — AI Models](https://www.vexov.app/badge/vx1/ai-models.svg?verdict=PASS&label=AI+Guardrails)](https://models.vexov.app/)
[![Verified by veXov™ VX1 — Markets](https://www.vexov.app/badge/vx1/markets.svg?verdict=PASS&label=Markets+Audit)](https://www.vexov.app/track-record)

**`vexov-verify`** is the zero-dependency Python stdlib HTTP client, CLI, and `SKILL.md` agent bundle for **[veXov™](https://www.vexov.app)** — deterministic first-principles Silicon-to-Rack multiphysics verification, 9-domain industry standards compliance auditing, and walk-forward quantitative market research.

> **Zero Local Drift:** `vexov-verify` uses pure Python stdlib (`dependencies = []`) and forwards verification payloads over HTTPS to the official `veXov™` server vault, returning live clause verdicts and tamper-evident `VX1` seals.

---

## Quickstart (CLI + Python)

```bash
pip install vexov-verify
vexov-verify compliance --domain thermal-power --badge
vexov-verify signoff --bench serdes-dsp --file channel.s4p --badge
```

```python
from vexov import VexovClient, format_vx1_badge

client = VexovClient()  # reads optional VEXOV_API_KEY for unlimited CI / Team runs
audit = client.evaluate_compliance("thermal-power")
print(audit["verdict"], audit["vx1_seal"])
print(format_vx1_badge("thermal-power", verdict="PASS", seal=audit["vx1_seal"])["markdown"])
```

---

## 1-Line Install for Claude Code, Codex, Cursor & Cline (`SKILL.md`)

```bash
mkdir -p .claude/skills/vexov && \
  curl -fsSL https://www.vexov.app/v1/beta/skills/hardware-thermal-signoff/SKILL.md \
    -o .claude/skills/vexov/SKILL.md
```

Included skill manifests in [`skills/`](./skills):
- [`skills/hardware-thermal-signoff/SKILL.md`](./skills/hardware-thermal-signoff/SKILL.md)
- [`skills/llm-k8s-gpu-pod-sizer/SKILL.md`](./skills/llm-k8s-gpu-pod-sizer/SKILL.md)
- [`skills/market-fcf-trap-auditor/SKILL.md`](./skills/market-fcf-trap-auditor/SKILL.md)

---

## Embed `"Verified by veXov™ VX1"` Shields in PRs, Docs & Substacks

Run `vexov-verify badge --domain serdes-dsp --verdict PASS` or paste directly:

```markdown
[![Verified by veXov™ VX1](https://www.vexov.app/badge/vx1/serdes-dsp.svg?verdict=PASS)](https://serdes.vexov.app/)
```

```html
<a href="https://serdes.vexov.app/" title="Verified by veXov™ Deterministic Physics &amp; Compliance">
  <img src="https://www.vexov.app/badge/vx1/serdes-dsp.svg?verdict=PASS" alt="Verified by veXov VX1" height="22"/>
</a>
```

---

## Official `veXov™` 9-Domain Workspaces & Interactive Calculators

### 9 Official Workspaces
- **Markets & Portfolio Stress Terminal:** <https://www.vexov.app/> · [Live Public Audit](https://www.vexov.app/track-record) · [Regional Desk](https://www.vexov.app/desk)
- **Coupled Silicon-to-Rack Engineering Hub:** <https://eda.vexov.app/>
- **2.5D / 3D Chip Packaging & Chiplets:** <https://packaging.vexov.app/>
- **224G SerDes & High-Speed Signal Integrity:** <https://serdes.vexov.app/>
- **2nm GAA Nanosheet Silicon & BSPDN:** <https://silicon.vexov.app/>
- **HBM4, GAA SRAM & CXL Memory Architecture:** <https://memory.vexov.app/>
- **130 kW Liquid Cooling & Rack Power Delivery:** <https://thermal.vexov.app/>
- **Co-Packaged Optics, Photonics, RF & Quantum:** <https://photonics.vexov.app/>
- **AI Models, 6-Gate Guardrails & Agent Router:** <https://models.vexov.app/>

### Free Deterministic Engineering & Market Calculators (`/tools/*`)
- [224G PAM4 SerDes COM Calculator](https://www.vexov.app/tools/224g-pam4-serdes-com-calculator)
- [11-Scheme Wireline, RF & Optical Modulation Calculator](https://www.vexov.app/tools/modulation-schemes-calculator)
- [HBM4 Bandwidth & 6T/8T SRAM SNM Calculator](https://www.vexov.app/tools/hbm4-bandwidth-sram-snm-calculator)
- [CoWoS vs Hybrid Bonding Packaging Calculator](https://www.vexov.app/tools/cowos-vs-hybrid-bonding-calculator)
- [Chiplet Bridge, UCIe & CPO Interconnect Calculator](https://www.vexov.app/tools/chiplet-bridge-ucie-cpo-interconnect-calculator)
- [130 kW Liquid Cooling & PUE Calculator](https://www.vexov.app/tools/130kw-liquid-cooling-pue-calculator)
- [AI Datacenter Nuclear SMR & Fusion Power Calculator](https://www.vexov.app/tools/ai-datacenter-nuclear-smr-fusion-power-calculator)
- [2nm GAA Nanosheet & BSPDN PDN Simulator](https://www.vexov.app/tools/2nm-gaa-bspdn-pdn-simulator)
- [Quantum Confinement & Solid-State Laser Modulation Calculator](https://www.vexov.app/tools/quantum-laser-modulation-calculator)
- [Optical Biosensor RIU & LOD Calculator](https://www.vexov.app/tools/optical-biosensor-riu-lod-calculator)
- [6G Sub-THz RIS, ISAC & NTN Calculator](https://www.vexov.app/tools/6g-sub-thz-ris-isac-ntn-calculator)
- [Orbital Propulsion, Re-Entry & LEO OISL Calculator](https://www.vexov.app/tools/orbital-propulsion-reentry-leo-link-calculator)
- [Space Electronics Rad-Hard & Multipaction Calculator](https://www.vexov.app/tools/space-electronics-rad-hard-multipaction-calculator)
- [LLM VRAM & KV-Cache Sizer](https://www.vexov.app/tools/llm-vram-kv-cache-calculator)
- [Local LLM Benchmark & MBU Roofline Calculator](https://www.vexov.app/tools/local-llm-benchmark-mbu-roofline-calculator)
- [LLM Hardware Fit & GPU Cluster Planner](https://www.vexov.app/tools/llm-hardware-fit-gpu-cluster-planner)
- [AI Agent Evals, Governance & Lifecycle Calculator](https://www.vexov.app/tools/ai-agent-evals-governance-lifecycle-calculator)
- [Dividend Free-Cash-Flow Trap Stress Test](https://www.vexov.app/tools/dividend-fcf-trap-stress-test)

---

## CI / Team Bearer Keys (`VEXOV_API_KEY`)

Light interactive checks run on the free daily preview tier. For unlimited GitHub Actions / GitLab CI gates, multi-file sign-off, and zero-retention enterprise seats, provision an API key at **<https://www.vexov.app/developers>**.
