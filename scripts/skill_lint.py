#!/usr/bin/env python3
"""
skill_lint.py — 零第三方依赖 Skill 静态体检脚本（「防变胖小剪刀」的秤）

检查项：
1. YAML frontmatter 完整性（name / description）
2. description 常驻预算（字符/字节上限）与负触发边界检查
3. 主 SKILL.md 体量预算（字节 / 行数软警戒与硬警戒）
4. references/ 死文件检测（未被主 SKILL.md 引用的参考文件）与断链检测
5. 脱敏门禁：扫描本机绝对路径（Windows 盘符 / Unix 用户目录）及可配置私域专有名词
6. 结构自洽提示：明显的标题计数漂移（如“五步”下实际有 6 条）

用法：
  python scripts/skill_lint.py skills
  python scripts/skill_lint.py skills --public-check --private-words "内部词1,内部词2"
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

# 预算阈值（可根据团队风格调整）
DESC_WARN_CHARS = 220
DESC_MAX_CHARS = 320
BODY_WARN_BYTES = 5500
BODY_MAX_BYTES = 8000
BODY_WARN_LINES = 80
BODY_MAX_LINES = 130

NEG_TRIGGER_HINTS = (
    "不触发",
    "不要使用",
    "不适用",
    "归属",
    "do not use",
    "don't use",
    "not for",
    "skip when",
)

ABS_PATH_PATTERNS = [
    re.compile(r"[A-Za-z]:\\[^\s`\"'<>|]+"),
    re.compile(r"/Users/[^\s`\"'<>|]+"),
    re.compile(r"/home/[^\s`\"'<>|]+"),
    re.compile(r"file:///[^\s)\"'<>]+"),
]

CN_NUM_MAP = {
    "二": 2,
    "两": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
    "十": 10,
}


@dataclass
class Issue:
    level: str  # ERROR | WARN | INFO
    code: str
    message: str


@dataclass
class SkillReport:
    skill_dir: Path
    name: str
    desc_chars: int
    body_bytes: int
    body_lines: int
    ref_files: int
    ref_bytes: int
    issues: list[Issue] = field(default_factory=list)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {}, text

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    meta: dict[str, str] = {}
    current_key: str | None = None
    buf: list[str] = []

    def flush() -> None:
        nonlocal current_key, buf
        if current_key is not None:
            meta[current_key] = " ".join(s.strip() for s in buf if s.strip()).strip().strip('"').strip("'")
        current_key = None
        buf = []

    for raw in fm_lines:
        if not raw.startswith((" ", "\t")) and ":" in raw:
            flush()
            k, v = raw.split(":", 1)
            current_key = k.strip()
            v = v.strip()
            if v not in (">", ">-", "|", "|-", ""):
                buf.append(v)
        elif current_key is not None:
            buf.append(raw)
    flush()
    return meta, body


def check_heading_list_drift(body: str) -> list[Issue]:
    issues: list[Issue] = []
    sections = re.split(r"(?m)^##\s+", body)
    for sec in sections[1:]:
        lines = sec.splitlines()
        if not lines:
            continue
        heading = lines[0].strip()
        m = re.search(r"([二两三四五六七八九十])(步|条|招|项|大|态)", heading)
        if not m:
            continue
        expected = CN_NUM_MAP[m.group(1)]
        numbered = [ln for ln in lines[1:] if re.match(r"^\d+\.\s+", ln)]
        if numbered and len(numbered) != expected:
            issues.append(
                Issue(
                    "WARN",
                    "COUNT_DRIFT",
                    f"标题「{heading}」声明 {expected} 项，但下方编号列表实际有 {len(numbered)} 项（迭代加料常见旧痕）",
                )
            )
    return issues


def lint_skill(skill_md: Path, public_check: bool, private_words: list[str]) -> SkillReport:
    skill_dir = skill_md.parent
    raw_bytes = skill_md.read_bytes()
    text = raw_bytes.decode("utf-8", errors="replace")
    meta, body = parse_frontmatter(text)

    name = meta.get("name", skill_dir.name)
    desc = meta.get("description", "")
    lines = text.splitlines()

    ref_dir = skill_dir / "references"
    ref_paths = sorted(p for p in ref_dir.rglob("*") if p.is_file()) if ref_dir.exists() else []
    ref_bytes = sum(p.stat().st_size for p in ref_paths)

    report = SkillReport(
        skill_dir=skill_dir,
        name=name,
        desc_chars=len(desc),
        body_bytes=len(raw_bytes),
        body_lines=len(lines),
        ref_files=len(ref_paths),
        ref_bytes=ref_bytes,
    )

    # 1. Frontmatter 检查
    if not meta.get("name"):
        report.issues.append(Issue("ERROR", "NO_NAME", "缺少 YAML frontmatter `name`"))
    if not desc:
        report.issues.append(Issue("ERROR", "NO_DESC", "缺少 YAML frontmatter `description`"))
    else:
        if len(desc) > DESC_MAX_CHARS:
            report.issues.append(
                Issue("WARN", "DESC_BLOATED", f"常驻 description 达 {len(desc)} 字符（>{DESC_MAX_CHARS}），每轮对话都会占用上下文")
            )
        elif len(desc) > DESC_WARN_CHARS:
            report.issues.append(
                Issue("INFO", "DESC_LONG", f"常驻 description 偏长（{len(desc)} 字符，建议 ≤{DESC_WARN_CHARS}）")
            )
        desc_lower = desc.lower()
        if not any(h in desc_lower for h in NEG_TRIGGER_HINTS):
            report.issues.append(
                Issue("WARN", "NO_NEG_TRIGGER", "description 未显式写明「何时不触发」边界，容易误触发")
            )

    # 2. 主文件体积预算
    if len(raw_bytes) > BODY_MAX_BYTES or len(lines) > BODY_MAX_LINES:
        report.issues.append(
            Issue(
                "WARN",
                "BODY_OVERWEIGHT",
                f"主 SKILL.md 偏重（{len(raw_bytes)} B / {len(lines)} 行），建议将案例、长表或日志下沉到 references/",
            )
        )
    elif len(raw_bytes) > BODY_WARN_BYTES or len(lines) > BODY_WARN_LINES:
        report.issues.append(
            Issue(
                "INFO",
                "BODY_NEAR_LIMIT",
                f"主 SKILL.md 接近瘦身警戒线（{len(raw_bytes)} B / {len(lines)} 行，警戒线 {BODY_WARN_BYTES} B / {BODY_WARN_LINES} 行）",
            )
        )

    # 3. references 死文件 & 断链检查
    for rp in ref_paths:
        rel_posix = rp.relative_to(skill_dir).as_posix()
        if rp.name not in body and rel_posix not in body:
            report.issues.append(
                Issue("WARN", "ORPHAN_REF", f"references 中存在未被主 SKILL.md 引用的孤儿文件：{rel_posix}")
            )

    for link in re.findall(r"\]\(\.?/?(references/[^)\s]+)\)", body):
        target = skill_dir / link
        if not target.exists():
            report.issues.append(Issue("ERROR", "BROKEN_REF", f"主 SKILL.md 引用了不存在的文件：{link}"))

    # 4. 结构计数漂移检查
    report.issues.extend(check_heading_list_drift(body))

    # 5. 隐私与公开脱敏门禁（扫主文件 + references）
    scan_targets = [skill_md] + ref_paths
    for fp in scan_targets:
        ftext = fp.read_text(encoding="utf-8", errors="replace")
        rel_label = fp.relative_to(skill_dir).as_posix()
        for pat in ABS_PATH_PATTERNS:
            hits = sorted(set(pat.findall(ftext)))
            if hits:
                sev = "ERROR" if public_check else "WARN"
                sample = ", ".join(hits[:2]) + (f" 等 {len(hits)} 处" if len(hits) > 2 else "")
                report.issues.append(
                    Issue(sev, "ABS_PATH", f"{rel_label} 含本机绝对路径（发 GitHub 前须剥离）：{sample}")
                )
                break
        if private_words:
            found_words = [w for w in private_words if w and w in ftext]
            if found_words:
                sev = "ERROR" if public_check else "INFO"
                report.issues.append(
                    Issue(sev, "PRIVATE_TERM", f"{rel_label} 含私域专有名词（发公开仓前须脱壳）：{', '.join(found_words)}")
                )

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="零依赖 Skill 静态体检脚本（防膨胀 + 脱敏门禁）")
    parser.add_argument("root", type=Path, help="skills 根目录路径")
    parser.add_argument("--public-check", action="store_true", help="开启开源发版严格模式（路径与私域词升为 ERROR）")
    parser.add_argument(
        "--private-words",
        default="",
        help="逗号分隔的私域专有名词列表（用于发 GitHub 前脱敏扫描）",
    )
    args = parser.parse_args()

    if not args.root.exists():
        print(f"ERROR: 路径不存在: {args.root}", file=sys.stderr)
        return 2

    private_words = [w.strip() for w in args.private_words.split(",") if w.strip()]
    skill_files = sorted(args.root.rglob("SKILL.md"))
    if not skill_files:
        print(f"未在 {args.root} 下找到任何 SKILL.md")
        return 1

    reports = [lint_skill(sf, args.public_check, private_words) for sf in skill_files]

    total_desc = sum(r.desc_chars for r in reports)
    total_body = sum(r.body_bytes for r in reports)
    total_refs = sum(r.ref_bytes for r in reports)

    print(f"# Skill 静态体检报告（共 {len(reports)} 个技能）")
    print(f"常驻 description 总计: {total_desc} 字符 | 主 SKILL.md 总计: {total_body} B | references 总计: {total_refs} B\n")
    print(f"{'Skill':<24} {'Desc(ch)':>8} {'Body(B)':>8} {'Lines':>6} {'Refs':>6} {'状态'}")
    print("-" * 72)

    error_count = 0
    warn_count = 0
    for r in reports:
        errs = [i for i in r.issues if i.level == "ERROR"]
        warns = [i for i in r.issues if i.level == "WARN"]
        infos = [i for i in r.issues if i.level == "INFO"]
        error_count += len(errs)
        warn_count += len(warns)
        status = "OK"
        if errs:
            status = f"FAIL({len(errs)}E/{len(warns)}W)"
        elif warns:
            status = f"WARN({len(warns)}W/{len(infos)}I)"
        elif infos:
            status = f"NOTE({len(infos)}I)"
        print(f"{r.name:<24} {r.desc_chars:>8} {r.body_bytes:>8} {r.body_lines:>6} {r.ref_files:>6} {status}")

    print("\n## 明细发现")
    has_any = False
    for r in reports:
        if not r.issues:
            continue
        has_any = True
        print(f"\n### {r.name}")
        for iss in r.issues:
            print(f"- [{iss.level}] ({iss.code}) {iss.message}")
    if not has_any:
        print("全部通过，无膨胀或脱敏风险。")

    print(f"\n汇总: {error_count} ERROR, {warn_count} WARN")
    return 1 if error_count > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
