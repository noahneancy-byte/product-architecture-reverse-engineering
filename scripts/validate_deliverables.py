#!/usr/bin/env python3
"""Validate evidence-graded product-analysis reports, architecture JSON, and HTML."""

from __future__ import annotations

import argparse
import json
import re
import tempfile
from html.parser import HTMLParser
from pathlib import Path

from render_architecture import SpecError, render, sample_spec, validate_spec


# Keep placeholder tokens case-sensitive so product names such as "Magic ToDo"
# are not rejected as an unresolved TODO marker.
PLACEHOLDERS = re.compile(r"\b(?:TODO|TBD|FIXME|PLACEHOLDER|XXX)\b|\[待补充\]|<待填写>")
EVIDENCE_MARKERS = ("【已确认】", "【页面事实】", "【合理推断】", "【建议设计】", "【未知】")

FINAL_TOPICS: dict[str, list[tuple[str, ...]]] = {
    "journey": [
        ("用户旅程", "Journey"),
        ("证据", "Evidence"),
        ("用户操作", "用户动作", "User action"),
        ("系统响应", "可见响应", "System response"),
        ("状态", "上下文", "Context"),
        ("阻力", "问题", "痛点", "Friction"),
        ("恢复", "重试", "中断", "Recovery"),
        ("机会", "建议", "Opportunity"),
        ("未知", "局限", "Limitation"),
    ],
    "architecture": [
        ("产品架构", "全景架构", "Architecture"),
        ("证据", "Evidence"),
        ("功能域", "Functional domain"),
        ("端到端", "End-to-end"),
        ("分层", "Layer"),
        ("全局上下文", "共享上下文", "Context"),
        ("模型接入", "模型边界", "Model access"),
        ("数据实体", "数据流", "Entity"),
        ("As-Is", "当前架构"),
        ("To-Be", "建议架构"),
        ("风险", "Risk"),
        ("未知", "Open question"),
    ],
    "agent-collaboration": [
        ("Agent", "智能体"),
        ("证据", "Evidence"),
        ("职责", "责任", "Responsibility"),
        ("输入", "Input"),
        ("输出", "Output"),
        ("工具", "Tool"),
        ("上下文", "Context"),
        ("交接", "协作", "Handoff"),
        ("异常", "失败", "重试", "Retry"),
        ("未知", "边界", "Boundary"),
    ],
    "agent-system-prompt": [
        ("System Prompt", "系统提示词"),
        ("功能等价", "functional equivalent"),
        ("不是", "非官方", "not original", "not the original"),
        ("边界", "Boundary"),
        ("输入", "Input"),
        ("上下文", "Context"),
        ("工作流程", "Workflow"),
        ("工具", "Tool"),
        ("状态机", "State"),
        ("异常", "失败", "回退", "Fallback"),
        ("输出", "Output"),
        ("测试", "Test"),
        ("证据", "Evidence"),
    ],
}


class FinalHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.anchor_refs: set[str] = set()
        self.remote_dependencies: list[str] = []
        self.has_viewport = False
        self.has_style = False
        self.has_main = False
        self.heading_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"] or "")
        if tag == "a" and (values.get("href") or "").startswith("#"):
            self.anchor_refs.add((values["href"] or "")[1:])
        if tag == "meta" and (values.get("name") or "").casefold() == "viewport":
            self.has_viewport = True
        if tag == "style":
            self.has_style = True
        if tag == "main":
            self.has_main = True
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.heading_count += 1
        remote = None
        if tag in {"script", "img", "iframe", "video", "audio", "source"}:
            remote = values.get("src")
        elif tag == "link" and "stylesheet" in (values.get("rel") or "").casefold():
            remote = values.get("href")
        if remote and remote.casefold().startswith(("http://", "https://", "//")):
            self.remote_dependencies.append(remote)

