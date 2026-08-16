# Product Architecture Reverse Engineering

一个面向 AI 与软件产品的证据驱动拆解 Skill。它从真实页面、登录态浏览器操作、截图、用户操作记录与官方材料出发，重建用户旅程、产品全景架构和 Agent 行为契约，同时明确区分已确认事实、合理推断、建议设计与未知项。

## 核心交付

在 `full` 模式下，最终交付严格限定为三个独立 HTML：

1. `<product>-user-journey.html`
2. `<product>-product-architecture.html`
3. 以下二选一：
   - `<product>-agent-collaboration.html`：存在明确多 Agent 证据时使用
   - `<product>-agent-system-prompt.html`：缺少明确多 Agent 证据时使用

Markdown、JSON、截图、证据日志与 QA 记录可以作为内部工作文件保留，但不进入最终交付目录。

## Agent 分支判断

- 明确或高度一致的证据支持多个 Agent、独立职责和交接关系：输出多 Agent 协作流程。
- 没有明确多 Agent 证据：输出单 Agent 功能等价 System Prompt。
- 产品表述与实际观察出现实质性矛盾：暂停并询问用户，不静默替用户做决定。

## 安装

将仓库克隆到 Codex skills 目录：

```bash
git clone https://github.com/noahneancy-byte/product-architecture-reverse-engineering.git \
  ~/.codex/skills/product-architecture-reverse-engineering
```

重新启动或刷新 Codex 后即可使用 `$product-architecture-reverse-engineering`。

## 使用示例

```text
使用 $product-architecture-reverse-engineering，基于我当前的登录状态真实体验并完整拆解这个产品：<URL>。
最终只交付用户旅程、产品全景架构，以及按证据选择的 Agent 协作流程或单 Agent 系统提示词。
```

## 设计原则

- 证据优先，不从按钮、页面或加载文案直接推断后台 Agent。
- `As-Is` 与 `To-Be` 分离。
- 不声称恢复了产品的内部原始提示词。
- 默认只读；任何外部状态修改都需要明确授权。
- 最终 HTML 独立、响应式、可离线阅读，并通过信息完整性与 UI 质量校验。

## 仓库结构

```text
.
├── SKILL.md
├── agents/openai.yaml
├── references/
│   ├── evidence-and-safety.md
│   ├── workflow.md
│   ├── output-contracts.md
│   ├── final-html-ui.md
│   └── architecture-html-spec.md
└── scripts/
    ├── render_architecture.py
    └── validate_deliverables.py
```

## 验证

```bash
python3 scripts/validate_deliverables.py --self-test
python3 scripts/render_architecture.py --self-test
```

