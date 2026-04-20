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