MODE_GROUPS: dict[str, list[tuple[str, ...]]] = {
    "experience": [
        ("执行摘要", "一句话产品定位", "结论"),
        ("证据", "事实来源"),
        ("用户旅程", "操作记录", "时间线"),
        ("问题", "风险"),
        ("启发", "建议", "改进"),
    ],
    "contract": [
        ("证据", "事实来源"),
        ("时间线", "流程"),
        ("组件清单", "组件盘点", "组件库存"),
        ("输入", "Input"),
        ("输出", "Output"),
        ("全局上下文", "共享上下文"),
        ("上游", "下游", "生产者", "消费者"),
        ("异常", "重试", "失败"),
    ],
    "prompt": [
        ("边界", "任务边界"),
        ("输入契约", "输入"),
        ("全局上下文", "上下文协议"),
        ("工作流程", "Workflow"),
        ("工具调用", "工具契约"),
        ("结果验证", "完成条件"),
        ("异常处理", "失败", "回退"),
        ("状态机", "状态"),
        ("证据追溯", "规则—证据", "规则-证据"),
        ("测试", "Test"),
    ],
    "architecture": [
        ("证据", "事实来源"),
        ("核心功能域", "功能域"),
        ("端到端", "功能流转"),
        ("分层架构", "产品架构"),
        ("Agent", "智能模块", "确定性组件"),
        ("全局上下文", "共享上下文"),
        ("知识", "平台规则"),
        ("模型接入", "模型路由", "模型契约"),
        ("数据实体", "ER图", "ER 图"),
        ("时序图", "sequenceDiagram"),
        ("As-Is", "当前架构"),
        ("To-Be", "建议架构"),
        ("架构风险", "风险"),
        ("证据追溯", "组件—证据", "组件-证据"),
        ("未知", "尚未确认"),
    ],
}
MODE_GROUPS["full"] = MODE_GROUPS["architecture"] + [
    ("组件契约", "I/O契约", "I/O 契约"),
    ("Agent协作", "多Agent", "System Prompt", "功能等价"),
    ("测试", "验证"),
]


def validate_report(path: Path, mode: str) -> list[str]:
    errors: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"cannot read report {path}: {exc}"]
    if len(text.strip()) < 500:
        errors.append("report is unexpectedly short (<500 characters)")
    if PLACEHOLDERS.search(text):
        errors.append("report contains unresolved placeholder text")
    if not any(marker in text for marker in EVIDENCE_MARKERS):
        errors.append("report contains no evidence-grade marker")
    if not re.search(r"(?m)^#{1,6}\s+", text):
        errors.append("report contains no Markdown headings")
    for alternatives in MODE_GROUPS[mode]:
        if not any(term.casefold() in text.casefold() for term in alternatives):
            errors.append(f"missing required topic group: {' / '.join(alternatives)}")
    if mode in {"contract", "architecture", "full"} and not re.search(r"E[-_ ]?\d{2,}", text, re.IGNORECASE):
        errors.append("report does not appear to cite stable evidence IDs such as E-001")
    if mode in {"architecture", "full"}:
        if "【建议设计】" not in text and "To-Be" not in text:
            errors.append("architecture report does not distinguish recommended design")
        if "【未知】" not in text and "尚未确认" not in text:
            errors.append("architecture report does not state unknowns")
    return errors


def validate_architecture_json(path: Path) -> list[str]:
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
        validate_spec(spec)
    except (OSError, json.JSONDecodeError, SpecError) as exc:
        return [f"invalid architecture JSON {path}: {exc}"]
    return []


def validate_html(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"cannot read HTML {path}: {exc}"]
    required = (
        "<!doctype html>",
        "Architecture Risks",
        "Evidence Sources",
        "Current Architecture · As-Is",
        "Recommended Architecture · To-Be",
        "data-status=",
        "data-type=",
        "data-scope=",
    )
    for token in required:
        if token not in text:
            errors.append(f"HTML missing required token: {token}")
    if PLACEHOLDERS.search(text):
        errors.append("HTML contains unresolved placeholder text")
    remote_refs = re.findall(r'''(?:src|href)=["']https?://[^"']+''', text, flags=re.IGNORECASE)
    if remote_refs:
        errors.append(f"HTML is not standalone; found remote reference: {remote_refs[0]}")
    if "fetch(" in text or "XMLHttpRequest" in text or "WebSocket(" in text:
        errors.append("HTML contains a network-capable request primitive")
    if len(text) < 5000:
        errors.append("HTML is unexpectedly small (<5000 bytes)")
    return errors


