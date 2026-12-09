#!/usr/bin/env python3
"""Zero-dependency SSOT project scaffold generator (research | engineering)."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

RESEARCH_TSV = {
    "ledgers/literature_ledger.tsv": (
        "id\tmodel_or_work\tauthors_or_org\tvenue\tyear\tdoi_or_ref\tcategory\tmodalities\tdata_scale\tarchitecture\tkey_breakthrough\ttransfer_note\n"
        "LIT-01\tTBD\tTBD\tTBD\tNA\tNA\tTBD\tTBD\tNA\tTBD\tTBD\tInitial placeholder row\n"
    ),
    "ledgers/dataset_ledger.tsv": (
        "id\tname\tdomain\tmodality\tsample_count\ttime_span\tpairing_status\taccess\tsource_or_url\trole_in_project\n"
        "DB-01\tTBD\tTBD\tTBD\tNA\tNA\tNA\tTBD\tNA\tInitial placeholder row\n"
    ),
    "ledgers/feasibility_ledger.tsv": (
        "route_id\troute_name\tbenchmark_precedent\tdata_readiness\tbottleneck\tcompute_budget\tmvp_months\tceiling\tfatal_risk\tverdict\n"
        "R1\tTBD\tNA\tTBD\tTBD\tTBD\tNA\tTBD\tTBD\tPENDING\n"
    ),
}

ENGINEERING_TSV = {
    "ledgers/benchmark_ledger.tsv": (
        "module\tver\tenv\trun_id\tdataset\tcase_mode\tthreads\twall_s\tcpu_s\trss_mib\toracle\toracle_wall_s\toracle_rss_mib\tspeedup\tram_ratio\tparity\n"
        "core\tv0.1\tlocal\tR0\tsmoke\tdefault\t1\tNA\tNA\tNA\tNA\tNA\tNA\tNA\tNA\tPENDING\n"
    ),
}


def build_doc_audit(mode: str) -> str:
    data_doc = "DATASETS.md" if mode == "research" else "TestDataset.md"
    tsv_map = (
        '    "ledgers/literature_ledger.tsv": 12,\n'
        '    "ledgers/dataset_ledger.tsv": 10,\n'
        '    "ledgers/feasibility_ledger.tsv": 10,\n'
        if mode == "research"
        else '    "ledgers/benchmark_ledger.tsv": 16,\n'
    )
    return f'''#!/usr/bin/env python3
"""Zero-dependency SSOT line-budget, TSV schema, lock, link, and privacy audit gate."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

LINE_BUDGETS = {{
    "BULLETIN.md": 50,
    "PROGRESS.md": 110,
    "RESULTS.md": 150,
}}

REQUIRED_MD = [
    "AGENTS.md",
    "BULLETIN.md",
    "PROGRESS.md",
    "RESULTS.md",
    "PROBLEMS.md",
    "INNOVATIONS.md",
    "{data_doc}",
]

REQUIRED_TSV = {{
{tsv_map}}}

