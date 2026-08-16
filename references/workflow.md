# Staged Product Interpretation Workflow

## Stage 0 — Preflight and evidence inventory

### Inputs

- Product name and official pages.
- Main user problem and stable test case.
- Requested mode and depth.
- Existing reports, screenshots, state, and operation history.
- Permission and sensitive-data boundaries.

### Actions

1. List available evidence and identify gaps that matter to the requested output.
2. Mark evidence as current, historical, official-description-only, or user-provided.
3. Decide whether new browser work is necessary. Prefer reusing valid evidence over rerunning a full test.
4. Define a main case, optional control variations, and safe edge cases.
5. Establish artifact names before collection so evidence stays traceable.

### Exit

- Scope and mode are clear.
- The evidence ledger exists.
- Any mutation is specifically authorized and isolated.

## Stage 1 — Experience and journey reconstruction

### Test axes

Use only axes relevant to the product:

- First entry and time to first value.
- Primary input and parsing.
- Control parameters and granularity.
- Creation, edit, reorder, delete, undo, completion, and restore.
- AI generation, regeneration, correction, and refusal.
- Cross-page or cross-mode handoff.
- Estimation, prioritization, recommendation, or execution guidance.
- Interruption, refresh, reopen, and state consistency.
- Empty, short, vague, already-small, repeated, slow, failed, and double-trigger inputs.
- Accessibility, mobile layout, discoverability, feedback, and error recovery.

### Journey table

| Order | User or system action | Visible change | Inferred data change | Executor type | Evidence ID | Result |
| --- | --- | --- | --- | --- | --- | --- |

Executor type must be one of: `用户`、`明确Agent`、`智能能力模块`、`确定性系统组件`、`页面交互组件`、`外部服务`、`未知`.

### Quality lens

Assess whether the product reduces cognitive load and creates a next action. For generated steps, check action, object, context, completion criterion, order, dependencies, duplication, over-decomposition, and compatibility with current user progress.

### Exit

- The primary journey is reproducible from evidence.
- Important state transitions and recovery paths are recorded.
- Comparison claims use controlled inputs.

## Stage 2 — Capability and component contracts

### 2.1 Start with capabilities

Create a candidate capability list from observed behavior. Do not predeclare a number of Agents. Merge candidates that share a trigger, input, output, and lifecycle unless evidence supports separation.

### 2.2 Type the inventory

| Name | Type | First evidence | Responsibility | Trigger | Upstream | Downstream | Grade |
| --- | --- | --- | --- | --- | --- | --- | --- |

If a name is analyst-created, append: “功能性命名，并非产品官方组件名称。”

### 2.3 Capture six input classes

For each material component, check:

1. **Current user input** — text, action, selected object, control value, confirmation, correction, interruption.
2. **Long-term user information** — locale, timezone, preferences, historical behavior, plan, permissions; only when visible.
3. **Current global context** — object IDs, hierarchy, state, order, filters, execution state, error, sync, undo history.
4. **Upstream output** — structured fields, normalized object, candidates, scores, status, provenance.
5. **Platform rules and knowledge** — limits, schemas, granularity, policy, ranking, validation, retry, safety.
6. **Tool/runtime results** — success, partial output, timeout, error, persistence result, downstream acceptance.

Mark each item `required`, `optional`, `conditional`, or `unknown` and attach evidence IDs.

### 2.4 Capture observable decisions

Do not invent hidden reasoning. State only decisions evidenced by different outcomes, such as:

- Input sufficient vs. clarification required.
- One object vs. multiple objects.
- Already actionable vs. needs decomposition.
- Valid vs. duplicate or conflicting state.
- Retryable vs. terminal failure.
- Deterministic routing vs. intelligent selection remains unknown.

### 2.5 Capture tools and outputs

For each tool or system capability, document:

- Functional name and whether official.
- Caller and trigger.
- Required inputs and constraints.
- Success, partial, and failure outputs.
- State mutation and idempotency.
- Timeout, retry, cancel, undo, and observability.
- Permission and privacy boundary.

For outputs, separate:

- User-visible natural language.
- UI state and interaction output.
- Structured data.
- Global context writes.
- Downstream handoff.

### 2.6 Complete the contract card

Each material component needs:

1. Type and evidence grade.
2. Core goal.
3. Trigger conditions.
4. Input contract.
5. Observable decisions.
6. Tool/system calls.
7. Output contract.
8. Global-context reads/writes.
9. Upstream dependency.
10. Downstream handoff.
11. Completion conditions.
12. Exceptions, retry, cancel, and rollback.
13. Capability boundary.
14. Unknowns and focused verification tests.

### 2.7 Build shared context and data flow

Create a field table:

| Field | Meaning | Producer | Consumer | Read/write event | Persistence evidence | Grade |
| --- | --- | --- | --- | --- | --- | --- |

Create a producer-consumer table:

| Data object | Producer | Consumer | Handoff trigger | Validation | Failure behavior | Evidence |
| --- | --- | --- | --- | --- | --- | --- |

Flag data without an owner, duplicated writers, consumers without producers, cross-page conflicts, and state that survives refresh without confirmed storage technology.

## Stage 3 — Select and specify the Agent deliverable

### Evidence-based branch

For `full`, decide the third final output after the component inventory is evidence-graded:

