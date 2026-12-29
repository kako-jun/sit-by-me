"""回復アイテム（#321）: 再開点の「所持品」→ セーブ JSON、アイテム台帳 → data.md の整合を検査する。"""
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

import yaml
from PIL import Image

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
        expected = {r["アイテムID"]: f"名前: {r['名称']}\n種別: {r['種別']}\n" + (f"価格: {r['価格']}\n" if r["価格"] else "") + f"効果: {r['効果']}\n" for r in ledger_items()}
        self.assertEqual({k: v for k, v in self.blocks.items() if not k.startswith("WREF-") and not k.endswith("_resist_armor")}, expected)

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


class SampleShop(unittest.TestCase):
    """サンプルの買い物場所（#321）: 台帳の価格・位置 → 場所トリガーと [買い物:]。"""

    def sample(self, **row_change):
        records = {i: field_md._load(field_md.EVENTS / f"{i}.yaml") for i in field_md.FIELD_EVENTS}
        table = field_md._table
        rows = [{**table("サンプルMAP")[0], **row_change}]
        with mock.patch.object(field_md, "_table", lambda name: rows if name == "サンプルMAP" else table(name)):
            return field_md.sample_map(records)

    def test_shop_opens_on_a_place_trigger_and_sells_only_priced_items(self):
        sample = self.sample()
        md = field_md.render_sample_field(sample)
        priced = [r["アイテムID"] for r in ledger_items() if r["価格"]]
        self.assertEqual(priced, ["sit_heal_hp_single"])
        self.assertIn(f"[トリガー @{sample['shop']} 半径=48 scene=sample_field_shop]\n", md)
        self.assertIn("[イベント sample_field_shop]\n[買い物: sit_heal_hp_single]\n[/イベント]\n", md)

    def test_blank_position_means_no_shop(self):
        self.assertNotIn("買い物", field_md.render_sample_field(self.sample(買い物の位置="")))

    def test_position_at_the_spawn_or_malformed_fails(self):
        for value in (self.sample()["position"].lstrip("@"), "836"):
            with self.subTest(value=value), self.assertRaises(SystemExit):
                self.sample(買い物の位置=value)

    def test_position_without_any_priced_item_fails(self):
        table = field_md._table
        unpriced = [{**r, "価格": ""} for r in table("アイテム")]
        with mock.patch.object(field_md, "_table", lambda name: unpriced if name == "アイテム" else table(name)):
            with self.assertRaises(SystemExit):
                field_md.sample_map({i: field_md._load(field_md.EVENTS / f"{i}.yaml") for i in field_md.FIELD_EVENTS})

    def test_position_must_be_farther_than_the_radius_from_the_spawn(self):
        x, y = map(int, self.sample()["position"].lstrip("@").split(","))
        with self.assertRaises(SystemExit):
            self.sample(買い物の位置=f"{x},{y - 48}")
        self.assertEqual(self.sample(買い物の位置=f"{x},{y - 49}")["shop"], f"{x},{y - 49}")

    def test_price_must_be_a_positive_integer(self):
        for value in ("0", "-1", "100円", "1.5"):
            with self.subTest(value=value), self.assertRaises(SystemExit):
                field_md._price({"アイテムID": "x", "価格": value})

    def test_several_points_in_the_shop_circle_are_reachable_from_the_spawn(self):
        sample = self.sample()
        x, y = map(int, sample["shop"].split(","))
        spawn = tuple(map(int, sample["position"].lstrip("@").split(",")))
        with Image.open(ROOT / "assets/images" / sample["background"]) as background:
            width, height = background.size
        with Image.open(ROOT / "assets/images" / sample["mask"]) as image:
            mask = image.convert("L").resize((width, height), Image.NEAREST)
        pixels = mask.load()
        seen, queue = {spawn}, [spawn]
        while queue:  # 2px 刻みの塗りつぶし（歩けるのは白）
            cx, cy = queue.pop()
            for nx, ny in ((cx + 2, cy), (cx - 2, cy), (cx, cy + 2), (cx, cy - 2)):
                if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in seen and pixels[nx, ny] >= 128:
                    seen.add((nx, ny))
                    queue.append((nx, ny))
        for point in ((x, y), (x, y + 46), (x - 24, y + 24), (x + 24, y + 24), (x - 40, y), (x + 40, y)):
            with self.subTest(point=point):
                self.assertIn(point, seen)


if __name__ == "__main__":
    unittest.main()
