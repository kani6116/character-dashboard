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
