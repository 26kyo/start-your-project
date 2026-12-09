---
name: ssot-project
description: >-
  Scaffold and audit an SSOT project architecture (AGENTS.md,
  BULLETIN/PROGRESS/RESULTS/PROBLEMS/INNOVATIONS/DATASETS, machine-readable TSV
  ledgers, and doc_audit.py). Use when creating a new research or engineering
  project, setting up project tracking tables/docs, or auditing SSOT document
  bloat and ledger integrity.
---

# SSOT Project Scaffold & Governance

用一套轻量单真源（SSOT）文档 + 机器可读 TSV 账本 + 零依赖审计门禁启动新项目，杜绝文档膨胀、数字漂移与多对话覆写。

## 1. 模式判别

| 模式 | 适用场景 | 生成账本（`ledgers/*.tsv`） | 核心数据文档 |
| :--- | :--- | :--- | :--- |
| `research`（默认） | 课题调研、可行性立项、AI4S / 方法学探索 | `literature_ledger.tsv`、`dataset_ledger.tsv`、`feasibility_ledger.tsv` | `DATASETS.md` |
| `engineering` | 工具套件、科研/系统开发、多模块并行迭代 | `benchmark_ledger.tsv` | `TestDataset.md` |

## 2. 初始化新项目（一条命令脚手架）

将 `$SKILL_DIR` 解析为本 Skill 安装目录后执行（仅依赖 Python 3.9+ 标准库）：

```bash
python3 "$SKILL_DIR/scripts/init_ssot_project.py" \
  --dir "<目标项目路径>" \
  --name "<项目名>" \
  --mode research \
  --goal "<一句话项目目标>"
```

- 默认保护已有文件不覆盖；需强制重建才加 `--force`。
- 脚本自动生成 7 份职责单一的 `.md`、对应 `ledgers/*.tsv` 与 `scripts/doc_audit.py`，并立即自检 `doc_audit.py`。
- **完成判据**：目标目录存在全部必需 `.md` / `.tsv` / `scripts/doc_audit.py`，且 `python3 <dir>/scripts/doc_audit.py` 输出全部 `PASS`（`exit 0`）。

## 3. 填充与长期维护铁律

1. **行预算红线**：`BULLETIN.md <= 50` 行（只留活跃认领 + 近 3 条交接，完工行即移出）、`PROGRESS.md <= 110` 行（架构拓扑 + 一行索引 + 门禁 + 路线图）、`RESULTS.md <= 150` 行（只留最新旗舰总表，历史明细一律沉入 `ledgers/*.tsv`）。
2. **机器真源优先（TSV SSOT）**：文献、数据集、路线评分或实测基准的完整数字写入 `ledgers/*.tsv`；Markdown 表格只做高密度摘要并与账本口径一致；无法核实的数字显式标 `EST` 或 `NA`，绝不编造。
3. **多对话防撞（Last-Lock-Out）**：新对话先读 `BULLETIN.md` 与 `PROGRESS.md` 并登记独占文件范围；多对话并发时最后清零活跃锁者负责全局归并。
4. **隐私与提交护栏**：含内网 IP、本机绝对路径或个人集群原始路径的本地实测文档一律写入 `.git/info/exclude`（勿污染 `.gitignore`），公开仓库只留抽象统计；完工后必须跑 `python3 scripts/doc_audit.py` 确认全部 `PASS` 再汇报。
