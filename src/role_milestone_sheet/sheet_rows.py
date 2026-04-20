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
        done_by_milestone = False
        if task.status == "已完成":
            if task.done_date and task.done_date <= milestone:
                done_by_milestone = True
            elif task.due_date and task.due_date <= milestone:
                done_by_milestone = True
        if done_by_milestone:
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
