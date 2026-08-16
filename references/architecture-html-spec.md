# Standalone Architecture HTML Specification

Use `scripts/render_architecture.py` to turn an evidence-graded JSON model into one self-contained HTML file. The renderer has no third-party dependencies and does not fetch network resources. In `full` mode, treat this renderer as an optional internal starting point: the delivered architecture page must also satisfy [final-html-ui.md](final-html-ui.md) and belong to the exactly-three-file final set.

## 1. JSON schema

```json
{
  "title": "Example Product Architecture",
  "subtitle": "Evidence-graded As-Is and To-Be model",
  "summary": "One-paragraph conclusion.",
  "generated_at": "2026-08-14",
  "sources": [
    {"id": "E-001", "label": "Observed main flow", "grade": "confirmed", "detail": "Visible result and limitation"}
  ],
  "layers": [
    {
      "id": "interaction",
      "name": "Interaction and Workspace",
      "description": "User-visible input and state presentation",
      "nodes": [
        {
          "id": "ui-main",
          "name": "Main Workspace",
          "type": "page",
          "status": "confirmed",
          "scope": "as-is",
          "responsibility": "Collect input and display state",
          "inputs": ["User action"],
          "outputs": ["Validated request"],
          "evidence": ["E-001"],
          "detail": "Limits and open questions"
        }
      ]
    }
  ],
  "edges": [
    {
      "from": "ui-main",
      "to": "app-core",
      "label": "Validated request",
      "status": "confirmed",
      "scope": "as-is"
    }
  ],
  "as_is": ["Confirmed current behavior", "Clearly labeled inference"],
  "to_be": ["Recommended control linked to a risk"],
  "risks": [
    {"id": "R-001", "severity": "P1", "title": "State conflict", "detail": "Trigger, consequence, detection and mitigation", "evidence": ["E-002"]}
  ],
  "questions": [
    {"question": "Is one model shared?", "answer": "Unknown from current evidence", "status": "unknown"}
  ]
}
```

## 2. Enumerations

### Node `type`

- `agent`
- `intelligent`
- `deterministic`
- `page`
- `external`
- `data`
- `infrastructure`
- `unknown`

### Evidence `status`

- `confirmed` → `【已确认】`
- `inferred` → `【合理推断】`
- `recommended` → `【建议设计】`
- `unknown` → `【未知】`

### `scope`

- `as-is`
- `to-be`
- `both`

The renderer rejects unknown types, statuses, scopes, duplicate node IDs, undefined edge endpoints, missing evidence references, and empty layers.

## 3. Authoring requirements

- Keep node names short; put nuance in `responsibility` and `detail`.
- Every node must include at least one evidence ID unless its status is `recommended` or `unknown`.
- Every edge needs its own status; do not inherit certainty from either endpoint.
- Use `sources` for evidence references, not raw sensitive data.
- Put proposals in `scope: to-be` with `status: recommended`.
- Do not add To-Be edges to As-Is nodes without making the scope explicit.
- Keep key questions honest; “unknown” is a valid answer.

## 4. Commands

Render:

```bash
python3 scripts/render_architecture.py \
  --input product-architecture.json \
  --output product_architecture.html
```

Validate model and HTML:

```bash
python3 scripts/validate_deliverables.py \
  --architecture-json product-architecture.json \
  --html product_architecture.html
```

Run the renderer's built-in smoke test:

```bash
python3 scripts/render_architecture.py --self-test
```

## 5. HTML acceptance criteria

- One portable `.html` file with inline CSS and JavaScript.
- No remote scripts, fonts, images, trackers, or network requests.
- Title, summary, evidence legend, type legend, and counts.
- Filters for status, type, and As-Is/To-Be scope.
- Layered node view with click-to-inspect details.
- Visible edge list so data flow remains accessible without graphical layout assumptions.
- Evidence sources, risks, key questions, As-Is, and To-Be sections.
- Responsive layout and keyboard-accessible interactive elements.
- Evidence grades shown as text as well as color.
- Safe HTML escaping for all user/product content.