def validate_final_html(path: Path, kind: str) -> list[str]:
    errors: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"cannot read final HTML {path}: {exc}"]
    folded = text.casefold()
    parser = FinalHTMLParser()
    try:
        parser.feed(text)
    except Exception as exc:  # HTMLParser is tolerant; malformed callbacks still matter.
        errors.append(f"HTML parser error: {exc}")
    if "<!doctype html>" not in folded:
        errors.append("missing HTML5 doctype")
    if "<title" not in folded or "<h1" not in folded:
        errors.append("missing title or h1")
    if not parser.has_viewport:
        errors.append("missing viewport meta tag")
    if not parser.has_style:
        errors.append("missing inline style block")
    if not parser.has_main:
        errors.append("missing semantic main landmark")
    if parser.heading_count < 5:
        errors.append("information hierarchy is too shallow (<5 headings)")
    if "@media" not in folded:
        errors.append("missing responsive media query")
    if "print" not in folded:
        errors.append("missing print-specific styling")
    if "prefers-reduced-motion" not in folded:
        errors.append("missing reduced-motion accommodation")
    if PLACEHOLDERS.search(text):
        errors.append("contains unresolved placeholder text")
    if parser.remote_dependencies:
        errors.append(f"contains remote rendering dependency: {parser.remote_dependencies[0]}")
    if "fetch(" in text or "XMLHttpRequest" in text or "WebSocket(" in text:
        errors.append("contains a network-capable request primitive")
    broken_anchors = sorted(ref for ref in parser.anchor_refs if ref and ref not in parser.ids)
    if broken_anchors:
        errors.append(f"contains unresolved internal anchor: #{broken_anchors[0]}")
    if len(text) < 6000:
        errors.append("final HTML is unexpectedly small (<6000 bytes)")
    for alternatives in FINAL_TOPICS[kind]:
        if not any(term.casefold() in folded for term in alternatives):
            errors.append(f"missing required topic group: {' / '.join(alternatives)}")
    if not any(marker.casefold() in folded for marker in EVIDENCE_MARKERS):
        errors.append("contains no explicit evidence-grade marker")
    return errors


def validate_final_dir(path: Path, product: str) -> list[str]:
    errors: list[str] = []
    if not path.is_dir():
        return [f"final directory does not exist: {path}"]
    files = sorted(item for item in path.iterdir() if item.is_file() and item.name != ".DS_Store")
    if len(files) != 3:
        errors.append(f"final directory must contain exactly 3 files; found {len(files)}")
    non_html = [item.name for item in files if item.suffix.casefold() != ".html"]
    if non_html:
        errors.append(f"final directory contains non-HTML file: {non_html[0]}")

    expected_base = {
        f"{product}-user-journey.html": "journey",
        f"{product}-product-architecture.html": "architecture",
    }
    agent_options = {
        f"{product}-agent-collaboration.html": "agent-collaboration",
        f"{product}-agent-system-prompt.html": "agent-system-prompt",
    }
    names = {item.name for item in files}
    for name in expected_base:
        if name not in names:
            errors.append(f"missing required final file: {name}")
    selected_agents = [name for name in agent_options if name in names]
    if len(selected_agents) != 1:
        errors.append("final directory must contain exactly one Agent branch file")
    allowed = set(expected_base) | set(agent_options)
    unexpected = sorted(names - allowed)
    if unexpected:
        errors.append(f"unexpected final filename: {unexpected[0]}")

    kinds = dict(expected_base)
    kinds.update(agent_options)
    for item in files:
        if item.name in kinds:
            errors.extend(f"{item.name}: {error}" for error in validate_final_html(item, kinds[item.name]))
    return errors


