---
engine: name-name
title: 共通定義
hidden: true
---
<!-- 生成物。台帳が正本。編集しない。 暫定: 数値は台帳 opening_battle の暫定を参照（HP・ATK・DEF・AGI と魔法の効果は仮値）。魔法は台帳 魔法.yaml の MAG-07・MAG-08 だけ。アイテムは台帳 アイテム.yaml（効果の量と価格は仮値。所持個数は再開点の台帳の仮値）。刀は台帳 刀配分案の採用20本（値段は決定 SIT.blade-*。能力値は未決で付けない）。特技は台帳 特技.yaml（成功率・レア率、敵の技の威力と使う順は仮値）。防具は台帳 防具.yaml（値段は決定 SIT.blade-armor-price-same-fixed。属性防御だけで能力値は未決）。召喚獣と魔石は台帳 魔石.yaml・召喚獣.yaml（持ち主は決定 SIT.magicite-story-holders。召喚の対象と効果量は仮値）。サンプル専用・暫定: M101・M104・M148 の HP・ATK・DEF・AGI・EXP・GOLD も仮値（M001 の仮値とは別。HP・AGI は敵ごとの行動回数の差が出る値。数値の正本は #237）。味方 C001〜C004 の経験値表・成長も暫定値（生存者への等分で3〜4戦で Lv2） -->

## data: 共通定義

[人物の形態 目録=field/sit-character-forms.json 素材=characters]
[歩行絵 主人公 人物=C001 形態=elementary]
[操作画像 手=ui/hand-cursor-v1.webp 選択マーク=ui/select-mark-cone-v1.webp]
[通貨名: 円]
[フィールド設定 防具の共有=on]
[メニュー: item, magic, equip, appstore, magicite, job, status, save, config]

[モンスター M001]
名前: 段ボールドラゴン
HP: 9999
ATK: 10
DEF: 0
AGI: 5
サイズ: 2x2
スプライト: enemies/M001.webp
[/モンスター]

[モンスター M101]
名前: ロードローラー
HP: 800
ATK: 14
DEF: 0
AGI: 3
EXP: 12
GOLD: 30
サイズ: 2x1
スプライト: enemies/M101.webp
ぬすむ: sit_heal_hp_single
ぬすむレア: sit_revive_down_single
行動: 条件=常に 順番=sit_earth_damage_single > こうげき
[/モンスター]

[モンスター M104]
名前: 乱暴な自転車
HP: 500
ATK: 10
DEF: 0
AGI: 20
EXP: 8
GOLD: 15
サイズ: 2x1
スプライト: enemies/M104.webp
ぬすむ: sit_heal_hp_single
ぬすむレア: sit_revive_down_single
[/モンスター]

[モンスター M148]
名前: 凍った水たまり
HP: 500
ATK: 8
DEF: 0
AGI: 8
EXP: 10
GOLD: 20
サイズ: 2x1
スプライト: enemies/M148.webp
ぬすむ: sit_heal_hp_single
ぬすむレア: sit_revive_down_single
[/モンスター]

[アイテム sit_heal_hp_single]
名前: ぽーしょん
種別: 回復
価格: 100
効果: heal 50
[/アイテム]

[アイテム sit_heal_full_single]
名前: えりくさー
種別: 回復
効果: heal_full
[/アイテム]

[アイテム sit_revive_down_single]
名前: しらさぎのお
種別: 回復
効果: revive hp=half
[/アイテム]

[特技 sit_steal_enemy_item]
名前: ぬすむ
対象: 相手単体
効果: steal 確率=50 レア率=6
[/特技]

[特技 sit_earth_damage_single]
名前: どろだらけ
対象: 相手単体
効果: damage 20..30 type=earth
[/特技]

[アイテム WREF-001]
名前: 七支刀
種別: 武器
売り物: 刀
持ち主: C004
基準額: 10000
画像: weapons/app-store/shichishito-appstore-v1.webp
[/アイテム]

[アイテム WREF-002]
名前: 金錯銘鉄剣
種別: 武器
売り物: 刀
持ち主: C004
基準額: 10000
画像: weapons/app-store/kinsaku-mei-tetsuken-appstore-v1.webp
[/アイテム]

