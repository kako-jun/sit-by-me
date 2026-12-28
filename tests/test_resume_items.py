"""回復アイテム（#321）: 再開点の「所持品」→ セーブ JSON、アイテム台帳 → data.md の整合を検査する。"""
import json
import re
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import field_md  # noqa: E402
import resume_saves  # noqa: E402

ITEMS = {"potion", "elixir"}
RECORD = {"再開点ID": "r1", "名称": "試験", "場面ID": "s1", "位置": "1,2", "向き": "down", "パーティ": "C001", "戦闘": ""}


def ledger_items():
    return yaml.safe_load((ROOT / "docs/ledger/アイテム.yaml").read_text(encoding="utf-8"))


def inventory(text):
    return resume_saves._inventory({**RECORD, "所持品": text}, ITEMS)


class InventoryParse(unittest.TestCase):
    def assert_rejected(self, text, reason):
        with self.assertRaises(SystemExit) as cm:
            inventory(text)
        self.assertIn(reason, str(cm.exception))

    def test_missing_column_means_no_items(self):
        self.assertEqual(resume_saves._inventory(dict(RECORD), ITEMS), {})

    def test_blank_means_no_items(self):
        self.assertEqual(inventory(""), {})

    def test_multiple_items(self):
        self.assertEqual(inventory("potion=5;elixir=12"), {"potion": 5, "elixir": 12})

    def test_trailing_separator_and_surrounding_spaces_are_allowed(self):
        self.assertEqual(inventory(" potion=5 ; elixir=1 ;"), {"potion": 5, "elixir": 1})

    def test_unknown_id_is_rejected(self):
        self.assert_rejected("potion=1;ether=1", "アイテム台帳にありません")

    def test_duplicate_id_is_rejected(self):
        self.assert_rejected("potion=1;potion=2", "重複")

    def test_count_must_be_positive_ascii_integer(self):
        for count in ("0", "-1", "1.5", "１", "01", "", "x"):
            with self.subTest(count=count):
                self.assert_rejected(f"potion={count}", "ID=個数")

    def test_other_separators_are_rejected(self):
        for text in ("potion=1,elixir=1", "potion=1；elixir=1", "potion:1", "potion"):
            with self.subTest(text=text):
                self.assert_rejected(text, "ID=個数")

    def test_save_carries_inventory(self):
        record = {**RECORD, "所持品": "potion=3"}
        save = resume_saves.save_of(record, {"C001"}, set(), {"s1"}, ITEMS, {})
        self.assertEqual(save["rpg"]["items"], {"potion": 3})


class GeneratedItems(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs = {relative: data.decode("utf-8") for _, _, relative, _, data in field_md.outputs()}
        cls.blocks = dict(re.findall(r"^\[アイテム (\S+)\]\n(.*?)^\[/アイテム\]$", cls.outputs["play/ja/data.md"], re.M | re.S))

    def test_every_ledger_item_is_declared_in_data_md(self):
        expected = {r["アイテムID"]: f"名前: {r['名称']}\n種別: {r['種別']}\n効果: {r['効果']}\n" for r in ledger_items()}
        self.assertEqual({k: v for k, v in self.blocks.items() if not k.startswith("WREF-")}, expected)

    def test_every_saved_item_id_is_declared_in_data_md(self):
        saves = {p: t for p, t in self.outputs.items() if p.startswith("play/saves/")}
        self.assertTrue(saves)
        for path, text in saves.items():
            with self.subTest(path=path):
                self.assertLessEqual(set(json.loads(text)["rpg"]["items"]), set(self.blocks))

    def test_effects_are_name_name_effect_dsl(self):
        # name-name の効果 DSL（frontend/src/game/spellDsl.ts）。hp= の誤記は黙って全回復になるので厳しく見る
        form = re.compile(r"heal [1-9][0-9]*(\.\.[1-9][0-9]*)?|heal_full|revive( hp=(full|half))?")
        for row in ledger_items():
            with self.subTest(item=row["アイテムID"]):
                self.assertRegex(row["効果"], rf"\A(?:{form.pattern})\Z")


if __name__ == "__main__":
    unittest.main()
