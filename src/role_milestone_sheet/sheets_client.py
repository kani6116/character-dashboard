def summary_range(row_count: int) -> str:
    return f"A1:K{row_count}"


def cumulative_start_row(block_index: int, block_size: int) -> int:
    return 1 + block_index * (block_size + 2)
