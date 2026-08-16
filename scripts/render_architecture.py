#!/usr/bin/env python3
"""Render an evidence-graded architecture JSON document as standalone HTML."""

from __future__ import annotations

import argparse
import html
import json
import tempfile
from pathlib import Path
from typing import Any


STATUS_LABELS = {
    "confirmed": "【已确认】",
    "inferred": "【合理推断】",
    "recommended": "【建议设计】",
    "unknown": "【未知】",
}
TYPE_LABELS = {
    "agent": "明确 Agent",
    "intelligent": "智能能力模块",
    "deterministic": "确定性系统组件",
    "page": "页面交互组件",
    "external": "外部服务",
    "data": "数据 / 全局上下文",
    "infrastructure": "基础设施 / 治理",
    "unknown": "未知",
}
SCOPES = {"as-is", "to-be", "both"}


class SpecError(ValueError):
    """Raised when an architecture specification violates the contract."""


def require_text(obj: dict[str, Any], key: str, where: str) -> str:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise SpecError(f"{where}.{key} must be a non-empty string")
    return value.strip()


def list_of_text(value: Any, where: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise SpecError(f"{where} must be a list of strings")
    return [item.strip() for item in value if item.strip()]


def validate_spec(spec: Any) -> dict[str, Any]:
    if not isinstance(spec, dict):
        raise SpecError("root must be an object")
    require_text(spec, "title", "root")

    sources = spec.get("sources", [])
    if not isinstance(sources, list):
        raise SpecError("root.sources must be a list")
    source_ids: set[str] = set()
    for index, source in enumerate(sources):
        where = f"sources[{index}]"
        if not isinstance(source, dict):
            raise SpecError(f"{where} must be an object")
        source_id = require_text(source, "id", where)
        if source_id in source_ids:
            raise SpecError(f"duplicate source id: {source_id}")
        source_ids.add(source_id)
        require_text(source, "label", where)
        grade = source.get("grade", "confirmed")
        if grade not in STATUS_LABELS:
            raise SpecError(f"{where}.grade has unknown value: {grade}")

    layers = spec.get("layers")
    if not isinstance(layers, list) or not layers:
        raise SpecError("root.layers must be a non-empty list")

    node_ids: set[str] = set()
    evidence_refs: list[tuple[str, str]] = []
    for layer_index, layer in enumerate(layers):
        where = f"layers[{layer_index}]"
        if not isinstance(layer, dict):
            raise SpecError(f"{where} must be an object")
        require_text(layer, "id", where)
        require_text(layer, "name", where)
        nodes = layer.get("nodes")
        if not isinstance(nodes, list) or not nodes:
            raise SpecError(f"{where}.nodes must be a non-empty list")
        for node_index, node in enumerate(nodes):
            node_where = f"{where}.nodes[{node_index}]"
            if not isinstance(node, dict):
                raise SpecError(f"{node_where} must be an object")
            node_id = require_text(node, "id", node_where)
            if node_id in node_ids:
                raise SpecError(f"duplicate node id: {node_id}")
            node_ids.add(node_id)
            require_text(node, "name", node_where)
            require_text(node, "responsibility", node_where)
            node_type = node.get("type")
            status = node.get("status")
            scope = node.get("scope", "as-is")
            if node_type not in TYPE_LABELS:
                raise SpecError(f"{node_where}.type has unknown value: {node_type}")
            if status not in STATUS_LABELS:
                raise SpecError(f"{node_where}.status has unknown value: {status}")
            if scope not in SCOPES:
                raise SpecError(f"{node_where}.scope has unknown value: {scope}")
            evidence = list_of_text(node.get("evidence"), f"{node_where}.evidence")
            if status in {"confirmed", "inferred"} and not evidence:
                raise SpecError(f"{node_where} requires evidence for status {status}")
            evidence_refs.extend((node_where, ref) for ref in evidence)
            list_of_text(node.get("inputs"), f"{node_where}.inputs")
            list_of_text(node.get("outputs"), f"{node_where}.outputs")

    edges = spec.get("edges", [])
    if not isinstance(edges, list):
        raise SpecError("root.edges must be a list")
    for index, edge in enumerate(edges):
        where = f"edges[{index}]"
        if not isinstance(edge, dict):
            raise SpecError(f"{where} must be an object")
        source = require_text(edge, "from", where)
        target = require_text(edge, "to", where)
        require_text(edge, "label", where)
        if source not in node_ids or target not in node_ids:
            raise SpecError(f"{where} references undefined node: {source} -> {target}")
        if edge.get("status") not in STATUS_LABELS:
            raise SpecError(f"{where}.status has unknown value")
        if edge.get("scope", "as-is") not in SCOPES:
            raise SpecError(f"{where}.scope has unknown value")

    if source_ids:
        unknown_refs = [(where, ref) for where, ref in evidence_refs if ref not in source_ids]
        if unknown_refs:
            where, ref = unknown_refs[0]
            raise SpecError(f"{where} references undefined evidence: {ref}")

    for key in ("as_is", "to_be"):
        list_of_text(spec.get(key), f"root.{key}")

    risks = spec.get("risks", [])
    if not isinstance(risks, list):
        raise SpecError("root.risks must be a list")
    for index, risk in enumerate(risks):
        where = f"risks[{index}]"
        if not isinstance(risk, dict):
            raise SpecError(f"{where} must be an object")
        require_text(risk, "id", where)
        require_text(risk, "severity", where)
        require_text(risk, "title", where)
        require_text(risk, "detail", where)

    questions = spec.get("questions", [])
    if not isinstance(questions, list):
        raise SpecError("root.questions must be a list")
    for index, question in enumerate(questions):
        where = f"questions[{index}]"
        if not isinstance(question, dict):
            raise SpecError(f"{where} must be an object")
        require_text(question, "question", where)
        require_text(question, "answer", where)
        if question.get("status", "unknown") not in STATUS_LABELS:
            raise SpecError(f"{where}.status has unknown value")
    return spec


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def render_list(items: list[str], empty: str = "—") -> str:
    if not items:
        return f'<span class="muted">{esc(empty)}</span>'
    return "<ul>" + "".join(f"<li>{esc(item)}</li>" for item in items) + "</ul>"


def render(spec: dict[str, Any]) -> str:
    spec = validate_spec(spec)
    title = esc(spec["title"])
    subtitle = esc(spec.get("subtitle", "Evidence-graded product architecture"))
    summary = esc(spec.get("summary", ""))
    generated_at = esc(spec.get("generated_at", ""))
    nodes = [node for layer in spec["layers"] for node in layer["nodes"]]
    status_counts = {key: sum(node["status"] == key for node in nodes) for key in STATUS_LABELS}

    filter_buttons = ['<button class="filter active" data-filter-kind="all" data-filter-value="all">全部</button>']
    filter_buttons += [
        f'<button class="filter" data-filter-kind="status" data-filter-value="{key}">{esc(label)} {status_counts[key]}</button>'
        for key, label in STATUS_LABELS.items()
    ]
    filter_buttons += [
        f'<button class="filter" data-filter-kind="scope" data-filter-value="{scope}">{esc(scope)}</button>'
        for scope in ("as-is", "to-be")
    ]

    layer_html: list[str] = []
    for layer in spec["layers"]:
        cards: list[str] = []
        for node in layer["nodes"]:
            evidence = list_of_text(node.get("evidence"), "node.evidence")
            detail_data = json.dumps(
                {
                    "name": node["name"],
                    "type": TYPE_LABELS[node["type"]],
                    "status": STATUS_LABELS[node["status"]],
                    "scope": node.get("scope", "as-is"),
                    "responsibility": node["responsibility"],
                    "inputs": node.get("inputs", []),
                    "outputs": node.get("outputs", []),
                    "evidence": evidence,
                    "detail": node.get("detail", ""),
                },
                ensure_ascii=False,
            )
            cards.append(
                f'''<button class="node status-{esc(node["status"])} type-{esc(node["type"])}"
                    data-status="{esc(node["status"])}" data-type="{esc(node["type"])}"
                    data-scope="{esc(node.get("scope", "as-is"))}" data-detail="{esc(detail_data)}">
                    <span class="node-top"><span class="type">{esc(TYPE_LABELS[node["type"]])}</span>
                    <span class="grade">{esc(STATUS_LABELS[node["status"]])}</span></span>
                    <strong>{esc(node["name"])}</strong>
                    <span class="responsibility">{esc(node["responsibility"])}</span>
                    <span class="evidence">证据：{esc(", ".join(evidence) or "—")}</span>
                </button>'''
            )
        layer_html.append(
            f'''<section class="layer" data-layer="{esc(layer["id"])}">
                <header><h2>{esc(layer["name"])}</h2><p>{esc(layer.get("description", ""))}</p></header>
                <div class="nodes">{"".join(cards)}</div>
            </section>'''
        )

    edge_rows = "".join(
        f'''<tr class="edge-row" data-status="{esc(edge["status"])}" data-scope="{esc(edge.get("scope", "as-is"))}">
            <td><code>{esc(edge["from"])}</code></td><td>→</td><td><code>{esc(edge["to"])}</code></td>
            <td>{esc(edge["label"])}</td><td>{esc(STATUS_LABELS[edge["status"]])}</td><td>{esc(edge.get("scope", "as-is"))}</td>
        </tr>'''
        for edge in spec.get("edges", [])
    ) or '<tr><td colspan="6" class="muted">No explicit edges supplied.</td></tr>'

    source_rows = "".join(
        f'''<tr><td><code>{esc(source["id"])}</code></td><td>{esc(source["label"])}</td>
            <td>{esc(STATUS_LABELS[source.get("grade", "confirmed")])}</td><td>{esc(source.get("detail", ""))}</td></tr>'''
        for source in spec.get("sources", [])
    ) or '<tr><td colspan="4" class="muted">No source ledger supplied.</td></tr>'

    risk_cards = "".join(
        f'''<article class="risk"><span class="severity">{esc(risk["severity"])}</span>
            <h3>{esc(risk["id"])} · {esc(risk["title"])}</h3><p>{esc(risk["detail"])}</p>
            <small>证据：{esc(", ".join(list_of_text(risk.get("evidence"), "risk.evidence")) or "—")}</small></article>'''
        for risk in spec.get("risks", [])
    ) or '<p class="muted">No risks supplied.</p>'

    question_cards = "".join(
        f'''<article class="question"><h3>{esc(question["question"])}</h3>
            <p><span class="badge status-{esc(question.get("status", "unknown"))}">{esc(STATUS_LABELS[question.get("status", "unknown")])}</span>
            {esc(question["answer"])}</p></article>'''
        for question in spec.get("questions", [])
    ) or '<p class="muted">No open questions supplied.</p>'

    type_legend = "".join(f'<span><i class="dot type-{key}"></i>{esc(label)}</span>' for key, label in TYPE_LABELS.items())
    status_legend = "".join(f'<span><i class="dot status-{key}"></i>{esc(label)}</span>' for key, label in STATUS_LABELS.items())

    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>
:root{{--bg:#f4f7fb;--panel:#fff;--ink:#152033;--muted:#68758a;--line:#dce4ef;--accent:#315efb;--confirmed:#15803d;--inferred:#b45309;--recommended:#7c3aed;--unknown:#64748b;--shadow:0 12px 32px rgba(29,44,78,.08)}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}button{{font:inherit}}.wrap{{max-width:1440px;margin:auto;padding:32px}}.hero{{background:linear-gradient(135deg,#14213d,#253b73 70%,#315efb);color:white;padding:34px;border-radius:24px;box-shadow:var(--shadow)}}.hero h1{{font-size:clamp(28px,4vw,52px);line-height:1.1;margin:0 0 10px}}.hero p{{max-width:880px;color:#dbe7ff;margin:8px 0}}.meta{{font-size:13px;opacity:.8}}.metrics{{display:grid;grid-template-columns:repeat(4,minmax(120px,1fr));gap:12px;margin:20px 0}}.metric,.panel,.layer{{background:var(--panel);border:1px solid var(--line);border-radius:18px;box-shadow:var(--shadow)}}.metric{{padding:16px}}.metric strong{{font-size:28px;display:block}}.metric span{{color:var(--muted)}}.toolbar{{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:8px;padding:14px;margin:18px 0;background:rgba(244,247,251,.94);backdrop-filter:blur(12px);border:1px solid var(--line);border-radius:16px}}.filter{{border:1px solid var(--line);background:white;color:var(--ink);padding:8px 12px;border-radius:999px;cursor:pointer}}.filter.active{{background:var(--ink);color:white;border-color:var(--ink)}}.legend{{display:flex;gap:16px;flex-wrap:wrap;padding:14px 18px;margin:18px 0}}.legend span{{display:inline-flex;align-items:center;gap:7px;color:var(--muted)}}.dot{{width:10px;height:10px;border-radius:50%;display:inline-block;background:#94a3b8}}.status-confirmed{{--status:var(--confirmed)}}.status-inferred{{--status:var(--inferred)}}.status-recommended{{--status:var(--recommended)}}.status-unknown{{--status:var(--unknown)}}.dot.status-confirmed{{background:var(--confirmed)}}.dot.status-inferred{{background:var(--inferred)}}.dot.status-recommended{{background:var(--recommended)}}.dot.status-unknown{{background:var(--unknown)}}.dot.type-agent{{background:#dc2626}}.dot.type-intelligent{{background:#2563eb}}.dot.type-deterministic{{background:#0f766e}}.dot.type-page{{background:#9333ea}}.dot.type-external{{background:#c2410c}}.dot.type-data{{background:#0369a1}}.dot.type-infrastructure{{background:#475569}}.layer{{margin:16px 0;overflow:hidden}}.layer header{{padding:18px 20px;border-bottom:1px solid var(--line);background:#fbfdff}}.layer h2{{margin:0;font-size:20px}}.layer header p{{margin:4px 0 0;color:var(--muted)}}.nodes{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;padding:16px}}.node{{text-align:left;border:1px solid var(--line);border-left:5px solid var(--status);background:#fff;padding:14px;border-radius:13px;cursor:pointer;transition:.18s ease;min-height:156px;color:var(--ink)}}.node:hover,.node:focus{{transform:translateY(-2px);box-shadow:0 10px 24px rgba(30,55,100,.13);outline:2px solid #bdd0ff}}.node-top{{display:flex;justify-content:space-between;gap:8px;font-size:11px;color:var(--muted)}}.node strong{{display:block;font-size:17px;margin:12px 0 6px}}.responsibility,.evidence{{display:block}}.responsibility{{color:#334155}}.evidence{{font-size:11px;color:var(--muted);margin-top:12px}}.panel{{padding:22px;margin:18px 0;overflow:auto}}.panel h2{{margin-top:0}}.two-col{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}.as-is{{border-top:5px solid #2563eb}}.to-be{{border-top:5px solid #7c3aed}}table{{border-collapse:collapse;width:100%;min-width:720px}}th,td{{padding:10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}th{{color:var(--muted);font-size:12px;text-transform:uppercase}}code{{background:#eef2f8;padding:2px 5px;border-radius:5px}}.risk,.question{{border:1px solid var(--line);border-radius:12px;padding:14px;margin:10px 0}}.risk h3,.question h3{{margin:4px 0}}.severity,.badge{{display:inline-block;border-radius:999px;padding:3px 8px;font-size:11px;font-weight:700;background:#eef2f8}}.badge{{color:var(--status);border:1px solid var(--status);background:white}}.muted{{color:var(--muted)}}.hidden{{display:none!important}}dialog{{border:0;border-radius:18px;max-width:680px;width:calc(100% - 32px);box-shadow:0 28px 80px rgba(0,0,0,.3);padding:0}}dialog::backdrop{{background:rgba(15,23,42,.6)}}.dialog-body{{padding:24px}}.dialog-head{{display:flex;justify-content:space-between;gap:16px}}.close{{border:0;background:#eef2f8;border-radius:50%;width:34px;height:34px;cursor:pointer}}.detail-grid{{display:grid;grid-template-columns:130px 1fr;gap:8px;margin-top:18px}}.detail-grid dt{{color:var(--muted)}}.detail-grid dd{{margin:0}}ul{{padding-left:20px}}@media(max-width:800px){{.wrap{{padding:16px}}.metrics,.two-col{{grid-template-columns:1fr 1fr}}.nodes{{grid-template-columns:1fr}}}}@media(max-width:520px){{.metrics,.two-col{{grid-template-columns:1fr}}}}
</style></head><body><main class="wrap">
<header class="hero"><div class="meta">{generated_at}</div><h1>{title}</h1><p>{subtitle}</p><p>{summary}</p></header>
<section class="metrics"><div class="metric"><strong>{len(spec['layers'])}</strong><span>架构层</span></div><div class="metric"><strong>{len(nodes)}</strong><span>组件节点</span></div><div class="metric"><strong>{len(spec.get('edges', []))}</strong><span>数据 / 调用关系</span></div><div class="metric"><strong>{len(spec.get('risks', []))}</strong><span>架构风险</span></div></section>
<nav class="toolbar" aria-label="Architecture filters">{''.join(filter_buttons)}</nav>
<section class="panel legend"><strong>证据等级</strong>{status_legend}<strong>组件类型</strong>{type_legend}</section>
<section id="architecture">{''.join(layer_html)}</section>
<section class="two-col"><article class="panel as-is"><h2>Current Architecture · As-Is</h2>{render_list(list_of_text(spec.get('as_is'), 'as_is'))}</article><article class="panel to-be"><h2>Recommended Architecture · To-Be</h2>{render_list(list_of_text(spec.get('to_be'), 'to_be'))}</article></section>
<section class="panel"><h2>Relations</h2><table><thead><tr><th>From</th><th></th><th>To</th><th>Contract / Data</th><th>Grade</th><th>Scope</th></tr></thead><tbody>{edge_rows}</tbody></table></section>
<section class="panel"><h2>Architecture Risks</h2>{risk_cards}</section>
<section class="panel"><h2>Key Questions</h2>{question_cards}</section>
<section class="panel"><h2>Evidence Sources</h2><table><thead><tr><th>ID</th><th>Source</th><th>Grade</th><th>Detail / limitation</th></tr></thead><tbody>{source_rows}</tbody></table></section>
</main><dialog id="detail-dialog"><div class="dialog-body"><div class="dialog-head"><h2 id="detail-title">Node detail</h2><button class="close" aria-label="Close">×</button></div><dl class="detail-grid" id="detail-content"></dl></div></dialog>
<script>
const buttons=[...document.querySelectorAll('.filter')];let selected={{kind:'all',value:'all'}};
function applyFilter(){{document.querySelectorAll('.node,.edge-row').forEach(el=>{{let show=selected.kind==='all'||el.dataset[selected.kind]===selected.value||(selected.kind==='scope'&&el.dataset.scope==='both');el.classList.toggle('hidden',!show)}});document.querySelectorAll('.layer').forEach(layer=>layer.classList.toggle('hidden',!layer.querySelector('.node:not(.hidden)')))}}
buttons.forEach(btn=>btn.addEventListener('click',()=>{{buttons.forEach(x=>x.classList.remove('active'));btn.classList.add('active');selected={{kind:btn.dataset.filterKind,value:btn.dataset.filterValue}};applyFilter()}}));
const dialog=document.getElementById('detail-dialog'),content=document.getElementById('detail-content'),titleEl=document.getElementById('detail-title');
function addRow(label,value){{let dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=label;if(Array.isArray(value)){{let ul=document.createElement('ul');(value.length?value:['—']).forEach(v=>{{let li=document.createElement('li');li.textContent=v;ul.appendChild(li)}});dd.appendChild(ul)}}else{{dd.textContent=value||'—'}}content.append(dt,dd)}}
document.querySelectorAll('.node').forEach(node=>node.addEventListener('click',()=>{{let data=JSON.parse(node.dataset.detail);titleEl.textContent=data.name;content.replaceChildren();[['类型',data.type],['证据等级',data.status],['范围',data.scope],['职责',data.responsibility],['输入',data.inputs],['输出',data.outputs],['证据',data.evidence],['细节 / 未知',data.detail]].forEach(x=>addRow(x[0],x[1]));dialog.showModal()}}));
dialog.querySelector('.close').addEventListener('click',()=>dialog.close());dialog.addEventListener('click',e=>{{if(e.target===dialog)dialog.close()}});
</script></body></html>'''


def sample_spec() -> dict[str, Any]:
    return {
        "title": "Renderer Self-Test",
        "summary": "This file verifies rendering, filtering, and evidence constraints.",
        "generated_at": "self-test",
        "sources": [{"id": "E-001", "label": "Observed input", "grade": "confirmed", "detail": "Synthetic self-test evidence"}],
        "layers": [
            {
                "id": "interaction",
                "name": "Interaction",
                "description": "Input surface",
                "nodes": [{"id": "ui", "name": "Workspace", "type": "page", "status": "confirmed", "scope": "as-is", "responsibility": "Collect input", "inputs": ["action"], "outputs": ["request"], "evidence": ["E-001"]}],
            },
            {
                "id": "application",
                "name": "Application",
                "nodes": [{"id": "core", "name": "Core Service", "type": "deterministic", "status": "inferred", "scope": "both", "responsibility": "Validate and route", "inputs": ["request"], "outputs": ["state"], "evidence": ["E-001"]}],
            },
        ],
        "edges": [{"from": "ui", "to": "core", "label": "request", "status": "inferred", "scope": "as-is"}],
        "as_is": ["Input is visible"],
        "to_be": ["Add explicit schema validation"],
        "risks": [{"id": "R-001", "severity": "P2", "title": "Ambiguous contract", "detail": "Detect malformed input and return a recoverable error", "evidence": ["E-001"]}],
        "questions": [{"question": "Which backend is used?", "answer": "Unknown", "status": "unknown"}],
    }


def run_self_test() -> None:
    document = render(sample_spec())
    required = ["<!doctype html>", "Renderer Self-Test", "【已确认】", "Current Architecture", "data-status"]
    missing = [token for token in required if token not in document]
    if missing:
        raise AssertionError(f"rendered HTML missing: {missing}")
    with tempfile.TemporaryDirectory() as directory:
        output = Path(directory) / "architecture.html"
        output.write_text(document, encoding="utf-8")
        if output.stat().st_size < 5000:
            raise AssertionError("rendered HTML is unexpectedly small")
    print("PASS render_architecture self-test")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Architecture JSON file")
    parser.add_argument("--output", type=Path, help="Standalone HTML output")
    parser.add_argument("--self-test", action="store_true", help="Run an isolated renderer smoke test")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        return 0
    if not args.input or not args.output:
        parser.error("--input and --output are required unless --self-test is used")
    try:
        spec = json.loads(args.input.read_text(encoding="utf-8"))
        document = render(spec)
    except (OSError, json.JSONDecodeError, SpecError) as exc:
        parser.exit(2, f"ERROR: {exc}\n")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(document, encoding="utf-8")
    print(f"WROTE {args.output} ({args.output.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
