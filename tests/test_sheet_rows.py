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
