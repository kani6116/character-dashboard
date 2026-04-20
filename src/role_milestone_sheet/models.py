from dataclasses import dataclass


@dataclass(frozen=True)
class NormalizedTask:
    role_id: str | None
    role_name: str | None
    form: str
    stage: str | None
    task_name: str
    due_date: str | None
    done_date: str | None
    status: str | None
