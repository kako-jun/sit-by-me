"""刀と ぬすむ（#321）: 台帳 → data.md の売り物・特技・ぬすむ枠、再開点の「刀」→ セーブ JSON を検査する。"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import field_md  # noqa: E402
import resume_saves  # noqa: E402

RECORD = {"再開点ID": "r1", "名称": "試験", "場面ID": "s1", "位置": "1,2", "向き": "down", "パーティ": "C001,C002", "戦闘": ""}
BLADES = {"WREF-009": "C001", "WREF-021": "C002"}


def save(**extra):
    return resume_saves.save_of({**RECORD, **extra}, {"C001", "C002"}, set(), {"s1"}, set(), BLADES)["rpg"]


class ResumeBlades(unittest.TestCase):
    def test_blade_is_owned_and_equipped(self):
        rpg = save(刀="C001=WREF-009;C002=WREF-021", 所持金="50000")
        self.assertEqual(rpg["equipment"], {"C001": ["WREF-009"], "C002": ["WREF-021"]})
        self.assertEqual(rpg["gear"], {"owned": rpg["equipment"], "blade": {"C001": "WREF-009", "C002": "WREF-021"}})
        self.assertEqual(rpg["gold"], 50000)

    def test_without_columns_there_is_no_gear(self):
        rpg = save()
        self.assertEqual((rpg["equipment"], rpg["gold"]), ({}, 0))
        self.assertNotIn("gear", rpg)

    def test_wrong_owner_unknown_person_duplicate_and_bad_gold_fail(self):
        for extra in ({"刀": "C001=WREF-021"}, {"刀": "C003=WREF-009"}, {"刀": "C001=WREF-009;C001=WREF-009"},
                      {"刀": "C001"}, {"所持金": "-1"}):
            with self.subTest(extra=extra), self.assertRaises(SystemExit):
                save(**extra)


class GeneratedBlades(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs = {relative: data.decode("utf-8") for _, _, relative, _, data in field_md.outputs()}
        data = cls.outputs["play/ja/data.md"]
        cls.items = dict(re.findall(r"^\[アイテム (\S+)\]\n(.*?)^\[/アイテム\]$", data, re.M | re.S))
        cls.monsters = dict(re.findall(r"^\[モンスター (\S+)\]\n(.*?)^\[/モンスター\]$", data, re.M | re.S))
        cls.data = data

    def test_twenty_blades_five_per_person_at_the_decided_price(self):
        blades = {k: v for k, v in self.items.items() if "売り物: 刀\n" in v}
        self.assertEqual(len(blades), 20)
        for cid in field_md.PARTY:
            self.assertEqual(sum(f"持ち主: {cid}\n" in v for v in blades.values()), 5)
        for block in blades.values():
            self.assertIn("基準額: 10000\n", block)
            self.assertNotIn("装備時:", block)

    def test_only_the_two_decided_blades_carry_steal(self):
        self.assertEqual({k for k, v in self.items.items() if "わざ: sit_steal_enemy_item\n" in v}, {"WREF-009", "WREF-021"})
        self.assertIn("[特技 sit_steal_enemy_item]\n名前: ぬすむ\n対象: 相手単体\n効果: steal 確率=50 レア率=6\n[/特技]", self.data)

    def test_demo_enemies_have_steal_slots(self):
        for mid in ("M101", "M104", "M148"):
            self.assertIn("ぬすむ: sit_heal_hp_single\nぬすむレア: sit_revive_down_single\n", self.monsters[mid])
        self.assertNotIn("ぬすむ", self.monsters["M001"])

    def test_saved_equipment_is_declared_and_owned_by_the_wearer(self):
        for path, text in self.outputs.items():
            if not path.startswith("play/saves/"):
                continue
            for owner, ids in json.loads(text)["rpg"]["equipment"].items():
                for ident in ids:
                    self.assertIn(f"持ち主: {owner}\n", self.items[ident], path)


if __name__ == "__main__":
    unittest.main()
