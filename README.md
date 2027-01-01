# creative-agent-skills

简体中文 | [English](./README_EN.md)

**专治 AI Agent 写出狗屁不通的“AI 腔”、心理咨询师腔、情绪报幕和换词空转的废话文学。**

这是一套面向**小说创作、剧本/配音台本打磨、自然多轮互动与文风稳定复现**的开源 Agent Skills（标准 `SKILL.md` 格式），附带一个**零第三方依赖的 Skill 静态体检脚本**与**盲测消融指南**。

支持 **Antigravity、Claude Code、Cursor、Codex** 等所有兼容 `SKILL.md` 规范的 AI Agent——**不需要装任何依赖，把文件夹复制进去就能用。**

---

## 为什么做它（专治哪四种 AI 写字通病）

用大模型写故事或深聊过的人，多半都被这些毛病恶心过：

1. **情绪全靠嘴报幕 + 心理咨询师附体**  
   动不动就是“我感到一阵深深的无力”“听起来你今天真的很累，没关系我们可以慢慢聊”，三句话必强行升华、一键和解。  
   → 交给 **`dialogue-craft`**。
2. **聊着聊着开始“换词打转”，假装听懂实则废话**  
   把你说过的话换一套更花哨的词复述一遍，说完不想聊某个话题还要“不过要不要先说说最卡哪块”，或者每句话结尾必附一个“你选 A 还是 B”的客服菜单。  
   → 交给 **`dialogue-interaction`**（附 *Nature Machine Intelligence* 语义坍缩论文负向基线核验）。
3. **好不容易调出一篇好味道，换一章立刻打回原形**  
   一直在对话框里手改单篇成稿，下一轮照样翻车；或者不断往提示词里打补丁，越叠越厚直到模型看花眼。  
   → 交给 **`prompt-style-compiler`**（用软件工程的「控制变量 + 无历史隔离回归 + 留出集验收」来打磨可复用的文风工具）。
4. **Skill 越写越胖，常驻上下文越来越重，却不知道删哪句会伤手感**  
   → 交给 **`scripts/skill_lint.py`**（1 秒体检体积、负触发边界、孤儿文件、计数漂移与隐私路径）+ **[盲测消融指南](./docs/blind_ablation_guide.md)**。

---

## 仓库里有什么

```text
creative-agent-skills/
├── skills/
│   ├── dialogue-craft/                 # 1. 小说 / 剧本 / 第一人称音声对白打磨
│   │   ├── SKILL.md                    #    六步体检 + 七招高阶实战结构（防情绪报幕/防信息越界）
│   │   └── references/
│   │       └── audio_drama_rules.md    #    按需加载：第一人称音声/配音物理与气口红线
│   ├── dialogue-interaction/           # 2. 自然多轮对话与高语境互动分寸
│   │   ├── SKILL.md                    #    四态判断（推进/倾听/留白/适时结束）+ 六条手艺 + 反例表
│   │   └── references/
│   │       └── negative_baseline_semantic_collapse.md  # 论文核验：为何厚人设/发散律令会反效果
│   └── prompt-style-compiler/          # 3. 基于标杆范文的文风递归编译工坊
│       ├── SKILL.md                    #    拆解层与形式层分离 + 无历史隔离重跑 + 留出集验收
│       └── references/
│           └── iteration_templates.md  #    按需加载：拍子参数表与单变量回归日志模板
├── scripts/
│   └── skill_lint.py                   # 零依赖静态体检脚本（Python 3.9+ 标准库）
└── docs/
    └── blind_ablation_guide.md         # 防 Skill 变胖的隔离盲测消融实操指南
```

---

## 三套 Skill 的分工与边界（不会互相打架）

| 技能名 | 什么时候用 | 什么时候**不要**用 |
| :--- | :--- | :--- |
| **`dialogue-craft`** | 写小说对白、改僵硬台词、打磨剧本节奏与潜台词、写第一人称音声/配音台本 | 写代码、查资料、日常闲聊 |
| **`dialogue-interaction`** | 带潜台词、复杂情绪、拒绝边界的多轮深聊、开放式想法探讨、防换词空转 | 写代码、跑脚本、工程评审、专项写小说/配音剧本 |
| **`prompt-style-compiler`** | 手里已有 2–3 篇满意的**标杆范文**，想把这套文风编译成能稳定复现的提示词/Skill | 临时随手润色一篇稿子（用 `dialogue-craft` 就够了） |

