from collections import defaultdict

from role_milestone_sheet.base_client import fetch_base_rows
from role_milestone_sheet.config_loader import load_json
from role_milestone_sheet.normalize import normalize_row
from role_milestone_sheet.overrides import apply_manual_overrides
from role_milestone_sheet.paths import project_paths
from role_milestone_sheet.progress import summarize_role_for_milestone
from role_milestone_sheet.reporting import collect_unclassified_tasks
from role_milestone_sheet.sheet_rows import build_summary_row


def main() -> int:
    paths = project_paths()
    role_aliases = load_json(paths["role_aliases"])["roles"]
    form_config = load_json(paths["form_aliases"])
    stage_aliases = load_json(paths["stage_aliases"])["stages"]
    milestones = load_json(paths["milestones"])["milestones"]
    overrides = load_json(paths["manual_overrides"])["overrides"]

    raw_rows = fetch_base_rows()
    normalized = [normalize_row(row, role_aliases, form_config, stage_aliases) for row in raw_rows]
    unclassified = collect_unclassified_tasks(normalized)
    merged = apply_manual_overrides(normalized, overrides)

    grouped = defaultdict(list)
    for task in merged:
        if task.role_id:
            grouped[(task.role_id, task.role_name)].append(task)

    summary_rows = []
    for (role_id, role_name), tasks in grouped.items():
        milestone_map = {item: summarize_role_for_milestone(tasks, item) for item in milestones}
        summary_rows.append(build_summary_row(role_id, role_name, milestones, milestone_map, ""))

    print({"unclassified_count": len(unclassified)})
    print(summary_rows[:3])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
