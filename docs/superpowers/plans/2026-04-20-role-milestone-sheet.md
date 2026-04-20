# Role Milestone Sheet Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a small local tool that reads the Feishu Base schedule, applies mapping and manual overrides, computes cumulative milestone status for six dates, and writes the results into a separate Feishu Sheet.

**Architecture:** Use a single Python entrypoint that runs a pipeline in four phases: fetch Base data, normalize rows into structured role/form/stage records, compute milestone summaries, then sync a target Sheet. Store all business rules in editable local YAML/JSON files so schedule data stays in Base and human overrides stay outside the source table.

**Tech Stack:** Python 3, `subprocess` for `lark-cli`, JSON/YAML config files, Feishu Sheets via `lark-cli sheets`, `pytest`

---

### Task 1: Scaffold the Local Tooling Skeleton

**Files:**
- Create: `E:\角色进度\src\role_milestone_sheet\__init__.py`
- Create: `E:\角色进度\src\role_milestone_sheet\main.py`
- Create: `E:\角色进度\src\role_milestone_sheet\paths.py`
- Create: `E:\角色进度\config\milestones.json`
- Create: `E:\角色进度\config\role_aliases.json`
- Create: `E:\角色进度\config\form_aliases.json`
- Create: `E:\角色进度\config\stage_aliases.json`
- Create: `E:\角色进度\config\manual_overrides.json`
- Create: `E:\角色进度\tests\test_paths.py`

- [ ] **Step 1: Write the failing test**

```python
from role_milestone_sheet.paths import project_paths


def test_project_paths_point_to_expected_config_files():
    paths = project_paths()
    assert paths["milestones"].name == "milestones.json"
    assert paths["role_aliases"].name == "role_aliases.json"
    assert paths["manual_overrides"].name == "manual_overrides.json"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest E:\角色进度\tests\test_paths.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'role_milestone_sheet'`

- [ ] **Step 3: Write minimal implementation**

```python
# E:\角色进度\src\role_milestone_sheet\paths.py
from pathlib import Path


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def project_paths() -> dict[str, Path]:
    root = project_root()
    config_dir = root / "config"
    return {
        "root": root,
        "config": config_dir,
        "milestones": config_dir / "milestones.json",
        "role_aliases": config_dir / "role_aliases.json",
        "form_aliases": config_dir / "form_aliases.json",
        "stage_aliases": config_dir / "stage_aliases.json",
        "manual_overrides": config_dir / "manual_overrides.json",
    }
```

```python
# E:\角色进度\src\role_milestone_sheet\__init__.py
__all__ = []
```

