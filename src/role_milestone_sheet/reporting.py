def collect_unclassified_tasks(tasks: list) -> list:
    return [task for task in tasks if not task.role_id or not task.stage]