def run_self_test() -> None:
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        spec_path = root / "architecture.json"
        html_path = root / "architecture.html"
        report_path = root / "analysis.md"
        spec = sample_spec()
        spec_path.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        html_path.write_text(render(spec), encoding="utf-8")
        report_path.write_text(
            """# 组件契约报告\n\n## 证据\nE-001 【已确认】 当前页面。\n\n## 时间线\n用户输入。\n\n## 组件清单\n确定性系统组件。\n\n## 输入\n输入契约。\n\n## 输出\n输出契约。\n\n## 全局上下文\n上下文字段。\n\n## 上游与下游\n生产者与消费者。\n\n## 异常与重试\n失败可恢复。\n"""
            + ("证据约束。" * 100),
            encoding="utf-8",
        )
        errors = validate_architecture_json(spec_path) + validate_html(html_path) + validate_report(report_path, "contract")
        if errors:
            raise AssertionError("; ".join(errors))

        broken = json.loads(spec_path.read_text(encoding="utf-8"))
        broken["edges"][0]["to"] = "missing-node"
        broken_path = root / "broken.json"
        broken_path.write_text(json.dumps(broken, ensure_ascii=False), encoding="utf-8")
        if not validate_architecture_json(broken_path):
            raise AssertionError("validator accepted an undefined edge endpoint")

        final_dir = root / "demo-final"
        final_dir.mkdir()

        def sample_final(title: str, topics: str) -> str:
            body = ("证据说明与可验证内容。" * 800)
            return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>:focus{{outline:2px solid}} @media (max-width:700px){{main{{padding:1rem}}}} @media print{{body{{background:#fff}}}} @media (prefers-reduced-motion: reduce){{*{{animation:none}}}}</style></head>
<body><header><a href="#content">内容</a></header><main id="content"><h1>{title}</h1>
<h2>结论</h2><p>【已确认】{topics}</p><h2>证据</h2><p>{body}</p><h2>结构</h2><p>{topics}</p>
<h2>风险</h2><p>【合理推断】边界。</p><h2>建议</h2><p>【建议设计】改进。</p><h2>未知</h2><p>【未知】待验证。</p>
</main></body></html>"""

        journey_topics = "用户旅程 Journey 用户操作 用户动作 系统响应 可见响应 状态 上下文 Context 阻力 问题 痛点 Friction 恢复 重试 中断 Recovery 机会 建议 Opportunity 未知 局限 Limitation"
        architecture_topics = "产品架构 全景架构 Architecture 功能域 Functional domain 端到端 End-to-end 分层 Layer 全局上下文 共享上下文 Context 模型接入 模型边界 Model access 数据实体 数据流 Entity As-Is 当前架构 To-Be 建议架构 风险 Risk 未知 Open question"
        prompt_topics = "System Prompt 系统提示词 功能等价 functional equivalent 不是官方原始提示词 not original 边界 Boundary 输入 Input 上下文 Context 工作流程 Workflow 工具 Tool 状态机 State 异常 失败 回退 Fallback 输出 Output 测试 Test 证据 Evidence"
        (final_dir / "demo-user-journey.html").write_text(sample_final("用户旅程", journey_topics), encoding="utf-8")
        (final_dir / "demo-product-architecture.html").write_text(sample_final("产品全景架构", architecture_topics), encoding="utf-8")
        (final_dir / "demo-agent-system-prompt.html").write_text(sample_final("Agent System Prompt", prompt_topics), encoding="utf-8")
        final_errors = validate_final_dir(final_dir, "demo")
        if final_errors:
            raise AssertionError("valid final directory rejected: " + "; ".join(final_errors))

        (final_dir / "internal-notes.md").write_text("must not ship", encoding="utf-8")
        if not validate_final_dir(final_dir, "demo"):
            raise AssertionError("validator accepted an internal working file in final directory")
    print("PASS validate_deliverables self-test")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="Markdown report to validate")
    parser.add_argument("--mode", choices=sorted(MODE_GROUPS), default="full", help="Expected report mode")
    parser.add_argument("--architecture-json", type=Path, help="Architecture JSON to validate")
    parser.add_argument("--html", type=Path, help="Standalone architecture HTML to validate")
    parser.add_argument("--final-dir", type=Path, help="Directory containing exactly three full-mode final HTML files")
    parser.add_argument("--product", help="Stable product slug used by --final-dir filenames")
    parser.add_argument("--self-test", action="store_true", help="Run isolated positive and negative tests")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        return 0
    if not any((args.report, args.architecture_json, args.html, args.final_dir)):
        parser.error("provide --report, --architecture-json, --html, --final-dir, or --self-test")
    if args.final_dir and not args.product:
        parser.error("--product is required with --final-dir")

    checks: list[tuple[str, list[str]]] = []
    if args.report:
        checks.append((str(args.report), validate_report(args.report, args.mode)))
    if args.architecture_json:
        checks.append((str(args.architecture_json), validate_architecture_json(args.architecture_json)))
    if args.html:
        checks.append((str(args.html), validate_html(args.html)))
    if args.final_dir:
        checks.append((str(args.final_dir), validate_final_dir(args.final_dir, args.product)))

    failed = False
    for target, errors in checks:
        if errors:
            failed = True
            print(f"FAIL {target}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"PASS {target}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
