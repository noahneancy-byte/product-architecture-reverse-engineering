# Evidence and Safety Protocol

## 1. Evidence hierarchy

Use the strongest available source and record its limitation.

| Source kind | Typical strength | What it can establish | What it cannot establish alone |
| --- | --- | --- | --- |
| Direct current observation | High | Visible UI, content, state, transition, error | Hidden implementation, ownership, model, database |
| Before/after operation record | High | Trigger-response relationship and visible state change | Exact backend component or causal implementation |
| Prior operation residue | Medium | A state or output existed in an earlier run | Exact current behavior or the action that produced it |
| Official in-product explanation | Medium | The product publicly describes a capability | That the capability ran in this test or how it is implemented |
| Official public documentation | Medium | Documented behavior, limits, public integrations | Undocumented runtime behavior |
| User-provided fact | Contextual | User intent, prior actions, business constraints | Product-internal facts unless independently verified |
| Cross-observation inference | Variable | Most economical explanation of several facts | Confirmed internal architecture |
| Common industry pattern | None as product evidence | Candidate questions or To-Be options | Any As-Is claim |

Do not use third-party reviews, forum guesses, or common architecture patterns as current-product facts. Use them only when the user explicitly asks for market comparison, and label them as external context.

## 2. Evidence grades

- `【已确认】`: A current page, official source, user-authorized operation, or reproducible artifact directly supports the claim.
- `【页面事实】`: Early-stage alias for a directly visible UI fact. Normalize to `【已确认】` in the architecture report.
- `【合理推断】`: Multiple observations support the claim, but the implementation is not directly visible.
- `【建议设计】`: A proposed component, rule, control, or architecture improvement.
- `【未知】`: Evidence is absent, contradictory, stale, or too weak to decide.

Never strengthen a grade merely because a conclusion seems technically likely.

## 3. Evidence ledger

Create one row per reusable fact:

| Evidence ID | Source kind | Run/time | Page or artifact | Visible fact | Supported conclusion | Grade | Limitation |
| --- | --- | --- | --- | --- | --- | --- | --- |

Use stable IDs such as `E-001`. Cite IDs in journey rows, component contracts, prompt rules, architecture nodes, risks, and tests.

For screenshots, record:

- Absolute or deliverable-relative file path.
- Page, state, and test case.
- What is legible and relevant.
- Whether it is current, historical, or a before/after pair.

Do not cite a screenshot that has not been visually inspected at readable detail.

## 4. Browser operating protocol

### Default boundary

Treat browser work as read-only unless the user explicitly authorizes state changes. Navigation, expanding read-only details, switching pages, and refreshing are normally safe. Buttons that create, update, complete, delete, send, sync, purchase, subscribe, export, authenticate, or trigger AI generation are mutations.

### Before any authorized mutation

1. Identify the exact test space and confirm it does not contain unrelated user data.
2. Record the starting state.
3. Use a dedicated test case or isolated list when possible.
4. Change one variable at a time.
5. Record the visible result and recovery option.
6. Clean up only test data created in this run, and only when cleanup itself is authorized.

### Sensitive-data prohibition

Do not inspect, copy, expose, or use:

- Passwords, one-time codes, tokens, cookies, or authentication headers.
- Browser storage, private request payloads, or hidden account identifiers.
- Unrelated email, comments, documents, tasks, team content, or personal records.
- Payment, donation, subscription, or external-account connection flows.

If login, verification, payment, or user takeover is required, pause and hand control to the user.

## 5. Fair comparison protocol

When comparing variants, models, controls, or products:

- Keep the main input, prior state, language, and environment stable.
- Change one variable at a time.
- Record run IDs and control values.
- Judge quality, not just counts.
- Include order, action specificity, object, completion standard, dependencies, duplication, abstraction, and error behavior.
- Distinguish output variance from a stable product rule; repeat only when necessary and authorized.

For action decomposition, evaluate whether the first step:

- Can begin without another planning session.
- Contains a concrete verb and object.
- Fits the intended time or effort granularity.
- Reflects the user's current progress.
- Has a visible completion criterion.

## 6. Contradictions and stale evidence

When evidence conflicts:

1. Preserve both records.
2. Check run, page, input, control value, and state differences.
3. Prefer a current reproducible observation over an older residue.
4. Downgrade the conclusion to `【未知】` if the conflict remains.
5. Convert the conflict into a focused follow-up test; do not silently choose the more convenient result.

## 7. Claims that require explicit restraint

Unless directly documented or observed, keep these `【未知】`:

- Whether the product uses one model or several.
- Whether an intelligent capability is an autonomous Agent.
- Exact prompts, tool schemas, routing logic, or model provider.
- Frontend/backend language, framework, API shape, queue, database, storage, or cloud.
- Whether two pages share one service or duplicate logic.
- Whether a loading label corresponds to a standalone backend component.

Phrase a safe inference as: “The observed behavior is consistent with X, but Y remains unconfirmed.”
