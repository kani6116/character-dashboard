from role_milestone_sheet.paths import project_paths


def test_project_paths_point_to_expected_config_files():
    paths = project_paths()
    assert paths["milestones"].name == "milestones.json"
    assert paths["role_aliases"].name == "role_aliases.json"
    assert paths["manual_overrides"].name == "manual_overrides.json"
