from role_milestone_sheet.base_client import cli_command, parse_record_list


def test_parse_record_list_maps_fields_to_row_dicts():
    payload = {
        "data": {
            "fields": ["任务描述", "预计完成日期", "进展"],
            "data": [
                ["1003 渣男 Q版动画", "2026-04-18 00:00:00", ["已完成"]]
            ],
            "has_more": False,
        }
    }
    rows = parse_record_list(payload)
    assert rows == [
        {
            "任务描述": "1003 渣男 Q版动画",
            "预计完成日期": "2026-04-18 00:00:00",
            "进展": ["已完成"],
        }
    ]


def test_cli_command_uses_windows_cmd_wrapper():
    assert cli_command().endswith("lark-cli.cmd")
