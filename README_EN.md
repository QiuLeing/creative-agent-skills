# creative-agent-skills

[简体中文](./README.md) | English

**Practical Agent Skills built to cure stiff "AI-speak", therapy-speak, on-the-nose emotional narration, and circular word-swapping in creative writing and multi-turn dialogue.**

A zero-dependency collection of standard `SKILL.md` skills for **fiction dialogue, script/audio-drama polishing, natural multi-turn interaction, and systematic style compilation**—bundled with a **zero-dependency static skill linter** and a **blind ablation testing guide**.

Works out of the box with **Antigravity, Claude Code, Cursor, Codex**, and any agent supporting the `SKILL.md` convention. No packages to install—just copy the folders into your skills directory.

---

## What Problems This Solves

If you use LLMs for creative writing or deep conversation, you have likely run into these four failure modes:

1. **On-the-nose emotions & therapy-speak**  
   Characters constantly announce *"I feel deeply overwhelmed"* or wrap up conflict in three lines with premature counselor-style closure.  
   → Handled by **`dialogue-craft`**.
2. **Lexical inflation with zero semantic progress**  
   The model paraphrases your own sentence in fancier synonyms, ignores explicit boundaries (*"Okay, let's drop it—by the way, what's the hardest part?"*), or ends every casual turn with a forced A/B multiple-choice menu.  
   → Handled by **`dialogue-interaction`** (grounded in the *Nature Machine Intelligence* multi-LLM semantic collapse negative baseline).
3. **One lucky draft, zero reproducibility**  
   Hand-editing single outputs in chat never improves the next chapter; endlessly stacking prompt patches bloats context until rules collide.  
   → Handled by **`prompt-style-compiler`** (applies clean-room isolated regression, single-variable edits, and held-out generalization testing to style templates).
4. **Skill bloat & accidental leaks**  
   Skills silently grow bloated, lose negative-trigger boundaries, accumulate stale numbering, or leak local file paths before publishing.  
   → Handled by **`scripts/skill_lint.py`** + **[Blind Ablation Guide](./docs/blind_ablation_guide.md)**.

---

## Repository Structure

```text
creative-agent-skills/
├── skills/
│   ├── dialogue-craft/                 # 1. Fiction, script & first-person audio dialogue craft
│   │   ├── SKILL.md                    #    6-step audit + 7 structural techniques + info-boundary guard
│   │   └── references/
│   │       └── audio_drama_rules.md    #    On-demand rules for voice/audio-drama breath & pacing
│   ├── dialogue-interaction/           # 2. High-context multi-turn dialogue & interaction pacing
│   │   ├── SKILL.md                    #    4-state triage (advance / listen / leave space / close cleanly)
│   │   └── references/
│   │       └── negative_baseline_semantic_collapse.md  # Verified empirical negative baseline
│   └── prompt-style-compiler/          # 3. Benchmark-driven recursive style compiler
│       ├── SKILL.md                    #    Content/form separation + clean-room reruns + held-out validation
│       └── references/
│           └── iteration_templates.md  #    On-demand beat sheet & single-variable regression log templates
├── scripts/
│   └── skill_lint.py                   # Zero-dependency static skill linter (Python 3.9+ stdlib)
└── docs/
    └── blind_ablation_guide.md         # Clean-room A/B/C blind ablation protocol & findings
```

> **Note on language**: The skill bodies under `skills/` are written in crisp Simplified Chinese (preserving nuanced Chinese dialogue rhythm and phrasing examples), while frontmatter triggers, structure, and the linter work across Chinese and English setups.

---

## Clear Scope & Non-Overlapping Triggers

| Skill | Use When | Do **NOT** Use When |
| :--- | :--- | :--- |
| **`dialogue-craft`** | Drafting or revising fiction dialogue, scripts, subtext, pacing, or first-person audio scripts | Coding, system tasks, plain factual Q&A, casual chat |
| **`dialogue-interaction`** | High-context multi-turn chat, nuanced emotions, respecting refusals, preventing circular paraphrasing | Coding, running scripts, formal engineering reviews, dedicated fiction/script polishing |
| **`prompt-style-compiler`** | You already have 2–3 benchmark exemplars and want to compile a reusable style prompt/skill via controlled iteration | One-off copyediting or polishing a single draft (use `dialogue-craft`) |

Heavy references, templates, and audio-only rules live in `references/` and are loaded strictly on demand so your everyday context stays light.

---

## Installation (Zero Dependencies)

Copy the folders under `skills/` into your agent's skill directory:

- **Antigravity**: `~/.gemini/config/skills/`
- **Claude Code**: `~/.claude/skills/` (global) or `.claude/skills/` (project)
- **Cursor / Codex / other `SKILL.md` agents**: your platform's `skills/` directory

### macOS / Linux Example (Claude Code)
```bash
git clone https://github.com/QiuLeing/creative-agent-skills.git
mkdir -p ~/.claude/skills
cp -r creative-agent-skills/skills/* ~/.claude/skills/
```

### Windows PowerShell Example (Antigravity)
```powershell
git clone https://github.com/QiuLeing/creative-agent-skills.git
Copy-Item -Recurse -Force ".\creative-agent-skills\skills\*" "$HOME\.gemini\config\skills\"
```

---

## Included Tooling: Static Linter & Blind Ablation

### 1. Zero-Dependency Static Linter (`scripts/skill_lint.py`)

```bash
# Routine local check
python scripts/skill_lint.py skills

# Strict pre-publish gate (fails on local absolute paths or private terms)
python scripts/skill_lint.py skills --public-check --private-words "internal_term1,secret_codename"
```

Checks:
- Frontmatter `name` & `description` validity, resident description character budget, and explicit negative-trigger boundaries;
- Main `SKILL.md` size/line budgets;
- Orphaned or broken links under `references/`;
- Heading count drift (e.g., a heading claiming "5 steps" above 6 numbered items);
- Local absolute path leaks (`C:\...`, `/Users/...`, `/home/...`) and custom private-term redaction gate.

### 2. Why You Should Blind-Test Before Trimming Creative Skills

In our first clean-room A/B/C blind ablation on `dialogue-craft`:
- **Arm A (Full skill with concrete sensory anchors)** vs **Arm B (Aggressively compressed by 64.7% into terse slogans)** vs **Arm C (No-skill baseline)**
- Under blinded human evaluation on identical prompts with zero prior context: **A (Full) > C (Baseline) > B (Over-trimmed)**.

Takeaway: Concrete sensory anchors in creative skills are not fluff—they calibrate tone. Stripping them down to abstract checklists makes models write *worse* than zero-shot. Keep skills lean by **offloading specialized sections to `references/` and tightening always-on `description`s**, not by blindly compressing core craft examples.

See [docs/blind_ablation_guide.md](./docs/blind_ablation_guide.md) for the full protocol.

---

## Companion Project

If you also use Antigravity and want zero-dependency tiered memory with <10 ms local CJK search and zero-injection casual greetings:
- [`QiuLeing/antigravity-lite-memory`](https://github.com/QiuLeing/antigravity-lite-memory)

---

## License

[MIT License](./LICENSE) © 2027 QiuLeing