# Extend with institution subnets or cluster storage prefixes if needed.
PRIVACY_PATTERNS = [
    re.compile(r"\\b(?:10\\.\\d{{1,3}}|172\\.(?:1[6-9]|2\\d|3[01])|192\\.168)\\.\\d{{1,3}}\\.\\d{{1,3}}\\b"),
    re.compile(r"(?:/home/|/Users/|[A-Za-z]:\\\\Users\\\\)[A-Za-z0-9._-]+"),
    re.compile(r"\\b(?:ghp_[A-Za-z0-9]{{20,}}|github_pat_[A-Za-z0-9_]{{20,}}|sk-[A-Za-z0-9]{{20,}}|AKIA[0-9A-Z]{{16}})\\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]


def read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def main() -> int:
    failures: list[str] = []

    budget_notes: list[str] = []
    for name in REQUIRED_MD:
        p = REPO_ROOT / name
        if not p.is_file():
            failures.append(f"missing required file: {{name}}")
            continue
        n = len(read_lines(p))
        if name in LINE_BUDGETS:
            budget_notes.append(f"{{name}}={{n}}/{{LINE_BUDGETS[name]}}")
            if n > LINE_BUDGETS[name]:
                failures.append(f"line budget exceeded: {{name}} has {{n}} > {{LINE_BUDGETS[name]}}")
    ok_b = not any("budget" in f or "missing" in f for f in failures)
    print(f"line_budgets\\t{{'PASS' if ok_b else 'FAIL'}}\\t{{', '.join(budget_notes)}}")

    tsv_notes: list[str] = []
    tsv_ok = True
    for rel, expected_cols in REQUIRED_TSV.items():
        p = REPO_ROOT / rel
        if not p.is_file():
            failures.append(f"missing required TSV: {{rel}}")
            tsv_ok = False
            continue
        lines = [ln for ln in read_lines(p) if ln.strip()]
        if len(lines) < 2:
            failures.append(f"TSV empty or header-only: {{rel}}")
            tsv_ok = False
            continue
        for idx, ln in enumerate(lines, 1):
            cols = ln.split("\\t")
            if len(cols) != expected_cols:
                failures.append(f"{{rel}}:{{idx}} expected {{expected_cols}} cols, got {{len(cols)}}")
                tsv_ok = False
            elif any(c.strip() == "" for c in cols):
                failures.append(f"{{rel}}:{{idx}} has empty cell")
                tsv_ok = False
        tsv_notes.append(f"{{p.name}}={{len(lines)-1}}rows")
    print(f"tsv_ledgers\\t{{'PASS' if tsv_ok else 'FAIL'}}\\t{{', '.join(tsv_notes)}}")

    zombies: list[str] = []
    in_claim = False
    bulletin = REPO_ROOT / "BULLETIN.md"
    if bulletin.is_file():
        for line in read_lines(bulletin):
            if line.startswith("## 活跃任务认领"):
                in_claim = True
                continue
            if in_claim and line.startswith("## "):
                break
            if in_claim and line.startswith("|") and not line.startswith("| 任务") and not line.startswith("| :---"):
                cols = [c.strip() for c in line.strip("|").split("|")]
                if len(cols) >= 3 and ("已完成" in cols[2] or "闭环" in cols[2]) and "待" not in cols[2]:
                    zombies.append(f"{{cols[0]}} ({{cols[2]}})")
    if zombies:
        failures.append(f"zombie completed rows in BULLETIN.md: {{', '.join(zombies)}}")
    print(f"bulletin_locks\\t{{'PASS' if not zombies else 'FAIL'}}\\tzombies={{len(zombies)}}")

    broken: list[str] = []
    link_re = re.compile(r"\\[[^\\]]+\\]\\(([^)]+)\\)")
    for name in REQUIRED_MD:
        md = REPO_ROOT / name
        if not md.is_file():
            continue
        for idx, line in enumerate(read_lines(md), 1):
            for raw in link_re.findall(line):
                target = raw.split("#", 1)[0].strip()
                if not target or target.startswith(("http://", "https://", "mailto:", "file://")):
                    continue
                if not (md.parent / target).resolve().exists():
                    broken.append(f"{{name}}:{{idx}} -> {{raw}}")
    if broken:
        failures.extend(f"broken link: {{b}}" for b in broken)
    print(f"markdown_links\\t{{'PASS' if not broken else 'FAIL'}}\\tbroken={{len(broken)}}")

    leaks: list[str] = []
    for rel in REQUIRED_MD + list(REQUIRED_TSV.keys()):
        p = REPO_ROOT / rel
        if not p.is_file():
            continue
        for idx, line in enumerate(read_lines(p), 1):
            for pat in PRIVACY_PATTERNS:
                if pat.search(line):
                    leaks.append(f"{{rel}}:{{idx}}")
    if leaks:
        failures.extend(f"privacy leak: {{lk}}" for lk in leaks)
    print(f"privacy_guard\\t{{'PASS' if not leaks else 'FAIL'}}\\tleaks={{len(leaks)}}")

    if failures:
        for f in failures:
            print(f"ERROR: {{f}}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def build_files(name: str, mode: str, goal: str) -> dict[str, str]:
    data_doc = "DATASETS.md" if mode == "research" else "TestDataset.md"
    tsvs = RESEARCH_TSV if mode == "research" else ENGINEERING_TSV
    tsv_bullets = (
        "  - `ledgers/literature_ledger.tsv`：已核验文献唯一机器可读真源。\n"
        "  - `ledgers/dataset_ledger.tsv`：公开与本地数据源规模及配对率真源。\n"
        "  - `ledgers/feasibility_ledger.tsv`：路线可行性评分、算力门槛与风险真源。"
        if mode == "research"
        else "  - `ledgers/benchmark_ledger.tsv`：各轮本地与集群实测耗时、内存、精度唯一机器可读真源。"
    )

    files: dict[str, str] = {
        "AGENTS.md": f"""# {name} 项目协作与 SSOT 规范

## 1. 工作区定位与 SSOT 文档体系

- **{name}**：{goal}
- **文档单一职责与行预算**：
{tsv_bullets}
  - `BULLETIN.md`（`<= 50` 行）：仅留活跃任务认领与近 3 条交接，锁清零后已完成行立即移出。
  - `PROGRESS.md`（`<= 110` 行）：全局架构拓扑、模块一行索引、必过门禁与下一阶段路线图。
  - `RESULTS.md`（`<= 150` 行）：仅维护最新旗舰总表与核心结论，严禁堆砌历史流水日志。
  - `PROBLEMS.md`：记录上游实锤缺陷或领域硬瓶颈（`DATA-*`/`MOD-*`/`EVAL-*`）。
  - `INNOVATIONS.md`：凝练算法（`A*`）、工程（`E*`）与科学验证（`S*`）创新点。
  - `{data_doc}`：数据集规模、获取方式、测试场景与权限边界索引。

## 2. 协作与审计门禁

1. **先读后干**：新对话开工先读 `BULLETIN.md` 与 `PROGRESS.md`，避免重复调研或并发撞文件。
2. **严禁编造数据**：写入 `ledgers/*.tsv` 与 `.md` 的文献、样本量与实测数字须有出处，缺省标 `EST` 或 `NA`。
3. **完工必跑审计**：修改文档或账本后执行 `python3 scripts/doc_audit.py`，确保 5 项门禁全 `PASS`。
4. **隐私边界**：含内网 IP、本机绝对路径或个人集群原始路径的文档写入 `.git/info/exclude`，公开仓仅留抽象统计。
""",
        "BULLETIN.md": f"""# {name} 多对话协作公告牌

> **协作铁律**：先读后领；`BULLETIN <= 50` 行、`PROGRESS <= 110` 行、`RESULTS <= 150` 行；机器真源入 `ledgers/*.tsv`；完工必跑 `python3 scripts/doc_audit.py`。

---

## 活跃任务认领

| 任务代号 | 负责模块 / 独占文件范围 | 状态 | 认领摘要 | 备注 |
| :--- | :--- | :---: | :--- | :--- |
| **P0 · 立项与首轮盘点** | `PROGRESS.md` / `PROBLEMS.md` / `ledgers/*.tsv` | `待启动` | — | 脚手架已初始化 |

---

## 最近交接（仅保留近 3 条）

- **`Init` SSOT 架构初始化**：通过 `ssot-project`（`{mode}` 模式）生成 7 份 `.md` + `ledgers/*.tsv` + `scripts/doc_audit.py`。
""",
        "PROGRESS.md": f"""# {name} 全局进度总览

- **项目目标**：{goal}
- **文档索引**：协作看板 [BULLETIN.md](./BULLETIN.md)｜旗舰总表 [RESULTS.md](./RESULTS.md)｜瓶颈/缺陷 [PROBLEMS.md](./PROBLEMS.md)｜创新档案 [INNOVATIONS.md](./INNOVATIONS.md)｜数据索引 [{data_doc}](./{data_doc})。

## 1. 全局架构拓扑

```text
[待补充：输入底座 / 核心模块 / 验证闭环分层图]
```

## 2. 模块与工作流状态索引

| 模块 / 工作流 | 状态 | 最新里程碑摘要 | 对应真源 |
| :--- | :---: | :--- | :--- |
| **W0 · 初始化** | 已完成 | SSOT 文档与门禁脚手架就绪 | [BULLETIN.md](./BULLETIN.md) |

## 3. 统一文档与验证门禁

```bash
python3 scripts/doc_audit.py
```

## 4. 下一阶段路线图

1. 完成首轮问题/缺陷摸底并写入 [PROBLEMS.md](./PROBLEMS.md) 与 `ledgers/*.tsv`。
2. 明确首期 MVP 范围与量化验收指标并同步至 [RESULTS.md](./RESULTS.md)。
""",
        "RESULTS.md": f"""# {name} 最新旗舰总表与实证看板

本页仅保留最新生效版本的一行旗舰总表，详细逐轮记录统一归档至 `ledgers/*.tsv`。

---

## 1. 旗舰总表

| 对象 / 路线 | 当前状态 | 核心指标 / 收益 | 风险或备注 |
| :--- | :---: | :--- | :--- |
| **基线占位** | 待实测 | NA | 待填充首轮结果 |
""",
        "PROBLEMS.md": f"""# {name} 核心瓶颈与缺陷档案

本页记录已核验的上游软件缺陷或领域硬瓶颈，作为立项红队与论文 Motivation 底座；破局设计见 [INNOVATIONS.md](./INNOVATIONS.md)。

---

## 1. 核心瓶颈清单

| 编号 | 模块 / 维度 | 机理剖析 | 定量影响 / 风险 | 破局口径 |
| :--- | :--- | :--- | :--- | :--- |
| `P-1` | 待补充 | 待补充 | NA | 待补充 |
""",
        "INNOVATIONS.md": f"""# {name} 算法、工程与验证创新档案

本页按 **算法（`A*`）**、**工程（`E*`）**、**科学验证（`S*`）** 凝练核心创新点；对应痛点见 [PROBLEMS.md](./PROBLEMS.md)。

---

## 一、算法创新（`A*`）

### `A1` · 待补充
- **解决痛点**：待补充
- **核心设计**：待补充
- **实测收益**：待补充
""",
        data_doc: f"""# {name} 数据集与测试基准索引

本页索引公开数据库、仿真基准与本地验证数据（机器可读真源见 `ledgers/*.tsv`）。

---

## 1. 数据源清单

| 数据源 | 规模 / 模态 | 访问方式 | 项目角色 |
| :--- | :--- | :--- | :--- |
| 待补充 | NA | NA | 待补充 |
""",
        "scripts/doc_audit.py": build_doc_audit(mode),
    }
    files.update(tsvs)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description="Initialize an SSOT project workspace.")
    ap.add_argument("--dir", required=True, help="Target project directory path")
    ap.add_argument("--name", required=True, help="Project display name")
    ap.add_argument("--mode", choices=("research", "engineering"), default="research")
    ap.add_argument("--goal", default="待补充一句话项目目标", help="One-sentence project goal")
    ap.add_argument("--force", action="store_true", help="Overwrite existing files")
    args = ap.parse_args()

    project_dir = Path(args.dir).expanduser().resolve()
    project_dir.mkdir(parents=True, exist_ok=True)
    files = build_files(args.name, args.mode, args.goal)

    created, skipped = [], []
    for rel, content in files.items():
        dst = project_dir / rel
        if dst.exists() and not args.force:
            skipped.append(rel)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(content, encoding="utf-8")
        if rel == "scripts/doc_audit.py":
            dst.chmod(0o755)
        created.append(rel)

    print(f"initialized: {project_dir} (mode={args.mode}, created={len(created)}, skipped={len(skipped)})")
    if skipped:
        print("skipped existing:", ", ".join(skipped))

    res = subprocess.run([sys.executable, str(project_dir / "scripts/doc_audit.py")], check=False)
    return res.returncode


if __name__ == "__main__":
    raise SystemExit(main())