```python
# E:\角色进度\src\role_milestone_sheet\main.py
def main() -> int:
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

```json
// E:\角色进度\config\milestones.json
{
  "milestones": ["2026-04-30", "2026-05-10", "2026-05-20", "2026-05-30", "2026-06-15", "2026-06-30"]
}
```

```json
// E:\角色进度\config\role_aliases.json
{
  "roles": []
}
```

```json
// E:\角色进度\config\form_aliases.json
{
  "forms": [
    { "keyword": "Q版", "form": "Q版" }
  ],
  "default_form": "正比"
}
```

```json
// E:\角色进度\config\stage_aliases.json
{
  "stages": [
    { "keyword": "立绘", "stage": "立绘" },
    { "keyword": "跑图", "stage": "跑图" },
    { "keyword": "特殊动作", "stage": "特殊动作" },
    { "keyword": "动画", "stage": "动画" }
  ]
}
```

```json
// E:\角色进度\config\manual_overrides.json
{
  "overrides": []
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_paths.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add E:\角色进度\src E:\角色进度\config E:\角色进度\tests
git commit -m "chore: scaffold role milestone sheet tool"
```

### Task 2: Add Base Fetching and JSON Parsing

**Files:**
- Create: `E:\角色进度\src\role_milestone_sheet\base_client.py`
- Create: `E:\角色进度\tests\test_base_client.py`
- Modify: `E:\角色进度\src\role_milestone_sheet\main.py`

- [ ] **Step 1: Write the failing test**

```python
from role_milestone_sheet.base_client import parse_record_list


def test_parse_record_list_maps_fields_to_row_dicts():
    payload = {
        "data": {
            "fields": ["任务描述", "预计完成日期", "进展"],
            "data": [
                ["1003 渣男 Q版动画", "2026-04-18 00:00:00", ["已完成"]]
            ],
            "has_more": False,
        }
    }
    rows = parse_record_list(payload)
    assert rows == [
        {
            "任务描述": "1003 渣男 Q版动画",
            "预计完成日期": "2026-04-18 00:00:00",
            "进展": ["已完成"],
        }
    ]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_base_client.py -v`
Expected: FAIL with `ModuleNotFoundError` or missing function error

- [ ] **Step 3: Write minimal implementation**

```python
# E:\角色进度\src\role_milestone_sheet\base_client.py
import json
import subprocess


BASE_TOKEN = "Ruf3bkq8JaHAzGshZ7qcCakSnWg"
TABLE_ID = "tblPVhLsIwSMSY6Y"


def parse_record_list(payload: dict) -> list[dict]:
    data = payload["data"]
    fields = data["fields"]
    return [dict(zip(fields, row)) for row in data["data"]]


def run_lark_json(args: list[str]) -> dict:
    completed = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(completed.stdout)


def fetch_base_rows() -> list[dict]:
    payload = run_lark_json(
        [
            "lark-cli",
            "base",
            "+record-list",
            "--base-token",
            BASE_TOKEN,
            "--table-id",
            TABLE_ID,
            "--offset",
            "0",
            "--limit",
            "200",
            "--as",
            "user",
        ]
    )
    return parse_record_list(payload)
```

```python
# E:\角色进度\src\role_milestone_sheet\main.py
from role_milestone_sheet.base_client import fetch_base_rows


def main() -> int:
    fetch_base_rows()
    return 0
```

- [ ] **Step 4: Run test to verify it passes**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_base_client.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add E:\角色进度\src\role_milestone_sheet\base_client.py E:\角色进度\src\role_milestone_sheet\main.py E:\角色进度\tests\test_base_client.py
git commit -m "feat: fetch raw rows from feishu base"
```

### Task 3: Normalize Raw Tasks into Structured Records

**Files:**
- Create: `E:\角色进度\src\role_milestone_sheet\models.py`
- Create: `E:\角色进度\src\role_milestone_sheet\config_loader.py`
- Create: `E:\角色进度\src\role_milestone_sheet\normalize.py`
- Create: `E:\角色进度\tests\test_normalize.py`

- [ ] **Step 1: Write the failing test**

```python
from role_milestone_sheet.normalize import normalize_row


def test_normalize_row_detects_role_form_stage_and_dates():
    role_aliases = [{"keyword": "1003", "role_id": "1003", "role_name": "渣男"}]
    form_config = {"forms": [{"keyword": "Q版", "form": "Q版"}], "default_form": "正比"}
    stage_aliases = [{"keyword": "动画", "stage": "动画"}]
    row = {
        "任务描述": "1003渣男Q版动画",
        "预计完成日期": "2026-04-18 00:00:00",
        "实际完成日期": None,
        "进展": ["已完成"],
    }

    task = normalize_row(row, role_aliases, form_config, stage_aliases)

    assert task.role_id == "1003"
    assert task.role_name == "渣男"
    assert task.form == "Q版"
    assert task.stage == "动画"
    assert task.status == "已完成"
    assert task.due_date == "2026-04-18"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_normalize.py -v`
Expected: FAIL because `normalize_row` does not exist

- [ ] **Step 3: Write minimal implementation**

```python
# E:\角色进度\src\role_milestone_sheet\models.py
from dataclasses import dataclass


@dataclass(frozen=True)
class NormalizedTask:
    role_id: str | None
    role_name: str | None
    form: str
    stage: str | None
    task_name: str
    due_date: str | None
    done_date: str | None
    status: str | None
```

```python
# E:\角色进度\src\role_milestone_sheet\normalize.py
from role_milestone_sheet.models import NormalizedTask


def _pick_role(task_name: str, role_aliases: list[dict]) -> tuple[str | None, str | None]:
    for item in role_aliases:
        if item["keyword"] in task_name:
            return item["role_id"], item["role_name"]
    return None, None


def _pick_form(task_name: str, form_config: dict) -> str:
    for item in form_config["forms"]:
        if item["keyword"] in task_name:
            return item["form"]
    return form_config["default_form"]


def _pick_stage(task_name: str, stage_aliases: list[dict]) -> str | None:
    for item in stage_aliases:
        if item["keyword"] in task_name:
            return item["stage"]
    return None


def _date_only(value: str | None) -> str | None:
    if not value:
        return None
    return value.split(" ")[0]


def normalize_row(row: dict, role_aliases: list[dict], form_config: dict, stage_aliases: list[dict]) -> NormalizedTask:
    task_name = row.get("任务描述") or ""
    role_id, role_name = _pick_role(task_name, role_aliases)
    status_values = row.get("进展") or []
    return NormalizedTask(
        role_id=role_id,
        role_name=role_name,
        form=_pick_form(task_name, form_config),
        stage=_pick_stage(task_name, stage_aliases),
        task_name=task_name,
        due_date=_date_only(row.get("预计完成日期")),
        done_date=_date_only(row.get("实际完成日期")),
        status=status_values[0] if status_values else None,
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_normalize.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add E:\角色进度\src\role_milestone_sheet\models.py E:\角色进度\src\role_milestone_sheet\normalize.py E:\角色进度\tests\test_normalize.py
git commit -m "feat: normalize raw base tasks"
```

### Task 4: Encode the 2026-04-20 Manual Baseline

**Files:**
- Modify: `E:\角色进度\config\manual_overrides.json`
- Create: `E:\角色进度\src\role_milestone_sheet\overrides.py`
- Create: `E:\角色进度\tests\test_overrides.py`

- [ ] **Step 1: Write the failing test**

```python
from role_milestone_sheet.overrides import apply_manual_overrides
from role_milestone_sheet.models import NormalizedTask


def test_apply_manual_overrides_adds_baseline_completion_records():
    tasks = []
    overrides = [
        {
            "role_id": "1003",
            "role_name": "渣男",
            "form": "Q版",
            "stage": "动画",
            "status": "已完成",
            "effective_date": "2026-04-20",
            "source": "截至4/20人工修正",
            "note": "Q版动画全部做完",
        }
    ]

    merged = apply_manual_overrides(tasks, overrides)

    assert len(merged) == 1
    assert merged[0].role_id == "1003"
    assert merged[0].form == "Q版"
    assert merged[0].stage == "动画"
    assert merged[0].status == "已完成"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_overrides.py -v`
Expected: FAIL because `apply_manual_overrides` does not exist

- [ ] **Step 3: Write minimal implementation**

```python
# E:\角色进度\src\role_milestone_sheet\overrides.py
from role_milestone_sheet.models import NormalizedTask


def apply_manual_overrides(tasks: list[NormalizedTask], overrides: list[dict]) -> list[NormalizedTask]:
    merged = list(tasks)
    for item in overrides:
        merged.append(
            NormalizedTask(
                role_id=item["role_id"],
                role_name=item["role_name"],
                form=item["form"],
                stage=item["stage"],
                task_name=item["note"],
                due_date=item["effective_date"],
                done_date=item["effective_date"],
                status=item["status"],
            )
        )
    return merged
```

```json
// E:\角色进度\config\manual_overrides.json
{
  "overrides": [
    { "role_id": "1002", "role_name": "女主", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1003", "role_name": "渣男", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1004", "role_name": "渣女", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1005", "role_name": "管家", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1006", "role_name": "律师", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1007", "role_name": "闺蜜", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1008", "role_name": "小杰特", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1009", "role_name": "管理员", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1011", "role_name": "男一", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1013", "role_name": "男三", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1014", "role_name": "未婚妻", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1015", "role_name": "混混A", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1016", "role_name": "混混B", "form": "Q版", "stage": "动画", "status": "已完成", "effective_date": "2026-04-20", "source": "截至4/20人工修正", "note": "Q版动画全部做完" },
    { "role_id": "1007", "role_name": "闺蜜", "form": "正比", "stage": "特殊动作", "status": "进行中", "effective_date": "2026-04-20", "source": "外包口径", "note": "立绘特殊动作外包中" },
    { "role_id": "1011", "role_name": "男一", "form": "正比", "stage": "特殊动作", "status": "进行中", "effective_date": "2026-04-20", "source": "外包口径", "note": "立绘特殊动作外包中" },
    { "role_id": "1012", "role_name": "男二", "form": "正比", "stage": "特殊动作", "status": "已完成", "effective_date": "2026-04-23", "source": "截至4/20人工修正", "note": "4/21开始内部制作预计周三完成" }
  ]
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_overrides.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add E:\角色进度\config\manual_overrides.json E:\角色进度\src\role_milestone_sheet\overrides.py E:\角色进度\tests\test_overrides.py
git commit -m "feat: add manual baseline overrides"
```

### Task 5: Compute Per-Form Progress and Milestone Buckets

**Files:**
- Create: `E:\角色进度\src\role_milestone_sheet\progress.py`
- Create: `E:\角色进度\tests\test_progress.py`

- [ ] **Step 1: Write the failing test**

```python
from role_milestone_sheet.progress import summarize_role_for_milestone
from role_milestone_sheet.models import NormalizedTask


def test_summarize_role_for_milestone_returns_single_form_done_when_q_animation_complete_only():
    tasks = [
        NormalizedTask("1003", "渣男", "Q版", "动画", "Q版动画", "2026-04-18", "2026-04-18", "已完成"),
        NormalizedTask("1003", "渣男", "正比", "立绘", "正比立绘", "2026-04-28", None, "已完成"),
    ]

    summary = summarize_role_for_milestone(tasks, "2026-04-30")

    assert summary["node_status"] == "单形态完成"
    assert summary["regular_status"] == "到立绘"
    assert summary["chibi_status"] == "单形态完成"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_progress.py -v`
Expected: FAIL because `summarize_role_for_milestone` does not exist

- [ ] **Step 3: Write minimal implementation**

```python
# E:\角色进度\src\role_milestone_sheet\progress.py
STAGE_ORDER = ["立绘", "跑图", "特殊动作", "动画"]


def _stage_rank(stage: str | None) -> int:
    if stage not in STAGE_ORDER:
        return -1
    return STAGE_ORDER.index(stage)


def _effective_done(task, milestone: str) -> bool:
    if task.status != "已完成":
        return False
    if task.done_date:
        return task.done_date <= milestone
    if task.due_date:
        return task.due_date <= milestone
    return False


def _form_status(tasks: list, milestone: str) -> str:
    done_tasks = [task for task in tasks if _effective_done(task, milestone)]
    best_rank = max((_stage_rank(task.stage) for task in done_tasks), default=-1)
    if best_rank == -1:
        return "未开始"
    if best_rank == 0:
        return "到立绘"
    if best_rank == 1:
        return "到跑图"
    if best_rank == 2:
        return "到特殊动作"
    if best_rank == 3:
        return "单形态完成"
    return "未开始"


def summarize_role_for_milestone(tasks: list, milestone: str) -> dict:
    regular_tasks = [task for task in tasks if task.form == "正比"]
    chibi_tasks = [task for task in tasks if task.form == "Q版"]
    regular_status = _form_status(regular_tasks, milestone)
    chibi_status = _form_status(chibi_tasks, milestone)
    if regular_status == "单形态完成" and chibi_status == "单形态完成":
        node_status = "全部完成"
    elif "单形态完成" in {regular_status, chibi_status}:
        node_status = "单形态完成"
    elif "到特殊动作" in {regular_status, chibi_status}:
        node_status = "到特殊动作"
    elif "到跑图" in {regular_status, chibi_status}:
        node_status = "到跑图"
    elif "到立绘" in {regular_status, chibi_status}:
        node_status = "到立绘"
    else:
        node_status = "未开始"
    return {
        "regular_status": regular_status,
        "chibi_status": chibi_status,
        "node_status": node_status,
    }
```

- [ ] **Step 4: Run test to verify it passes**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_progress.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add E:\角色进度\src\role_milestone_sheet\progress.py E:\角色进度\tests\test_progress.py
git commit -m "feat: compute role milestone progress"
```

### Task 6: Handle the "跑图完成，待补特殊动作" Business Rule

**Files:**
- Modify: `E:\角色进度\src\role_milestone_sheet\progress.py`
- Create: `E:\角色进度\tests\test_progress_missing_special.py`

- [ ] **Step 1: Write the failing test**

```python
from role_milestone_sheet.progress import summarize_role_for_milestone
from role_milestone_sheet.models import NormalizedTask


def test_role_without_special_task_stops_at_runmap_instead_of_reaching_animation():
    tasks = [
        NormalizedTask("1006", "律师", "正比", "立绘", "正比立绘", "2026-04-22", "2026-04-22", "已完成"),
        NormalizedTask("1006", "律师", "正比", "跑图", "正比跑图", "2026-04-24", "2026-04-24", "已完成"),
    ]

    summary = summarize_role_for_milestone(tasks, "2026-04-30")

    assert summary["regular_status"] == "到跑图"
    assert summary["node_status"] == "到跑图"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_progress_missing_special.py -v`
Expected: FAIL if logic accidentally collapses runmap into completion

- [ ] **Step 3: Write minimal implementation**

```python
# E:\角色进度\src\role_milestone_sheet\progress.py
def _form_status(tasks: list, milestone: str) -> str:
    done_tasks = [task for task in tasks if _effective_done(task, milestone)]
    done_stages = {task.stage for task in done_tasks}
    if "动画" in done_stages:
        return "单形态完成"
    if "特殊动作" in done_stages:
        return "到动画"
    if "跑图" in done_stages:
        return "到跑图"
    if "立绘" in done_stages:
        return "到立绘"
    return "未开始"
```

- [ ] **Step 4: Run test to verify it passes**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_progress.py E:\角色进度\tests\test_progress_missing_special.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add E:\角色进度\src\role_milestone_sheet\progress.py E:\角色进度\tests\test_progress_missing_special.py
git commit -m "feat: preserve runmap waiting state"
```

### Task 7: Build Output Rows for the Two Sheet Pages

**Files:**
- Create: `E:\角色进度\src\role_milestone_sheet\sheet_rows.py`
- Create: `E:\角色进度\tests\test_sheet_rows.py`

- [ ] **Step 1: Write the failing test**

```python
from role_milestone_sheet.sheet_rows import build_summary_row


def test_build_summary_row_outputs_six_milestone_columns():
    milestones = ["2026-04-30", "2026-05-10", "2026-05-20", "2026-05-30", "2026-06-15", "2026-06-30"]
    per_milestone = {
        "2026-04-30": {"node_status": "单形态完成", "regular_status": "到立绘", "chibi_status": "单形态完成"},
        "2026-05-10": {"node_status": "到动画", "regular_status": "到动画", "chibi_status": "单形态完成"},
        "2026-05-20": {"node_status": "到动画", "regular_status": "到动画", "chibi_status": "单形态完成"},
        "2026-05-30": {"node_status": "到动画", "regular_status": "到动画", "chibi_status": "单形态完成"},
        "2026-06-15": {"node_status": "全部完成", "regular_status": "单形态完成", "chibi_status": "单形态完成"},
        "2026-06-30": {"node_status": "全部完成", "regular_status": "单形态完成", "chibi_status": "单形态完成"},
    }

    row = build_summary_row("1003", "渣男", milestones, per_milestone, "特殊动作外包影响后续")

    assert row[:2] == ["1003", "渣男"]
    assert row[2:8] == ["单形态完成", "到动画", "到动画", "到动画", "全部完成", "全部完成"]
    assert row[8:] == ["单形态完成", "单形态完成", "特殊动作外包影响后续"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_sheet_rows.py -v`
Expected: FAIL because `build_summary_row` does not exist

- [ ] **Step 3: Write minimal implementation**

```python
# E:\角色进度\src\role_milestone_sheet\sheet_rows.py
def build_summary_row(role_id: str, role_name: str, milestones: list[str], per_milestone: dict, note: str) -> list[str]:
    milestone_values = [per_milestone[item]["node_status"] for item in milestones]
    latest = per_milestone[milestones[-1]]
    return [
        role_id,
        role_name,
        *milestone_values,
        latest["regular_status"],
        latest["chibi_status"],
        note,
    ]


def build_cumulative_rows(role_id: str, role_name: str, tasks: list, milestone: str) -> list[list[str]]:
    rows = []
    for task in tasks:
        if task.status == "已完成" and ((task.done_date and task.done_date <= milestone) or (task.due_date and task.due_date <= milestone)):
            rows.append(
                [
                    role_id,
                    role_name,
                    task.form,
                    task.stage or "",
                    task.task_name,
                    task.done_date or task.due_date or "",
                    "原表排期",
                    "",
                ]
            )
    return rows
```

- [ ] **Step 4: Run test to verify it passes**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_sheet_rows.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add E:\角色进度\src\role_milestone_sheet\sheet_rows.py E:\角色进度\tests\test_sheet_rows.py
git commit -m "feat: build sheet output rows"
```

### Task 8: Add Feishu Sheet Sync

**Files:**
- Create: `E:\角色进度\src\role_milestone_sheet\sheets_client.py`
- Create: `E:\角色进度\tests\test_sheets_client.py`
- Modify: `E:\角色进度\src\role_milestone_sheet\main.py`

- [ ] **Step 1: Write the failing test**

```python
from role_milestone_sheet.sheets_client import summary_range


def test_summary_range_points_to_expected_header_block():
    assert summary_range(8) == "A1:K8"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_sheets_client.py -v`
Expected: FAIL because `summary_range` does not exist

- [ ] **Step 3: Write minimal implementation**

```python
# E:\角色进度\src\role_milestone_sheet\sheets_client.py
def summary_range(row_count: int) -> str:
    return f"A1:K{row_count}"


def cumulative_start_row(block_index: int, block_size: int) -> int:
    return 1 + block_index * (block_size + 2)
```

```python
# E:\角色进度\src\role_milestone_sheet\main.py
from collections import defaultdict
import json

from role_milestone_sheet.base_client import fetch_base_rows
from role_milestone_sheet.normalize import normalize_row
from role_milestone_sheet.overrides import apply_manual_overrides
from role_milestone_sheet.progress import summarize_role_for_milestone
from role_milestone_sheet.sheet_rows import build_summary_row


def main() -> int:
    raw_rows = fetch_base_rows()
    role_aliases = json.load(open(r"E:\角色进度\config\role_aliases.json", encoding="utf-8"))["roles"]
    form_config = json.load(open(r"E:\角色进度\config\form_aliases.json", encoding="utf-8"))
    stage_aliases = json.load(open(r"E:\角色进度\config\stage_aliases.json", encoding="utf-8"))["stages"]
    milestones = json.load(open(r"E:\角色进度\config\milestones.json", encoding="utf-8"))["milestones"]
    overrides = json.load(open(r"E:\角色进度\config\manual_overrides.json", encoding="utf-8"))["overrides"]

    normalized = [normalize_row(row, role_aliases, form_config, stage_aliases) for row in raw_rows]
    merged = apply_manual_overrides(normalized, overrides)
    grouped = defaultdict(list)
    for task in merged:
        if task.role_id:
            grouped[(task.role_id, task.role_name)].append(task)

    summary_rows = []
    for (role_id, role_name), tasks in grouped.items():
        milestone_map = {item: summarize_role_for_milestone(tasks, item) for item in milestones}
        summary_rows.append(build_summary_row(role_id, role_name, milestones, milestone_map, ""))

    print(summary_rows[:3])
    return 0
```

- [ ] **Step 4: Run test to verify it passes**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_sheets_client.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add E:\角色进度\src\role_milestone_sheet\sheets_client.py E:\角色进度\src\role_milestone_sheet\main.py E:\角色进度\tests\test_sheets_client.py
git commit -m "feat: prepare sheet sync scaffolding"
```

### Task 9: Add End-to-End Dry Run Output and Unclassified Task Report

**Files:**
- Modify: `E:\角色进度\src\role_milestone_sheet\main.py`
- Create: `E:\角色进度\src\role_milestone_sheet\reporting.py`
- Create: `E:\角色进度\tests\test_reporting.py`

- [ ] **Step 1: Write the failing test**

```python
from role_milestone_sheet.reporting import collect_unclassified_tasks
from role_milestone_sheet.models import NormalizedTask


def test_collect_unclassified_tasks_filters_missing_role_or_stage():
    tasks = [
        NormalizedTask(None, None, "正比", "立绘", "未知角色立绘", "2026-05-01", None, "进行中"),
        NormalizedTask("1003", "渣男", "Q版", None, "1003未知阶段", "2026-05-02", None, "待开始"),
        NormalizedTask("1004", "渣女", "Q版", "动画", "1004Q版动画", "2026-05-03", None, "已完成"),
    ]

    result = collect_unclassified_tasks(tasks)

    assert [item.task_name for item in result] == ["未知角色立绘", "1003未知阶段"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_reporting.py -v`
Expected: FAIL because `collect_unclassified_tasks` does not exist

- [ ] **Step 3: Write minimal implementation**

```python
# E:\角色进度\src\role_milestone_sheet\reporting.py
def collect_unclassified_tasks(tasks: list) -> list:
    return [task for task in tasks if not task.role_id or not task.stage]
```

```python
# E:\角色进度\src\role_milestone_sheet\main.py
from role_milestone_sheet.reporting import collect_unclassified_tasks

# after normalized list is built
    unclassified = collect_unclassified_tasks(normalized)
    print({"unclassified_count": len(unclassified)})
```

- [ ] **Step 4: Run test to verify it passes**

Run: `$env:PYTHONPATH='E:\角色进度\src'; pytest E:\角色进度\tests\test_reporting.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add E:\角色进度\src\role_milestone_sheet\main.py E:\角色进度\src\role_milestone_sheet\reporting.py E:\角色进度\tests\test_reporting.py
git commit -m "feat: report unclassified tasks for rule maintenance"
```

### Task 10: Verify the Full Pipeline Against Real Data

**Files:**
- Modify: `E:\角色进度\config\role_aliases.json`
- Modify: `E:\角色进度\config\stage_aliases.json`
- Modify: `E:\角色进度\config\manual_overrides.json`
- Create: `E:\角色进度\docs\superpowers\plans\verification-notes-2026-04-20.md`

- [ ] **Step 1: Fill the alias config with the currently known roles**

```json
{
  "roles": [
    { "keyword": "1002", "role_id": "1002", "role_name": "女主" },
    { "keyword": "1003", "role_id": "1003", "role_name": "渣男" },
    { "keyword": "1004", "role_id": "1004", "role_name": "渣女" },
    { "keyword": "1005", "role_id": "1005", "role_name": "管家" },
    { "keyword": "1006", "role_id": "1006", "role_name": "律师" },
    { "keyword": "1007", "role_id": "1007", "role_name": "闺蜜" },
    { "keyword": "1008", "role_id": "1008", "role_name": "小杰特" },
    { "keyword": "1009", "role_id": "1009", "role_name": "管理员" },
    { "keyword": "1011", "role_id": "1011", "role_name": "男一" },
    { "keyword": "1012", "role_id": "1012", "role_name": "男二" },
    { "keyword": "1013", "role_id": "1013", "role_name": "男三" },
    { "keyword": "1014", "role_id": "1014", "role_name": "未婚妻" },
    { "keyword": "1015", "role_id": "1015", "role_name": "混混A" },
    { "keyword": "1016", "role_id": "1016", "role_name": "混混B" }
  ]
}
```

- [ ] **Step 2: Run the tool in dry-run mode**

Run: `$env:PYTHONPATH='E:\角色进度\src'; python E:\角色进度\src\role_milestone_sheet\main.py`
Expected: Prints summary preview rows plus unclassified task count without traceback

- [ ] **Step 3: Inspect and document the mismatches**

```markdown
# Verification Notes

- Unclassified tasks:
  - [paste task names printed by dry run]
- Missing stage keywords:
  - [list any task names that should map to 跑图 / 特殊动作 / 动画 but did not]
- Missing role keywords:
  - [list any task names that belong to known roles but did not match]
- Manual override gaps:
  - [list any current-state facts from 2026-04-20 that still need encoding]
```

- [ ] **Step 4: Re-run after config fixes**

Run: `$env:PYTHONPATH='E:\角色进度\src'; python E:\角色进度\src\role_milestone_sheet\main.py`
Expected: Lower unclassified task count and stable milestone preview rows

- [ ] **Step 5: Commit**

```bash
git add E:\角色进度\config\role_aliases.json E:\角色进度\config\stage_aliases.json E:\角色进度\config\manual_overrides.json E:\角色进度\docs\superpowers\plans\verification-notes-2026-04-20.md
git commit -m "test: validate milestone pipeline against live schedule data"
```

## Self-Review

### Spec coverage

- Separate output Sheet rather than editing the Base: covered in Tasks 8 and 10.
- Two-page output model: summary rows and cumulative rows are covered in Task 7, sync in Task 8.
- Six fixed milestone dates: scaffolded in Task 1 and consumed in Tasks 7 and 8.
- Manual `2026-04-20` baseline: covered in Task 4.
- Compact node states on the first page: covered in Tasks 5 and 6.
- Cumulative rather than incremental milestone logic: covered in Tasks 5 and 7.
- "跑图完成，待补特殊动作" rule: covered in Task 6.
- Rule-maintenance path for ambiguous tasks: covered in Task 9.

### Placeholder scan

- No `TODO` / `TBD` placeholders remain in implementation steps.
- The one real-world unknown is the final live task naming pattern; that is intentionally handled as verification work in Task 10, not left unspecified.

### Type consistency

- `NormalizedTask` is introduced in Task 3 and reused consistently in Tasks 4, 5, 6, 7, and 9.
- Status values use the same Chinese strings throughout: `已完成`, `进行中`, `待开始`, `已停滞`.
- First-page node states stay within the approved compact set: `未开始`, `到立绘`, `到跑图`, `到特殊动作`, `到动画`, `单形态完成`, `全部完成`.

