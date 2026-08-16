# Final HTML Information and UI Contract

Use this contract for the three `full`-mode deliverables. Reference interfaces may inform composition, density, hierarchy, and interaction quality. Do not copy branding, content, or a fixed palette. The goal is comparable design maturity, not visual imitation.

## Shared page frame

Each page must be a single portable HTML file with inline CSS and JavaScript and no remote scripts, fonts, stylesheets, images, trackers, or network requests.

Required frame:

1. A concise hero with product, report type, one-sentence conclusion, scope, date/run, and evidence legend.
2. A compact executive dashboard of meaningful counts or conclusions. Do not invent metrics.
3. A visible information hierarchy with section navigation for long pages.
4. Progressive disclosure: overview first, detailed evidence and contracts later.
5. Evidence chips that show text labels, not color alone: `已确认`, `合理推断`, `建议设计`, `未知`.
6. A closing section for limitations, unknowns, and the smallest next verification steps.

## Visual quality

- Establish a coherent visual system: spacing scale, type scale, surface hierarchy, color roles, borders, shadows, and diagram conventions.
- Use high information density without crowding. Prefer cards, lanes, matrices, timelines, and layered diagrams over unstructured prose.
- Maintain readable line length and table density. Give large structures a scroll or responsive transformation instead of shrinking text.
- Use restrained motion only when it communicates state. Respect `prefers-reduced-motion`.
- Provide clear hover, focus, selected, and expanded states for interactive elements.
- Keep branding neutral and specific to the analyzed product; do not reproduce a reference site's identity.

## Interaction and accessibility

- Include `<meta name="viewport">`, semantic headings, landmarks, keyboard-operable controls, visible focus states, and sufficient contrast.
- Internal navigation anchors must resolve to real element IDs.
- Filters, tabs, or expandable details must retain a readable no-JavaScript baseline where practical.
- Do not hide central conclusions behind interaction.
- Add print styles so the page can be exported without clipped content or unusable dark backgrounds.
- Test a desktop viewport and a narrow/mobile viewport in a real browser before delivery.

## User journey page

Use a journey-led composition rather than a generic report layout:

- Show the primary goal, entry condition, time-to-value path, and terminal outcome near the top.
- Render stages in a lane or timeline. Each stage should expose user action, touchpoint, visible system response, state/context change, executor type, evidence, friction/emotion, and recovery.
- Separate observed journey facts from analyst diagnosis and proposed opportunities.
- Connect prioritized problems to journey stages and evidence IDs.
- Include success, correction, interruption/resume, and safe-failure paths when observed or relevant.

## Product panorama architecture page

Use a panorama-led composition:

- Start with functional domains and the end-to-end flow, then reveal layered architecture.
- Distinguish Agent, intelligent module, deterministic component, page interaction, external service, data entity, infrastructure, and unknown.
- Show context ownership, producer-consumer relations, and data/entity structure.
- Keep As-Is and To-Be visually and semantically separate.
- Include successful and failed/recovery sequences, risks, traceability, and open questions.
- Filtering by evidence grade, component type, or As-Is/To-Be scope is encouraged when it materially improves comprehension.

## Multi-Agent collaboration page

Use only for the evidence-supported multi-Agent branch:

- Lead with the orchestration model and Agent roster.
- Show each Agent's responsibility, boundary, trigger, typed inputs/outputs, tools, context reads/writes, completion, and failure semantics.
- Visualize handoffs and shared-state ownership; expose missing producers, competing writers, loops, and dead ends.
- Include main, correction, timeout/retry, partial failure, cancellation, and human-confirmation flows as applicable.
- Mark functional Agent names as analyst-created when they are not official names.

## Single-Agent System Prompt page

Use for the default branch when clear multi-Agent evidence is absent:

- State prominently that the prompt is a functional equivalent derived from observable behavior, not a recovered, official, or original prompt.
- Separate analyst evidence/boundary notes from the executable prompt.
- Make the prompt easy to scan and copy while preserving section structure.
- Include role, goal, boundaries, inputs, context protocol, workflow, tool rules, confirmation, validation, state machine, fallback, handoff, completion, and output schema.
- Follow with rule-evidence traceability and a minimum test matrix covering normal, ambiguous, corrected, interrupted, duplicate, and failure cases.

## Visual QA gate

Before delivery:

1. Open all three files in a browser at desktop and narrow widths.
2. Verify there is no overlap, clipping, broken anchor, invisible text, unintended horizontal page scroll, or nonfunctional control.
3. Verify evidence labels, legends, tables, diagrams, and code/prompt blocks remain readable.
4. Verify the page works offline and no network request is required for rendering.
5. Capture screenshots internally when useful for review; do not place them in the final directory.
