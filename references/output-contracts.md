# Output Contracts

Use these structures as contracts, not as reasons to create empty sections. Omit a deliverable when its mode was not requested.

## Full-mode final delivery contract

When mode is `full`, the final delivery consists of exactly three standalone HTML files. Supporting Markdown, JSON, screenshots, evidence logs, and QA notes may be retained in an internal working directory, but must not appear in the final directory.

| Final file | Required content |
| --- | --- |
| `<product>-user-journey.html` | Positioning and scope; evidence overview; end-to-end journey stages; user actions, touchpoints, visible responses, state changes, executor types, emotions/friction; recovery paths; prioritized problems; opportunities; evidence gaps |
| `<product>-product-architecture.html` | Evidence overview; functional domains; end-to-end flows; layered panorama; component typing; global context; rules/knowledge; model-access boundary; entities/data flow; success and failure sequences; As-Is; To-Be; risks; traceability; unknowns |
| `<product>-agent-collaboration.html` | Use only with clear multi-Agent evidence. Agent roster; responsibilities and boundaries; typed inputs/outputs; tools; context reads/writes; handoffs; orchestration; success/failure/retry/cancel flows; contracts; evidence and unknowns |
| `<product>-agent-system-prompt.html` | Use when clear multi-Agent evidence is absent. Evidence boundary; one functional-equivalent System Prompt; inputs; context protocol; workflow; tool rules; state machine; validation; fallback; handoff; output schema; rule-evidence matrix; minimum tests; explicit not-original disclaimer |

The final directory must contain the first two files and exactly one of the two Agent files. If the evidence for single-Agent versus multi-Agent is contradictory, stop and ask the user before generating the third final file.

Read [final-html-ui.md](final-html-ui.md) for the shared visual and interaction contract.

## A. Experience report

Recommended order:

1. Executive summary and one-sentence positioning.
2. Scope, test cases, permissions, and evidence limits.
3. Evidence source table.
4. Product structure and main pages/modes.
5. Core user journey.
6. Key operation records.
7. Controlled comparison results.
8. Output or action quality assessment.
9. Cross-tool collaboration and state consistency.
10. Interface, interaction, and discoverability.
11. User correction, undo, recovery, and interruption.
12. Problem list with severity and evidence.
13. Transferable lessons and non-transferable patterns.
14. Final conclusion, unknowns, and next tests.

### Problem table

| ID | Problem | User impact | Severity | Trigger | Evidence | Root-cause hypothesis | Improvement | Verification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

## B. Component-contract report

Recommended order:

1. Scope and judgment boundary.
2. Evidence ledger.
3. Actual-operation timeline.
4. Typed component inventory.
5. Detailed component cards.
6. Tool/system capability contracts.
7. Global-context fields.
8. Producer-consumer map.
9. Main and failure flow diagrams.
10. Unknowns, conflicts, and follow-up tests.

### Component card template

```markdown
### Component: <functional or official name>

> Naming note: <official name / functional name, not an official component name>

- Type: <明确Agent / 智能能力模块 / 确定性系统组件 / 页面交互组件 / 外部服务 / 未知>
- Evidence grade: <grade and evidence IDs>
- Core goal: <one outcome>
- Trigger: <event and preconditions>

#### Inputs

| Class | Field | Required? | Source | Evidence | Notes |
| --- | --- | --- | --- | --- | --- |

#### Observable decisions

| Decision | Observable basis | Branch/output | Evidence | Unknown |
| --- | --- | --- | --- | --- |

#### Tools and system capabilities

| Capability | Inputs | Success output | Failure output | Mutation | Retry/undo | Evidence |
| --- | --- | --- | --- | --- | --- | --- |

#### Outputs

| Output class | Field/artifact | Consumer | Validation | Evidence |
| --- | --- | --- | --- | --- |

#### Context, handoff, and lifecycle

- Reads: ...
- Writes: ...
- Upstream: ...
- Downstream: ...
- Completion: ...
- Failure/retry/cancel: ...
- Boundary: ...
- Unknowns and verification: ...
```

## C. Agent deliverable

### C1. Multi-Agent collaboration workflow

Use only when evidence supports multiple Agents with distinguishable goals, ownership, and handoffs. Include:

