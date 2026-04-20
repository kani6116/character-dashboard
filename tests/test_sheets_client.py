from role_milestone_sheet.sheets_client import summary_range


def test_summary_range_points_to_expected_header_block():
    assert summary_range(8) == "A1:K8"
