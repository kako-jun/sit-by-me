"""刀と ぬすむ（#321）: 台帳 → data.md の売り物・特技・ぬすむ枠、再開点の「刀」→ セーブ JSON を検査する。"""
import contextlib
import copy
import io
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import field_md  # noqa: E402
import resume_saves  # noqa: E402
import verify_content_ledger  # noqa: E402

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
                      {"刀": "C001"}, {"刀": "C001="}, {"刀": "C001=WREF-999"}, {"所持金": "-1"},
                      {"所持金": "007"}, {"所持金": "１００"}, {"所持金": "1.5"}):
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

    def test_every_resume_save_carries_the_two_blades_and_money(self):
        saves = {p: json.loads(t)["rpg"] for p, t in self.outputs.items() if p.startswith("play/saves/")}
        self.assertEqual(len(saves), 6)
        held = {"C001": "WREF-009", "C002": "WREF-021"}
        owned = {o: [b] for o, b in held.items()}
        # equipment には魔石も並ぶ（test_magicite.py で検査する）。ここは刀だけを見る
        def blades_of(rpg):
            return {o: [i for i in v if i.startswith("WREF-")] for o, v in rpg["equipment"].items() if v[0].startswith("WREF-")}

        for path, rpg in saves.items():
            with self.subTest(path=path):
                self.assertEqual(blades_of(rpg), owned)
                self.assertEqual(rpg["gear"], {"owned": owned, "blade": held})
                self.assertEqual(rpg["gold"], 50000)
                for owner, blade in held.items():
                    self.assertIn(f"持ち主: {owner}\n", self.items[blade])


def patched_tables(name, change):
    """field_md._table の表 name だけを change(rows) で書き換えた形にする。"""
    real = field_md._table

    def table(wanted):
        rows = real(wanted)
        if wanted == name:
            rows = copy.deepcopy(rows)
            change(rows)
        return rows

    return mock.patch.object(field_md, "_table", table)


class StealLines(unittest.TestCase):
    def test_undecided_and_blank_slots_are_omitted(self):
        for row in (None, {}, {"ぬすむ通常": "未定", "ぬすむレア": ""}):
            with self.subTest(row=row):
                self.assertEqual(field_md._steal_lines("M1", row, {"a"}), [])

    def test_item_missing_from_the_ledger_fails(self):
        for column in ("ぬすむ通常", "ぬすむレア"):
            with self.subTest(column=column), self.assertRaisesRegex(SystemExit, "アイテム台帳にありません"):
                field_md._steal_lines("M1", {column: "b"}, {"a"})


class SkillAndBladeLedger(unittest.TestCase):
    def assert_fails(self, table, change, reason):
        with patched_tables(table, change), self.assertRaisesRegex(SystemExit, reason):
            field_md._skill_and_blade_lines()

    def test_unadopted_blade_is_not_sold(self):
        with patched_tables("刀配分案", lambda rows: rows[0].update(状態="案")):
            lines = field_md._skill_and_blade_lines()
        self.assertNotIn("[アイテム WREF-001]", lines)
        self.assertIn("[アイテム WREF-002]", lines)

    def test_unknown_skill_fails(self):
        self.assert_fails("刀能力配分案", lambda rows: rows[8].update(特技ID="sit_none"), "特技台帳にありません")

    def test_missing_image_asset_fails(self):
        self.assert_fails("刀配分案", lambda rows: rows[0].update(一覧画像素材ID="A-0"), "派生画像がありません")

    def test_image_of_another_person_fails(self):
        def change(rows):
            rows[0]["一覧画像素材ID"] = next(r for r in rows if r["人物ID"] != rows[0]["人物ID"])["一覧画像素材ID"]

        self.assert_fails("刀配分案", change, "所有者")

    def test_each_blade_uses_the_image_of_its_own_name(self):
        slugs = {
            "001": "shichishito", "002": "kinsaku-mei-tetsuken", "003": "ginzougan-mei-tachi", "004": "chuuhei-mei-tetsutou",
            "005": "shichiseiken", "009": "mikazuki-munechika", "011": "odenta-mitsuyo", "013": "juzumaru-tsunetsugu",
            "014": "onimaru-kunitsuna", "016": "sohaya-no-tsurugi", "017": "heshikiri-hasebe", "018": "yoshimoto-samonji",
            "019": "yamanbagiri-kunihiro", "020": "honebami-toushirou", "021": "muramasa", "026": "nagasono-kotetsu",
            "028": "suishinshi-masahide", "029": "minamoto-kiyomaro", "030": "izuminokami-kanesada", "031": "kashu-kiyomitsu",
        }
        assets = {r["素材ID"]: r for r in field_md._table("素材")}
        rows = field_md._table("刀配分案")
        self.assertEqual(len(rows), len(slugs))
        for row in rows:
            asset = assets[row["一覧画像素材ID"]]
            slug = slugs[row["刀候補ID"].removeprefix("WREF-")]
            with self.subTest(blade=row["刀候補ID"]):
                self.assertEqual(asset["所有者ID"], row["人物ID"])
                self.assertEqual(Path(asset["パス"]).name, f"{slug}-appstore-v1.webp")

    def test_base_price_comes_from_the_decision(self):
        self.assertEqual(field_md._blade_base_price(), 10000)
        with mock.patch.object(field_md, "BLADE_PRICE_DECISION", "SIT.none"), self.assertRaisesRegex(SystemExit, "読めません"):
            field_md._blade_base_price()


class ContentLedgerSkillBranch(unittest.TestCase):
    def check_with(self, **changes):
        real = verify_content_ledger.rows

        def rows(name):
            found = real(name)
            if name == "刀能力配分案":
                found = copy.deepcopy(found)
                next(r for r in found if r["配分ID"] == "BA-009").update(changes)
            return found

        with mock.patch.object(verify_content_ledger, "rows", rows), contextlib.redirect_stdout(io.StringIO()):
            verify_content_ledger.check()

    def test_adopted_row_with_a_known_skill_passes(self):
        self.check_with()

    def test_unknown_skill_or_unadopted_row_fails(self):
        for changes in ({"特技ID": "sit_none"}, {"状態": "案"}):
            with self.subTest(changes=changes), self.assertRaises(AssertionError):
                self.check_with(**changes)


if __name__ == "__main__":
    unittest.main()
