"""因縁の召喚獣の魔石（#321）: 台帳 魔石.yaml → data.md の召喚獣・魔石・初期装備、再開点のセーブを検査する。"""
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import field_md  # noqa: E402

HOLDERS = {"C001": ("S004", "fire"), "C002": ("S001", "water"), "C003": ("S005", "earth"), "C004": ("S003", "wind")}


def blocks(data, kind):
    return dict(re.findall(rf"^\[{kind} (\S+)\]\n(.*?)^\[/{kind}\]$", data, re.M | re.S))


class GeneratedMagicite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs = {relative: data.decode("utf-8") for _, _, relative, _, data in field_md.outputs()}
        data = cls.outputs["play/ja/data.md"]
        cls.beasts, cls.stones, cls.party = blocks(data, "召喚獣"), blocks(data, "魔石"), blocks(data, "パーティ")

    def stone_of(self, cid):
        return re.search(r"^魔石: (\S+)$", self.party[cid], re.M)[1]

    def test_each_person_starts_with_the_decided_beast(self):
        for cid, (beast, element) in HOLDERS.items():
            with self.subTest(cid=cid):
                self.assertIn(f"召喚獣id: {beast}\n", self.stones[self.stone_of(cid)])
                self.assertIn(f"属性: {element}\n", self.beasts[beast])
                self.assertIn(f"type={element}\n", self.beasts[beast])
        self.assertEqual(len({self.stone_of(c) for c in HOLDERS}), 4)

    def test_transforming_beasts_use_the_first_form_and_images_exist(self):
        images = {b: re.search(r"^画像: (\S+)$", v, re.M)[1] for b, v in self.beasts.items()}
        self.assertEqual(images, {"S001": "summons/S001-core.webp", "S003": "summons/S003.webp",
                                  "S004": "summons/S004.webp", "S005": "summons/S005-city.webp"})
        for path in images.values():
            self.assertTrue((ROOT / "assets/images" / path).is_file(), path)

    def test_undecided_values_are_not_written(self):
        for block in [*self.stones.values(), *self.beasts.values()]:
            for key in ("消費MP", "装備時", "成長", "装備可", "効果音", "想像"):
                self.assertNotIn(f"{key}:", block)

    def test_every_resume_save_equips_the_stone_of_each_member(self):
        saves = {p: json.loads(t)["rpg"] for p, t in self.outputs.items() if p.startswith("play/saves/")}
        self.assertTrue(saves)
        for path, rpg in saves.items():
            for member in rpg["party"]:
                with self.subTest(path=path, member=member["id"]):
                    worn = [i for i in rpg["equipment"][member["id"]] if i in self.stones]
                    self.assertEqual(worn, [self.stone_of(member["id"])])


class LedgerErrors(unittest.TestCase):
    def assert_fails(self, reason, **change):
        table = field_md._table
        rows = [dict(r) for r in table("魔石")]
        rows[1].update(change)
        with mock.patch.object(field_md, "_table", lambda name: rows if name == "魔石" else table(name)):
            with self.assertRaises(SystemExit) as cm:
                field_md.magicites()
        self.assertIn(reason, str(cm.exception))

    def test_one_stone_per_person_and_no_shared_beast(self):
        self.assert_fails("重複", 人物ID="C001")
        self.assert_fails("重複", 召喚獣ID="S004")
        self.assert_fails("重複", 魔石ID="sit_summon_fire_stone")

    def test_image_must_be_the_adopted_one_of_that_beast(self):
        self.assert_fails("画像状態", 戦闘の絵="assets/images/summons/S004.webp")

    def test_unknown_person_or_beast_fails(self):
        self.assert_fails("台帳にありません", 人物ID="C999")
        self.assert_fails("台帳にありません", 召喚獣ID="S999")

    def test_missing_image_file_fails(self):
        table = field_md._table
        stones = [dict(r) for r in table("魔石")]
        missing = "assets/images/summons/no-such.webp"
        stones[1]["戦闘の絵"] = missing
        beasts = [dict(r) for r in table("召喚獣")]
        for beast in beasts:
            if beast["召喚獣ID"] == stones[1]["召喚獣ID"]:
                beast["画像状態"] += f" `{missing}`"
        changed = {"魔石": stones, "召喚獣": beasts}
        with mock.patch.object(field_md, "_table", lambda name: changed.get(name) or table(name)):
            with self.assertRaises(SystemExit) as cm:
                field_md.magicites()
        self.assertIn("実在しません", str(cm.exception))

    def test_effect_element_must_match_the_beast(self):
        self.assert_fails("属性", 効果="damage 200..240 type=fire")


if __name__ == "__main__":
    unittest.main()
