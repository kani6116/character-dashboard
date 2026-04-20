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