1. Choose **multi-Agent collaboration** only when evidence supports multiple Agents with distinct responsibilities, lifecycle boundaries, and handoffs.
2. Choose **single-Agent functional-equivalent System Prompt** when clear multi-Agent evidence is absent. This is the default under uncertainty; it does not assert that the product internally uses only one Agent.
3. If direct product claims and observed behavioral evidence materially conflict, stop before generating the third deliverable and ask the user to choose. Record the conflict and both interpretations; do not choose silently.

### Multi-Agent collaboration branch

Specify the Agent roster, orchestration/routing, typed inputs and outputs, tools, context reads/writes, producer-consumer handoffs, completion conditions, and failure/retry/cancel semantics. Include main, correction, partial-failure, and recovery flows. Mark analyst-created names and keep unobserved orchestration details unknown.

### Single-Agent functional-equivalent prompt branch

### Boundary first

Answer before writing the prompt:

- What problem does this module solve?
- What exact event triggers it?
- What is upstream and downstream?
- What work belongs elsewhere?
- What makes it stop, ask, retry, or hand off?
- Which behaviors are confirmed, inferred, recommended, or unknown?

### Required prompt sections

1. Role.
2. Core goal.
3. Allowed, prohibited, delegated, and ask-user boundaries.
4. Input contract.
5. Global context protocol.
6. Workflow.
7. Tool-call rules.
8. User confirmation mechanism.
9. Result validation.
10. Modification and rollback.
11. Error handling.
12. State machine.
13. Downstream handoff.
14. Completion conditions.
15. Output format.

Call it a “功能等价 System Prompt” and state that it is not the product's recovered original prompt.

### Rule traceability

| Rule ID | Prompt rule | Evidence ID | Grade | Why needed | Test ID |
| --- | --- | --- | --- | --- | --- |

### Minimum tests

- Normal input.
- Control value low/mid/high or equivalent variation.
- Already-small input.
- Ambiguous or incomplete input.
- Existing child/state conflict.
- User correction or rejection.
- Tool timeout or failure.
- Interruption and resume.
- Duplicate trigger or idempotency.
- Downstream handoff failure.

## Stage 4 — Full architecture reverse engineering

### 4.1 Functional domains and end-to-end flows

Identify product domains, then describe each core flow as:

`entry → parsing → validation → intelligence/rules → state write → display → correction → handoff → persistence/recovery`.

For each step record actor, input, output, read context, write context, tool/service, evidence, and failure path.

### 4.2 Layered architecture

Use layers only when supported or analytically useful:

1. User and channels.
2. Interaction and workspace.
3. Product application.
4. Orchestration, Agent, and intelligent modules.
5. Tools and deterministic services.
6. Model access and routing.
7. Global context and data.
8. Knowledge and platform rules.
9. Infrastructure, security, and governance.

For each node record ID, type, responsibility, inputs, outputs, owner, evidence grade, and open question.

### 4.3 Global-context architecture

Model contexts based on product needs, not fixed names. Typical candidates:

- User/device/session context.
- Workspace/project/list context.
- Current object graph or task tree.
- Intelligence result and provenance.
- Execution/run state.
- Import/compiler context.
- History, undo, and audit context.
- Workflow/error state.
- Sync and persistence state.
- Evaluation and feedback context.

For each context specify fields, producer, readers, writers, lifecycle, consistency rule, privacy class, evidence, and unknowns.

### 4.4 Knowledge and platform rules

Separate model behavior from platform rules. Inventory schemas, taxonomies, control mappings, limits, validation, ranking, aggregation, completion propagation, permission, safety, retry, and conflict policies. Mark whether each is observed, inferred, recommended, or unknown.

### 4.5 Model access

Describe only the observable contract unless official evidence confirms more:

- Request type and required structured input.
- Output schema and validation.
- Routing or fallback as unknown or recommended.
- Timeout, retry, rate limit, observability, safety, and cost controls.

Do not guess provider, model, temperature, prompt chain, or Agent framework.

### 4.6 Data model

Create an entity table and Mermaid ER diagram. Every relationship needs an evidence grade. Distinguish visible fields from proposed backend fields.

### 4.7 Sequences

Include at least:

- Primary successful flow.
- User correction or rejection.
- Failure/retry/fallback.
- Interruption/resume or cross-page synchronization when relevant.

### 4.8 As-Is, To-Be, risks, and traceability

- `As-Is`: only confirmed and clearly labeled inferred components.
- `To-Be`: proposed controls and components linked to observed problems.
- Risks: severity, trigger, consequence, detection, mitigation, evidence.
- Traceability: component → evidence → grade → limitation → verification method.

## Stage 5 — Validation and handoff

1. Run the automated validators.
2. Review diagrams for syntax and semantic consistency.
3. Check that every node has a type and grade.
4. Check edge endpoints, ownership, and producer-consumer continuity.
5. Search for unresolved `TODO`, `TBD`, `PLACEHOLDER`, and unsupported absolute language.
6. Confirm all requested files exist and contain real output.
7. State evidence gaps and the next smallest test that could close each important gap.
8. For `full`, verify the final directory contains exactly three standalone HTML files: journey, architecture, and exactly one Agent branch.
9. Keep Markdown, JSON, screenshots, evidence logs, and QA notes in the internal working directory only.
10. Open all three HTML files in a real browser at desktop and narrow widths and complete the visual QA gate in `final-html-ui.md`.
