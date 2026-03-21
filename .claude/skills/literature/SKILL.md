---
name: literature
description: 文献内容库管理技能。当用户说"literature"或"加入literature"或"存入literature"时立即触发。将学术文献的核心学术内容（研究问题、数据、计量方法、因果识别策略、主要结论）整理成标准化 JSON 格式，追加保存到 literature.md 文件中。注意：此 skill 只记录文献的学术内容，不记录引用信息；引用信息由独立的 reference skill 处理。
---

# Literature Skill

## 触发条件

用户消息中出现以下任意词语时立即触发：
- "literature"
- "加入 literature"
- "存入 literature"
- "literature 更新"

## 核心功能

将当前对话中讨论的文献**学术内容**，按照固定 JSON schema 整理，追加写入 `literature.md`。

**此 skill 只记录学术内容，不记录引用格式信息。**

---

## ID 规则（与 reference.md 强制一致）

**`id` 是两个数据库之间唯一的关联键，必须严格统一。**

生成规则：`第一作者英文姓_发表年份`

- 示例：`Acemoglu_2001`、`Card_1994`、`DiNardo_1996`
- 多作者论文只取**第一作者姓**
- 年份取**正式发表年份**（非工作论文年份）
- 同一篇文献在 literature.md 和 reference.md 中的 `id` **必须完全相同**，字符大小写一致

**写入前必须向用户展示 ID**，例如：
> "本条记录 ID 为：`Acemoglu_2001`，reference 库请使用相同 ID。"

---

## JSON Schema（固定格式）

```json
{
  "id": "<作者姓_年份，如 Acemoglu_2001>",
  "research_question": "核心研究问题的简洁陈述（1-3句）",
  "data": {
    "sources": ["数据来源1", "数据来源2"],
    "description": "数据详细描述：样本、时间范围、观测单位等",
    "sample_size": "样本量（未知填 null）"
  },
  "methodology": {
    "econometric_methods": ["OLS", "IV", "DID", "RDD 等，列出所有使用的方法"],
    "causal_identification": {
      "strategy": "因果识别策略名称",
      "instrument_or_treatment": "工具变量或处理变量说明",
      "key_assumption": "关键识别假设"
    }
  },
  "main_findings": [
    "主要结论1",
    "主要结论2",
    "主要结论3（如有）"
  ],
  "keywords": ["关键词1", "关键词2", "关键词3"],
  "notes": "补充备注（无则填 null）",
  "date_added": "YYYY-MM-DD"
}
```

---

## 操作流程

### 第一步：确定并展示 ID

按 ID 规则生成本条记录的 `id`，**立即向用户展示**，确保与 reference.md 保持一致。

### 第二步：提取学术内容

从对话中提取：研究问题、数据、计量方法、因果识别策略、主要结论、关键词。
未提及的字段填 `null` 或 `[]`，**不编造内容**。

### 第三步：写入 literature.md

文件路径：`/mnt/user-data/outputs/literature.md`

**写入规则：**
- 文件不存在 → 创建文件，写入文件头 + 第一条记录
- 文件已存在 → 在末尾**追加**新记录，不覆盖已有内容

**文件格式：**

```markdown
# 📖 Literature Database

> 最后更新：YYYY-MM-DD

---

## [Acemoglu_2001]

```json
{ ...完整 JSON 记录... }
```

---
```

### 第四步：确认写入

告知用户：
1. **已写入 ID**（加粗，便于核对）
2. 当前 literature.md 总条数
3. 提醒：**请用相同 ID 触发 reference skill，确保两库一对一对应**

---

## 注意事项

- `id` 是两库关联的唯一键，**大小写、下划线格式必须与 reference.md 完全一致**
- 只记录学术内容，不记录 authors、journal、doi 等引用字段
- 每次只追加，不覆盖
- 信息不足时询问用户，不编造
