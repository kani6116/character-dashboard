# Verification Notes

- Dry-run command:
  - `$env:PYTHONPATH='E:\角色进度\src'; python E:\角色进度\src\role_milestone_sheet\main.py`
- Result:
  - Main pipeline runs successfully against the live Base
  - Current `unclassified_count` is `7`

- Unclassified tasks:
  - `反馈修改`
  - `1019 矮巨人 立绘修改`
  - `1020 幽灵 立绘修改`
  - `1021精灵 立绘修改`
  - `1019 矮巨人 Q动画`
  - `1020 幽灵 Q动画`
  - `1021 精灵 Q动画`

- Missing role keywords:
  - `1019 -> 矮巨人`
  - `1020 -> 幽灵`
  - `1021 -> 精灵`

- Missing or noisy stage keywords:
  - `立绘修改` currently matches no dedicated stage and may need to map to `立绘`
  - `Q动画` currently matches `动画`, but the related rows still fail because the roles are unmapped
  - `反馈修改` looks like a non-character task and should probably stay excluded

- Manual override gaps still likely:
  - Current baseline only encodes Q版动画完成 and a small subset of正比特殊动作 facts
  - The known `立绘已完成` baseline for `1003、1004、1005、1006、1007、1008、1009、1011、1012、1013、1014` has not yet been added as manual override rows
  - All `立绘动画未开始` is currently implicit, not explicitly encoded
