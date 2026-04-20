STAGE_ORDER = ["立绘", "跑图", "特殊动作", "动画"]


def _stage_rank(stage: str | None) -> int:
    if stage not in STAGE_ORDER:
        return -1
    return STAGE_ORDER.index(stage)


def _effective_done(task, milestone: str) -> bool:
    if task.status != "已完成":
        return False
    if task.done_date:
        return task.done_date <= milestone
    if task.due_date:
        return task.due_date <= milestone
    return False


def _form_status(tasks: list, milestone: str) -> str:
    done_tasks = [task for task in tasks if _effective_done(task, milestone)]
    done_stages = {task.stage for task in done_tasks}
    if "动画" in done_stages:
        return "单形态完成"
    if "特殊动作" in done_stages:
        return "到动画"
    if "跑图" in done_stages:
        return "到跑图"
    if "立绘" in done_stages:
        return "到立绘"
    return "未开始"


def summarize_role_for_milestone(tasks: list, milestone: str) -> dict:
    regular_tasks = [task for task in tasks if task.form == "正比"]
    chibi_tasks = [task for task in tasks if task.form == "Q版"]
    regular_status = _form_status(regular_tasks, milestone)
    chibi_status = _form_status(chibi_tasks, milestone)
    if regular_status == "单形态完成" and chibi_status == "单形态完成":
        node_status = "全部完成"
    elif "单形态完成" in {regular_status, chibi_status}:
        node_status = "单形态完成"
    elif "到动画" in {regular_status, chibi_status}:
        node_status = "到动画"
    elif "到跑图" in {regular_status, chibi_status}:
        node_status = "到跑图"
    elif "到立绘" in {regular_status, chibi_status}:
        node_status = "到立绘"
    else:
        node_status = "未开始"
    return {
        "regular_status": regular_status,
        "chibi_status": chibi_status,
        "node_status": node_status,
    }