[アイテム WREF-003]
名前: 銀象嵌銘大刀
種別: 武器
売り物: 刀
持ち主: C004
基準額: 10000
画像: weapons/app-store/ginzougan-mei-tachi-appstore-v1.webp
[/アイテム]

[アイテム WREF-004]
名前: 中平銘鉄刀
種別: 武器
売り物: 刀
持ち主: C004
基準額: 10000
画像: weapons/app-store/chuuhei-mei-tetsutou-appstore-v1.webp
[/アイテム]

[アイテム WREF-005]
名前: 七星剣
種別: 武器
売り物: 刀
持ち主: C004
基準額: 10000
画像: weapons/app-store/shichiseiken-appstore-v1.webp
[/アイテム]

[アイテム WREF-011]
名前: 大典太光世
種別: 武器
売り物: 刀
持ち主: C001
基準額: 10000
画像: weapons/app-store/odenta-mitsuyo-appstore-v1.webp
[/アイテム]

[アイテム WREF-013]
名前: 数珠丸恒次
種別: 武器
売り物: 刀
持ち主: C001
基準額: 10000
画像: weapons/app-store/juzumaru-tsunetsugu-appstore-v1.webp
[/アイテム]

[アイテム WREF-016]
名前: ソハヤノツルキ
種別: 武器
売り物: 刀
持ち主: C001
基準額: 10000
画像: weapons/app-store/sohaya-no-tsurugi-appstore-v1.webp
[/アイテム]

[アイテム WREF-009]
名前: 三日月宗近
種別: 武器
売り物: 刀
持ち主: C001
基準額: 10000
画像: weapons/app-store/mikazuki-munechika-appstore-v1.webp
わざ: sit_steal_enemy_item
[/アイテム]

[アイテム WREF-014]
名前: 鬼丸国綱
種別: 武器
売り物: 刀
持ち主: C001
基準額: 10000
画像: weapons/app-store/onimaru-kunitsuna-appstore-v1.webp
[/アイテム]

[アイテム WREF-017]
名前: へし切長谷部
種別: 武器
売り物: 刀
持ち主: C002
基準額: 10000
画像: weapons/app-store/heshikiri-hasebe-appstore-v1.webp
[/アイテム]

[アイテム WREF-020]
名前: 骨喰藤四郎
種別: 武器
売り物: 刀
持ち主: C002
基準額: 10000
画像: weapons/app-store/honebami-toushirou-appstore-v1.webp
[/アイテム]

[アイテム WREF-018]
名前: 義元左文字
種別: 武器
売り物: 刀
持ち主: C002
基準額: 10000
画像: weapons/app-store/yoshimoto-samonji-appstore-v1.webp
[/アイテム]

[アイテム WREF-019]
名前: 山姥切国広
種別: 武器
売り物: 刀
持ち主: C002
基準額: 10000
画像: weapons/app-store/yamanbagiri-kunihiro-appstore-v1.webp
[/アイテム]

[アイテム WREF-021]
名前: 村正
種別: 武器
売り物: 刀
持ち主: C002
基準額: 10000
画像: weapons/app-store/muramasa-appstore-v1.webp
わざ: sit_steal_enemy_item
[/アイテム]

[アイテム WREF-026]
名前: 長曽祢虎徹
種別: 武器
売り物: 刀
持ち主: C003
基準額: 10000
画像: weapons/app-store/nagasono-kotetsu-appstore-v1.webp
[/アイテム]

[アイテム WREF-029]
名前: 源清麿
種別: 武器
売り物: 刀
持ち主: C003
基準額: 10000
画像: weapons/app-store/minamoto-kiyomaro-appstore-v1.webp
[/アイテム]

[アイテム WREF-028]
名前: 水心子正秀
種別: 武器
売り物: 刀
持ち主: C003
基準額: 10000
画像: weapons/app-store/suishinshi-masahide-appstore-v1.webp
[/アイテム]

[アイテム WREF-030]
名前: 和泉守兼定
種別: 武器
売り物: 刀
持ち主: C003
基準額: 10000
画像: weapons/app-store/izuminokami-kanesada-appstore-v1.webp
[/アイテム]

