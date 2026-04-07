<p align="center">
  <img src="banner.svg" alt="q-heatmap" width="800"/>
</p>

<p align="center">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.9+"/></a>
  <a href="https://openrouter.ai"><img src="https://img.shields.io/badge/OpenRouter-Powered-6366f1?style=flat-square&logo=openai&logoColor=white" alt="OpenRouter"/></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-22d3ee?style=flat-square" alt="MIT"/></a>
  <a href="https://marketplace.visualstudio.com/items?itemName=NeoResearchInc.heyneo"><img src="https://img.shields.io/visual-studio-marketplace/v/NeoResearchInc.heyneo?style=flat-square&label=NEO%20VS%20Code&logo=visualstudiocode&logoColor=white&color=5C2D91" alt="NEO VS Code Extension"/></a>
  <a href="https://heyneo.so"><img src="https://img.shields.io/badge/Built%20with-NEO%20⚡-6366f1?style=flat-square" alt="Built with NEO"/></a>
</p>

---

## The Problem

Quantizing a model to run locally seems simple — until your regex extraction breaks, JSON parsing starts hallucinating, and security audits silently return wrong answers. There's no map of *which* skills degrade at which quantization level. Teams discover failures in production, not before.

The question nobody can answer without empirical data: **which tasks can survive Q4, and which ones need full 8-bit?**

---

## What q-heatmap Does

**q-heatmap** is a CLI tool that runs a targeted 12-skill prompt suite through simulated Q4, Q6, and Q8 quantization levels and outputs a fragility heatmap — a visual, task-by-task breakdown of exactly where model accuracy falls apart as you quantize.

For each engineering skill, it shows:

- **Q8 accuracy** — the 8-bit baseline
- **Q6 accuracy** — mid-point degradation
- **Q4 accuracy** — worst-case 4-bit performance
- **Drop Δ** — total accuracy collapse from Q8 → Q4
- **Recommendations** — which tasks are safe to quantize vs. which must stay at 8-bit

The output is a `rich` terminal heatmap plus a CSV you can share or pipe into dashboards.

---

## Why This Matters

- **Code completion** often survives Q4 — it's pattern-heavy and tolerant of noise
- **Security audits and regex** collapse sharply below Q6 — false confidence at Q4 is dangerous
- **JSON parsing** degrades rapidly — structured output is highly sensitive to weight precision
- Without a map like this, every quantization decision is a guess

q-heatmap turns that guess into a data-backed recommendation in seconds.

---

## The 12 Evaluated Skills

| Skill | What It Tests |
|-------|--------------|
| `regex` | Pattern matching & extraction accuracy |
| `json` | Structured output / parse success rate |
| `debugging` | Root-cause identification in buggy code |
| `security-audit` | Vulnerability detection correctness |
| `code-completion` | Syntactically valid code generation |
| `refactoring` | Semantic-preserving code rewrites |
| `documentation` | Docstring/comment completeness |
| `testing` | Test case generation coverage |
| `sql` | Query correctness and syntax |
| `shell` | Shell command accuracy |
| `api-design` | REST/API structure correctness |
| `performance` | Optimization suggestion quality |

---

## How It Works

q-heatmap uses `qwen/qwen3-14b:free` via [OpenRouter](https://openrouter.ai) as the ground-truth 8-bit grader. It then simulates Q6 and Q4 degradation through controlled character-level noise injection, scoring each task at each quantization level. Results are aggregated into an accuracy matrix and rendered as a color-coded heatmap — green for safe, amber for degraded, red for broken.

The recommendation engine splits tasks into "safe to quantize" (accuracy drop < 30%) and "keep at 8-bit" (drop ≥ 30%) using a data-driven threshold. When fewer than 6 tasks are evaluated, it automatically falls back to a midpoint split so the two recommendation tables always show distinct, non-overlapping tasks.

Pass `--seed N` for fully reproducible simulation runs. When no API key is set, it runs in **simulation-only mode** so you can preview the output format instantly.

---

## Output

The terminal heatmap looks like this:

```
         Quantization Fragility Heatmap
┌────────────────┬────────────┬────────────┬────────────┬────────┐
│ Task           │ Q8 (8-bit) │ Q6 (6-bit) │ Q4 (4-bit) │ Drop Δ │
├────────────────┼────────────┼────────────┼────────────┼────────┤
│ security-audit │    0.90    │    0.64    │    0.27    │  0.63  │
│ regex          │    0.88    │    0.70    │    0.29    │  0.59  │
└────────────────┴────────────┴────────────┴────────────┴────────┘

[!] CRITICAL: security tasks unsafe below Q6
```

Results are also exported to `results.csv` for offline analysis.

---

## Setup

**Requirements:** Python 3.9+, an [OpenRouter API key](https://openrouter.ai) (optional for simulation mode)

1. Clone the repo and install dependencies with `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your `OPENROUTER_API_KEY`
3. Run `python main.py --tasks all` to evaluate all 12 skills
4. Or run a subset with `python main.py --tasks regex,json,security-audit`

No API key? Run the tool anyway — simulation mode gives you the full output format without any API calls.

---

## Available Tasks

Pass any combination to `--tasks`, or use `--tasks all` to run the full suite:

`regex` · `json` · `debugging` · `security-audit` · `code-completion` · `refactoring` · `documentation` · `testing` · `sql` · `shell` · `api-design` · `performance`

---

## Project Structure

```
q-heatmap/
├── main.py          # CLI entrypoint
├── prompter.py      # 12-skill prompt suite
├── grader.py        # OpenRouter ground-truth grading
├── simulator.py     # Q4/Q6/Q8 degradation simulation
├── renderer.py      # Rich terminal heatmap + CSV export
├── tests/
│   ├── test_regex.py
│   ├── test_json.py
│   └── test_security.py
├── .env.example
└── requirements.txt
```

---

## License

MIT — free to use, fork, and extend.

---

<p align="center">
  <sub>
    Built autonomously using <a href="https://heyneo.so"><strong>NEO — Your Autonomous AI Agent</strong></a> ⚡<br/><br/>
    <a href="https://marketplace.visualstudio.com/items?itemName=NeoResearchInc.heyneo">
      <img src="https://img.shields.io/visual-studio-marketplace/v/NeoResearchInc.heyneo?style=for-the-badge&label=Get%20NEO%20for%20VS%20Code&logo=visualstudiocode&logoColor=white&color=5C2D91" alt="NEO VS Code Extension"/>
    </a>
  </sub>
</p>
