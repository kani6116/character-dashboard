from pathlib import Path


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def project_paths() -> dict[str, Path]:
    root = project_root()
    config_dir = root / "config"
    return {
        "root": root,
        "config": config_dir,
        "milestones": config_dir / "milestones.json",
        "role_aliases": config_dir / "role_aliases.json",
        "form_aliases": config_dir / "form_aliases.json",
        "stage_aliases": config_dir / "stage_aliases.json",
        "manual_overrides": config_dir / "manual_overrides.json",
    }