[アイテム WREF-031]
名前: 加州清光
種別: 武器
売り物: 刀
持ち主: C003
基準額: 10000
画像: weapons/app-store/kashu-kiyomitsu-appstore-v1.webp
[/アイテム]

[アイテム sit_fire_resist_armor]
名前: 赤糸威
種別: 防具
売り物: 防具
価格: 5000
属性: fire
[/アイテム]

[アイテム sit_water_resist_armor]
名前: 紺糸威
種別: 防具
売り物: 防具
価格: 5000
属性: water
[/アイテム]

[アイテム sit_ice_resist_armor]
名前: 白糸威
種別: 防具
売り物: 防具
価格: 5000
属性: ice
[/アイテム]

[アイテム sit_wind_resist_armor]
名前: 萌黄威
種別: 防具
売り物: 防具
価格: 5000
属性: wind
[/アイテム]

[アイテム sit_earth_resist_armor]
名前: 黄櫨匂威
種別: 防具
売り物: 防具
価格: 5000
属性: earth
[/アイテム]

[アイテム sit_thunder_resist_armor]
名前: 紫糸威
種別: 防具
売り物: 防具
価格: 5000
属性: thunder
[/アイテム]

[召喚獣 S004]
名前: 火の召喚獣
属性: fire
画像: summons/S004.webp
対象: 相手全体
効果: damage 200..240 type=fire
[/召喚獣]

[魔石 sit_summon_fire_stone]
名前: 火の召喚獣の魔石
召喚獣id: S004
[/魔石]

[召喚獣 S001]
名前: 日本海の召喚獣
属性: water
画像: summons/S001.webp
対象: 相手全体
効果: damage 200..240 type=water
[/召喚獣]

[魔石 sit_summon_water_stone]
名前: 日本海の召喚獣の魔石
召喚獣id: S001
[/魔石]

[召喚獣 S005]
名前: 土の召喚獣
属性: earth
画像: summons/S005-full.webp
対象: 相手全体
効果: damage 200..240 type=earth
[/召喚獣]

[魔石 sit_summon_earth_stone]
名前: 土の召喚獣の魔石
召喚獣id: S005
[/魔石]

[召喚獣 S003]
名前: 内灘の風の召喚獣
属性: wind
画像: summons/S003.webp
対象: 相手全体
効果: damage 200..240 type=wind
[/召喚獣]

[魔石 sit_summon_wind_stone]
名前: 内灘の風の召喚獣の魔石
召喚獣id: S003
[/魔石]

[呪文 MAG-07]
名前: おにぱんち
MP: 0
対象: 敵単体
効果: damage 40..60
[/呪文]

[呪文 MAG-08]
名前: いたいのいたいのとんでいけ
MP: 0
対象: 味方単体
効果: heal 40..60
[/呪文]

[パーティ C001]
名前: オットン
HP: 100
MP: 0
ATK: 20
DEF: 5
AGI: 10
習得: Lv1 MAG-07
習得: Lv1 MAG-08
経験値表: 8, 20, 40, 80
成長: hp+10, atk+2, def+1, agi+1
人物: C001
形態: elementary
魔石: sit_summon_fire_stone
[/パーティ]

[パーティ C002]
名前: ナム
HP: 100
MP: 0
ATK: 20
DEF: 5
AGI: 10
習得: Lv1 MAG-07
習得: Lv1 MAG-08
経験値表: 8, 20, 40, 80
成長: hp+10, atk+2, def+1, agi+1
人物: C002
形態: elementary
魔石: sit_summon_water_stone
[/パーティ]

[パーティ C003]
名前: シャー
HP: 100
MP: 0
ATK: 20
DEF: 5
AGI: 10
習得: Lv1 MAG-07
習得: Lv1 MAG-08
経験値表: 8, 20, 40, 80
成長: hp+10, atk+2, def+1, agi+1
人物: C003
形態: elementary
魔石: sit_summon_earth_stone
[/パーティ]

[パーティ C004]
名前: ペー子
HP: 100
MP: 0
ATK: 20
DEF: 5
AGI: 10
習得: Lv1 MAG-07
習得: Lv1 MAG-08
経験値表: 8, 20, 40, 80
成長: hp+10, atk+2, def+1, agi+1
人物: C004
形態: elementary
魔石: sit_summon_wind_stone
[/パーティ]
