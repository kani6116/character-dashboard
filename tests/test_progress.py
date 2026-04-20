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


def test_summarize_role_for_milestone_returns_to_animation_after_special_action_done():
    tasks = [
        NormalizedTask("1007", "闺蜜", "正比", "立绘", "正比立绘", "2026-04-20", "2026-04-20", "已完成"),
        NormalizedTask("1007", "闺蜜", "正比", "跑图", "正比跑图", "2026-04-24", "2026-04-24", "已完成"),
        NormalizedTask("1007", "闺蜜", "正比", "特殊动作", "正比特殊动作", "2026-05-02", "2026-05-02", "已完成"),
    ]

    summary = summarize_role_for_milestone(tasks, "2026-05-10")

    assert summary["regular_status"] == "到动画"
    assert summary["node_status"] == "到动画"
