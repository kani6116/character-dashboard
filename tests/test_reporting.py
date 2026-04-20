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
