---
engine: name-name
title: 時の最果て
hidden: true
---
<!-- 生成物。台帳が正本。編集しない。 暫定: サンプル専用・暫定。台帳 サンプルMAP.yaml（SMP-01 専用の採用済み画像・マスク。本編の MAP は借りない）。エンカウントの率・群・敵の数値は仮（数値の正本は #237）。出現位置は再開点 sample_field_walk の位置 -->

## sample_field: 時の最果て

[フィールドマップ 背景=fields/reference/sample-field-smp01-adopted.webp マスク=fields/masks/SMP-01-mask.webp 前面=fields/foreground/SMP-01-foreground.webp 戦闘背景=fields/play/bg013.webp]
[エンカウント率: 1/8]
[エンカウント群: M101, M104, M148, M104+M148]
[プレイヤー @836,650]
[トリガー @836,220 半径=48 scene=sample_field_shop]

[イベント sample_field_shop]
[買い物: sit_heal_hp_single]
[/イベント]
