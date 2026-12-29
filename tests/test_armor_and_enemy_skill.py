"""防具と敵の技（#321）: 台帳 防具.yaml・特技.yaml → data.md の売り物と敵の行動を検査する。"""
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import field_md  # noqa: E402

DECIDED = {"赤糸威": "fire", "紺糸威": "water", "白糸威": "ice", "萌黄威": "wind", "黄櫨匂威": "earth", "紫糸威": "thunder"}


class Generated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = next(d.decode("utf-8") for _, _, p, _, d in field_md.outputs() if p == "play/ja/data.md")

    def test_six_shared_armors_without_undecided_stats(self):
        blocks = re.findall(r"^\[アイテム \S+\]\n(.*?)^\[/アイテム\]$", self.data, re.M | re.S)
        armors = [dict(line.split(": ", 1) for line in b.splitlines()) for b in blocks if "売り物: 防具" in b]
        self.assertEqual({a["名前"]: a["属性"] for a in armors}, DECIDED)
        for armor in armors:
            self.assertEqual(set(armor), {"名前", "種別", "売り物", "価格", "属性"})
            self.assertEqual((armor["種別"], armor["価格"]), ("防具", "5000"))

    def test_armor_is_shared(self):
        self.assertEqual(self.data.count("[フィールド設定 防具の共有=on]"), 1)

    def test_only_the_road_roller_uses_the_mud_skill(self):
        self.assertIn("[特技 sit_earth_damage_single]\n名前: どろだらけ\n対象: 相手単体\n効果: damage 20..30 type=earth\n[/特技]", self.data)
        monsters = dict(re.findall(r"^\[モンスター (\S+)\]\n(.*?)^\[/モンスター\]$", self.data, re.M | re.S))
        self.assertIn("行動: 条件=常に 順番=sit_earth_damage_single > こうげき\n", monsters["M101"])
        self.assertEqual([m for m, b in monsters.items() if "行動:" in b], ["M101"])


class LedgerErrors(unittest.TestCase):
    def assert_fails(self, table_name, call, reason, **change):
        table = field_md._table
        rows = [dict(r) for r in table(table_name)]
        rows[-1].update(change)
        with mock.patch.object(field_md, "_table", lambda name: rows if name == table_name else table(name)):
            with self.assertRaises(SystemExit) as cm:
                call()
        self.assertIn(reason, str(cm.exception))

    def test_armor_needs_source_element_and_price(self):
        self.assert_fails("防具", field_md._armor_lines, "出典URL", 出典URL="")
        self.assert_fails("防具", field_md._armor_lines, "属性", 属性="光")
        self.assert_fails("防具", field_md._armor_lines, "価格", 価格="")

    def test_enemy_skill_needs_a_known_enemy(self):
        self.assert_fails("特技", field_md._enemy_skills, "敵台帳にありません", 使う敵="M999")


if __name__ == "__main__":
    unittest.main()
