# 專案 skill

這個專案專屬的工作流程。每個 skill 一個資料夾：`<名稱>/SKILL.md`，必要時再放 `scripts/`、`references/`。
格式依照開放標準 Agent Skills（https://agentskills.io）。Codex、Antigravity、Gemini CLI、Cursor 直接讀這裡；
Claude Code 經由 `.claude/skills` 連結讀取（`python tools/link_skills.py` 會建立）。

## 什麼時候該寫成 skill

- 同一套多步驟流程做過兩次以上，而且每次都要重新跟 agent 解釋。
- 只有一兩條規則的話，寫在 AGENTS.md 就夠了，不需要做成 skill。

## 路由表

| 需求 | skill |
|---|---|
| （尚無） | |

## SKILL.md 最小範本

```markdown
---
name: <名稱，與資料夾同名，小寫加連字號>
description: <做什麼＋什麼時候用。agent 靠這一行判斷要不要載入，寫具體>
---
# <標題>
1. 步驟…
完成條件：…
```
