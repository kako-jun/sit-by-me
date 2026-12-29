<!-- 生成物。台帳が正本。編集しない。 暫定: 各台帳の「暫定」列を参照 -->
# play/（name-name の /play が読む md）

**生成物。台帳が正本。編集しない。** `uv run python3 scripts/build_ledger.py build` で作り直す。
name-name の worker が `scriptsDirs.ja=play/ja` として `play/ja/` 直下とサブディレクトリ1段（`events/`）の md を読む。
暫定の項目と理由は各台帳の「暫定」列が正本（ここには複製しない）。台帳の状態は blocked のまま。

| 生成ファイル | 正本 |
|---|---|
| [script.md](ja/script.md)（入口） | 台帳 docs/ledger/イベント/opening_battle.yaml の出現位置 |
| [data.md](ja/data.md) | 敵.yaml・人物.yaml・アイテム.yaml・特技.yaml・刀配分案.yaml・防具.yaml・敵戦利品.yaml・魔石.yaml・召喚獣.yaml・イベント台帳の敵（数値は opening_battle の暫定列を参照） |
| [events/opening_battle.md](ja/events/opening_battle.md) | [opening_battle.yaml](../docs/ledger/イベント/opening_battle.yaml) |
| [events/evacuation_after_play.md](ja/events/evacuation_after_play.md) | [evacuation_after_play.yaml](../docs/ledger/イベント/evacuation_after_play.yaml) |
| [events/play_cancelled_promise.md](ja/events/play_cancelled_promise.md) | [play_cancelled_promise.yaml](../docs/ledger/イベント/play_cancelled_promise.yaml) |
| [events/sample_field.md](ja/events/sample_field.md)（サンプル専用・暫定。歩ける場面・エンカウント） | [サンプルMAP.yaml](../docs/ledger/サンプルMAP.yaml)（[docs/demo/README.md](../docs/demo/README.md)） |

## 途中の場面から始める（デモ・確認の手順）

オープニングを毎回通らない。**下の URL を開くだけで、その再開点から始まる**（`/play/sit-by-me?save=<再開点ID>`。name-name Issue #1265）。
公開ブランチ（main）の `play/saves/`（台帳 `docs/ledger/再開点/` から生成）を読む。URL を開いて再開点を読むときは、端末のセーブ（localStorage）を使わない（始めたあとにメニューの「セーブ」をすれば、ふだんどおり端末に残る）。

| 再開点（開く URL） | 内容 | セーブ JSON |
|---|---|---|
| [opening_battle_fight](https://name-name.llll-ll.com/play/sit-by-me?save=opening_battle_fight) | お遊戯会の劇戦闘の最中 | [opening_battle_fight.save.json](saves/opening_battle_fight.save.json) |
| [opening_battle_start](https://name-name.llll-ll.com/play/sit-by-me?save=opening_battle_start) | お遊戯会の劇戦闘の開始から | [opening_battle_start.save.json](saves/opening_battle_start.save.json) |
| [play_cancelled_promise_start](https://name-name.llll-ll.com/play/sit-by-me?save=play_cancelled_promise_start) | 劇の中止後の約束の会話から | [play_cancelled_promise_start.save.json](saves/play_cancelled_promise_start.save.json) |
| [playground_walk](https://name-name.llll-ll.com/play/sit-by-me?save=playground_walk) | 運動場（劇の中止後の場面）を歩く | [playground_walk.save.json](saves/playground_walk.save.json) |
| [playroom_walk](https://name-name.llll-ll.com/play/sit-by-me?save=playroom_walk) | 遊戯室（お遊戯会の場面）を歩く | [playroom_walk.save.json](saves/playroom_walk.save.json) |
| [sample_field_walk](https://name-name.llll-ll.com/play/sit-by-me?save=sample_field_walk) | 時の最果てを歩く | [sample_field_walk.save.json](saves/sample_field_walk.save.json) |

セーブからの再開直後は、既定では場面開始のトリガーを起こさない。`*_start` の再開点は `field.fireAuto: true`（name-name Issue #1155）で、その場面のイベント（劇戦闘・約束の会話）を再開直後に起こす。

見た目の決定の一覧と、画面を見せてよい状態のチェックリスト: [demo-look-list.md](../docs/production/demo-look-list.md)

人物の形態の目録（歩行絵・戦闘ポーズの一覧）: `assets/field/sit-character-forms.json`（素材のファイル名から生成）。