1. Evidence boundary and naming status.
2. Agent roster and division of responsibility.
3. Orchestrator or routing logic, if evidenced; otherwise mark unknown.
4. Per-Agent input, output, tool, context, completion, and failure contracts.
5. Producer-consumer and handoff matrix.
6. Main collaboration sequence plus timeout, retry, cancellation, correction, and partial-failure paths.
7. Shared-state ownership and conflict rules.
8. Observability, safety, and permission boundaries.
9. Evidence traceability, unknowns, and focused verification tests.

Do not infer separate Agents merely from separate screens, features, prompts, loading labels, or model calls.

### C2. Functional-equivalent prompt package

Deliver three parts:

1. Boundary and evidence analysis.
2. The functional-equivalent System Prompt.
3. Rule-evidence matrix and minimum test set.

Do not mix analyst notes into the executable prompt. Keep evidence annotations outside the prompt unless the prompt itself needs an evidence protocol.

### Test table

| Test ID | Scenario | Inputs/context | Expected behavior | Forbidden behavior | Evidence/rule | Pass criteria |
| --- | --- | --- | --- | --- | --- | --- |

## D. Architecture report

Recommended order:

1. Executive summary.
2. Scope, evidence, safety, and uncertainty.
3. Evidence source table.
4. Core functional domains.
5. End-to-end functional flow.
6. Product layered architecture.
7. Agent/intelligent/deterministic/page/external distinction.
8. Global-context architecture.
9. Knowledge and platform rules.
10. Model-access contract and unknowns.
11. Bottom-layer architecture options with grades.
12. Data entities and Mermaid ER diagram.
13. End-to-end Mermaid sequence diagrams.
14. Product panorama diagram.
15. Current architecture `As-Is`.
16. Recommended architecture `To-Be`.
17. Architecture risks.
18. Component-evidence traceability.
19. Key architecture questions and evidence-bounded answers.
20. Unknowns and minimum follow-up tests.

### Layer node table

| Node ID | Layer | Name | Type | Responsibility | Inputs | Outputs | Context | Grade | Evidence | Open question |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

### Architecture risk table

| Risk ID | Severity | Observed trigger | Consequence | Affected nodes/data | Detection | Mitigation | Grade | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

### Traceability table

| Component or relation | Architecture claim | Evidence IDs | Grade | Limitation | Verification method |
| --- | --- | --- | --- | --- | --- |

## E. Mermaid conventions

- Quote labels containing punctuation or parentheses.
- Use stable short IDs rather than Chinese labels as node IDs.
- Apply evidence grades in adjacent text or node labels; do not rely only on color.
- Keep `As-Is` and `To-Be` in separate diagrams or clearly separated subgraphs.
- Include failure and recovery in sequence diagrams.
- Render or parse-check Mermaid before delivery when a renderer is available.

### Generic sequence skeleton

```mermaid
sequenceDiagram
    participant U as User
    participant UI as Interface
    participant APP as Application
    participant INT as Intelligence/Rules
    participant DATA as Context/Data
    U->>UI: Trigger action
    UI->>APP: Validated input
    APP->>INT: Request with context
    alt Success
        INT-->>APP: Structured result
        APP->>DATA: Validate and write
        DATA-->>UI: Consistent state
    else Failure
        INT-->>APP: Error/timeout
        APP-->>UI: Recoverable feedback
        UI-->>U: Retry, edit, or cancel
    end
```

## F. Writing and certainty checks

- Put the outcome before the process in each section.
- Use functional names consistently.
- Attach an evidence grade to every central architectural claim, not only to the evidence table.
- Replace “系统一定使用” with “观察结果与…一致” when implementation is inferred.
- Say “未观察到” instead of “不存在” when the test scope cannot prove absence.
- Separate product facts, analysis, and recommendations visually and linguistically.
- Do not present generated counts, scores, or quality claims without the corresponding case and run.
- Do not call a prompt “recovered,” “official,” or “original” unless the user supplied the actual source.

## G. Final quality gate

Reject delivery if any applicable condition fails:

- The main finding lacks an evidence ID.
- A page, button, or feature has been labeled Agent without evidence.
- Current and recommended architectures are mixed.
- A model, database, framework, or storage technology is asserted from behavior alone.
- Component inputs or outputs have no source/consumer.
- State-changing operations exceeded permission.
- Screenshots are cited but were not inspected.
- Diagrams contain broken IDs or undefined edges.
- Placeholder text remains.
- The output omits material unknowns or failure paths.
