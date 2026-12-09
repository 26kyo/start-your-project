<p align="center">
  <strong>简体中文</strong> | <a href="README.en.md">English</a>
</p>

# start-your-project (`ssot-project`)

**面向 AI 编程 Agent 的单真源（SSOT）项目脚手架与零依赖文档审计门禁 Skill。**

跨平台支持 **Linux / WSL / macOS / Windows**，仅依赖 **Python 3.9+ 标准库**。一条命令为新科研课题或工程项目生成职责单一的 SSOT 文档骨架、机器可读 `ledgers/*.tsv` 账本与自动化审计脚本 `scripts/doc_audit.py`，从立项第一天杜绝文档膨胀、数字漂移与多对话并发撞车。

---

## 一句话安装（直接让你的 Agent 装）

把下面这句话复制发给你的 AI Agent（Antigravity、Claude Code、Codex、Cursor 等）：

> 请读取 https://raw.githubusercontent.com/26kyo/start-your-project/main/AGENT_INSTALL.md ，帮我安装 `ssot-project` skill，装完运行自检并汇报结果。

---

## 为什么需要这个 Skill

多轮对话或多线程让 Agent 推进长期项目时，最常见的四个翻车点：
1. **文档无限膨胀** — `PROGRESS.md` / `RESULTS.md` 越堆越长，很快变成几百行流水账，浪费上下文窗口。
2. **数字互相打架** — 文献样本量、基准耗时散落在不同 Markdown 里，越改越不一致甚至出现幻觉数字。
3. **多对话互相覆写** — 并发开的多个 Agent 窗口不知道彼此在改哪个模块，完工锁行长期滞留。
4. **隐私意外入库** — 内网 IP、本机绝对路径、集群目录或密钥不小心写进文档并推到公开仓库。

---

## 双模式脚手架一览

| 模式 | 适用场景 | 核心数据文档 | 机器真源账本（`ledgers/*.tsv`） |
| :--- | :--- | :--- | :--- |
| `research`（默认） | 课题调研、可行性立项、AI4S / 方法学探索 | `DATASETS.md` | `literature_ledger.tsv`、`dataset_ledger.tsv`、`feasibility_ledger.tsv` |
| `engineering` | 工具套件、科研/系统开发、多模块并行迭代 | `TestDataset.md` | `benchmark_ledger.tsv` |

### 生成的 7 份单一职责文档 + 5 项自动审计门禁

- **文档体系**：`AGENTS.md`（协作铁律）、`BULLETIN.md`（`<= 50` 行，活跃锁 + 近 3 条交接）、`PROGRESS.md`（`<= 110` 行，架构拓扑 + 模块索引 + 路线图）、`RESULTS.md`（`<= 150` 行，仅留最新旗舰总表）、`PROBLEMS.md`（硬瓶颈/缺陷档案）、`INNOVATIONS.md`（`A*`/`E*`/`S*` 创新档案）、`DATASETS.md` 或 `TestDataset.md`。
- **内置门禁（`scripts/doc_audit.py`）**：
  1. `line_budgets`：强校验 7 份必需文档齐全与行预算红线。
  2. `tsv_ledgers`：校验每个 TSV 账本列数严格对齐且无空单元格。
  3. `bulletin_locks`：拦截 `BULLETIN.md` 活跃认领表中未移出的僵尸已完成行。
  4. `markdown_links`：校验文档内相对路径链接无死链。
  5. `privacy_guard`：拦截 RFC 1918 内网 IP、个人主目录绝对路径、常见 Token/私钥泄露（可按项目需要追加机构网段或集群路径正则）。

---

## 手动安装与使用

1. 将 `ssot-project/` 目录复制到所用 Agent 的 skills 目录（如 `~/.gemini/config/skills/ssot-project`、`~/.claude/skills/ssot-project`、`~/.codex/skills/ssot-project` 或 `~/.cursor/skills/ssot-project`）。
2. 初始化一个新项目（零第三方依赖，执行完会自动跑一次 `doc_audit.py`）：

```bash
python3 ssot-project/scripts/init_ssot_project.py \
  --dir /path/to/new-project \
  --name "MyProject" \
  --mode research \
  --goal "一句话描述项目核心目标"
```

- 已有文件默认跳过保护，不覆盖既有内容；仅在显式传入 `--force` 时覆写。
- 后续每次修改文档或账本后运行：

```bash
python3 /path/to/new-project/scripts/doc_audit.py
```

---

## 运行测试

```bash
python3 -m unittest discover -s tests -v
```

---

## 许可协议

采用 [MIT License](LICENSE) 开源。
