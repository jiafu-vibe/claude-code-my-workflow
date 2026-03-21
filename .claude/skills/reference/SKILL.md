---
name: reference
description: 文献引用库管理技能。当用户说"reference"或"加入reference"或"存入reference"时立即触发。将学术文献的完整引用信息（作者、年份、标题、期刊、卷期、页码、DOI等）整理成标准化 JSON 格式，追加保存到 reference.md 文件中。注意：此 skill 只记录引用格式信息，不记录研究方法和结论；学术内容由独立的 literature skill 处理。
---

# Reference Skill

## 触发条件

用户消息中出现以下任意词语时立即触发：
- "reference"
- "加入 reference"
- "存入 reference"
- "reference 更新"

## 核心功能

将当前对话中讨论的文献**引用信息**，按照固定 JSON schema 整理，追加写入 `reference.md`。

**此 skill 只记录引用格式信息，不记录研究方法和结论。**

---

## ID 规则（与 literature.md 强制一致）

**`id` 是两个数据库之间唯一的关联键，必须严格统一。**

生成规则：`第一作者英文姓_发表年份`

- 示例：`Acemoglu_2001`、`Card_1994`、`DiNardo_1996`
- 多作者论文只取**第一作者姓**
- 年份取**正式发表年份**（非工作论文年份）
- 同一篇文献在 reference.md 和 literature.md 中的 `id` **必须完全相同**，字符大小写一致

**写入前必须向用户展示 ID**，例如：
> "本条记录 ID 为：`Acemoglu_2001`，literature 库请使用相同 ID。"

---

## JSON Schema（固定格式）

```json
{
  "id": "<作者姓_年份，如 Acemoglu_2001>",
  "citation": {
    "authors": ["作者1全名", "作者2全名"],
    "year": 2001,
    "title": "论文完整标题（必须完全准确）",
    "journal": "期刊或出版物名称",
    "volume": "卷号（无则 null）",
    "issue": "期号（无则 null）",
    "pages": "页码范围，如 1369-1401（无则 null）",
    "doi": "DOI 完整字符串（无则 null）",
    "url": "论文链接（无则 null）"
  },
  "apa": "APA 格式完整引用字符串",
  "date_added": "YYYY-MM-DD"
}
```

### APA 格式规范

```
作者姓, 名首字母., & 作者2姓, 名首字母. (年份). 标题. 期刊名, 卷号(期号), 页码. https://doi.org/...
```

示例：
```
Acemoglu, D., Johnson, S., & Robinson, J. A. (2001). The Colonial Origins of Comparative Development: An Empirical Investigation. American Economic Review, 91(5), 1369–1401. https://doi.org/10.1257/aer.91.5.1369
```

---

## 操作流程

### 第一步：确定并展示 ID

按 ID 规则生成本条记录的 `id`，**立即向用户展示**，确保与 literature.md 保持一致。

### 第二步：提取引用信息

从对话中提取：
- **authors**：所有作者全名列表
- **year**：发表年份
- **title**：论文完整标题（**必须完全准确，不得截断或改写**）
- **journal**：期刊名称
- **volume / issue / pages**：卷、期、页码
- **doi / url**：如有

未知字段填 `null`，**绝对不编造引用信息**。标题或作者不确定时，明确告知用户并要求确认。

### 第三步：生成 APA 引用字符串

根据提取到的信息生成 `apa` 字段，格式严格遵循 APA 7th edition。

### 第四步：写入 reference.md

文件路径：`/mnt/user-data/outputs/reference.md`

**写入规则：**
- 文件不存在 → 创建文件，写入文件头 + 第一条记录
- 文件已存在 → 在末尾**追加**新记录，不覆盖已有内容

**文件格式：**

```markdown
# 📑 Reference Database

> 最后更新：YYYY-MM-DD

---

## [Acemoglu_2001]

**APA**：Acemoglu, D., Johnson, S., & Robinson, J. A. (2001). The Colonial Origins...

```json
{
  "id": "Acemoglu_2001",
  "citation": { ... },
  "apa": "...",
  "date_added": "2026-03-20"
}
```

---
```

### 第五步：确认写入

告知用户：
1. **已写入 ID**（加粗，便于核对）及 APA 引用字符串
2. 当前 reference.md 总条数
3. 提醒：**请用相同 ID 触发 literature skill，确保两库一对一对应**

---

## 注意事项

- `id` 是两库关联的唯一键，**大小写、下划线格式必须与 literature.md 完全一致**
- **引用信息必须完全准确**：标题、作者拼写、年份不得有误
- 信息不完整时，用 `null` 标注并提醒用户补充，**绝不编造**
- 每次只追加，不覆盖已有记录