> 所有 Skill 都把长参考材料、实操模板和配音专项红线下沉到了 `references/` 目录，**只在真需要时按需读取**，平时不白白吃你的上下文 Token。

---

## 怎么安装（两步即用，无需 pip / npm）

把 `skills/` 里的全部（或你想要的）文件夹复制到你的 Agent 技能目录即可：

- **Antigravity**：复制到 `~/.gemini/config/skills/`
- **Claude Code**：复制到 `~/.claude/skills/`（全局）或项目内 `.claude/skills/`
- **Cursor / Codex / 其他兼容 `SKILL.md` 的 Agent**：复制到对应的 `skills/` 发现目录

### Windows (PowerShell) 一键复制示例（以 Antigravity 为例）
```powershell
git clone https://github.com/QiuLeing/creative-agent-skills.git
Copy-Item -Recurse -Force ".\creative-agent-skills\skills\*" "$HOME\.gemini\config\skills\"
```

### macOS / Linux 一键复制示例（以 Claude Code 为例）
```bash
git clone https://github.com/QiuLeing/creative-agent-skills.git
mkdir -p ~/.claude/skills
cp -r creative-agent-skills/skills/* ~/.claude/skills/
```

---

## 附赠工具：防 Skill 变胖的「小剪刀」

维护自己的 Skill 久了，最容易越补越厚、忘改计数、甚至把本机绝对路径或隐私词带进公开仓库。

### 1. 1 秒零依赖静态体检（`scripts/skill_lint.py`）

```bash
# 体检本仓库或你自己的 skills 目录
python scripts/skill_lint.py skills

# 发开源前严格模式（只要扫出本机盘符/用户目录或指定私域词就直接报错退出）
python scripts/skill_lint.py skills --public-check --private-words "内部代号1,私域词2"
```

体检项包括：
- YAML frontmatter 完整性、`description` 常驻字符预算（每轮对话都会加载，必须精悍）与「何时不触发」边界；
- 主 `SKILL.md` 字节/行数警戒线；
- `references/` 孤儿文件（没人引用）与断链检查；
- 标题计数漂移检查（例如标题写着“五步体检”，底下却不知不觉加成了 6 条）；
- 本机绝对路径（`C:\...`、`D:\...`、`/Users/...`、`/home/...`）与自定义私域词脱敏门禁。

### 2. 三组无历史隔离盲测（为什么要做盲测，不能瞎压字）

我们在实际给 `dialogue-craft` 做瘦身实验时踩过一个很有价值的坑：
- **A 组（原版，带具体生活体感示例）** vs **B 组（把示例全砍成干巴巴口号，瘦身 64.7%）** vs **C 组（零 Skill 裸跑）**
- 同一模型、零历史上下文、打乱编号由人工盲评，结果：**A（原版）最好 > C（裸跑）> B（粗暴砍半版）最烂**。

原因很简单：创作类 Skill 里的具体锚点（如“气没消，递围巾的手已经伸出去了”）不是废话，而是给模型校准语感的标尺；硬压成抽象口号，模型反而会照着清单机械打卡。**正确的瘦身方式是「物理分拆按需参考 + 压紧常驻 description + 修逻辑硬伤」，而不是闭眼压缩正文。**

完整盲测流程见：[docs/blind_ablation_guide.md](./docs/blind_ablation_guide.md)。

---

## 配套推荐

如果你在用 Antigravity 时还遇到**长会话吃爆上下文卡死、开新会话就彻底失忆**的问题，可以搭配我开源的零依赖轻量分层记忆插件一起用：
- [`QiuLeing/antigravity-lite-memory`](https://github.com/QiuLeing/antigravity-lite-memory)（纯 Python 标准库 + SQLite FTS5 中文 Bigram 检索，闲聊零注入）

---

## 开源协议

[MIT License](./LICENSE) © 2027 QiuLeing
