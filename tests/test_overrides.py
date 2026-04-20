from role_milestone_sheet.overrides import apply_manual_overrides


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
