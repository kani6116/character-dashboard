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
