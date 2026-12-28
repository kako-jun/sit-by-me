#!/usr/bin/env python3
"""再開点の台帳（docs/ledger/再開点/*.yaml）から、name-name の `?save=<再開点ID>`（または `?resume=`）で読むセーブ JSON を生成する（#250）。

正本は台帳。play/saves/*.save.json は派生物で、手で編集しない。決定的（時刻・環境に依らない）。
field_md.py の出力一覧に含まれ、build_ledger.py の build / check で登録・検査される。
セーブの形式の正本は name-name の frontend/src/game/rpgSave.ts（RpgSaveState）。
中身は実在するものだけ: 味方は台帳 人物.yaml の C001〜C004、敵は 敵.yaml の ID、所持品は アイテム.yaml の ID、刀は 刀配分案.yaml の採用の刀。
魔石の持ち主は決定 SIT.magicite-story-holders（台帳 魔石.yaml）。
デモで最初から装備させるのは実装側の仮置き（決定ではない）: 持ち主がパーティに居ればセーブで装備する（再開点には書かない）。
所持品は再開点の「所持品」列（`ID=個数` を ; で区切る。空欄・列なしは何も持たない）。
刀は「刀」列（`人物ID=刀候補ID` を ; で区切る。持って装備する。空欄・列なしは刀なし）。所持金は「所持金」列（空欄・列なしは 0）。
"""
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "docs/ledger/再開点"
SAVED_AT = "2026-01-01T00:00:00.000Z"  # 固定（決定的出力のため。実際の保存時刻ではない）
PROVISIONAL = {"party_hp": 100, "monster_hp": 9999, "gold": 0}  # data.md の仮値と同じ
FACINGS = ("up", "down", "left", "right", "upLeft", "upRight", "downLeft", "downRight")
FIRE_AUTO = "場面開始を起こす"  # 再開直後の許容値（空欄=起こさない）。セーブの field.fireAuto（name-name Issue #1155）
ID_RE = re.compile(r"[a-z0-9_]+\Z")


def _load(path):
    r = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(r, dict) or r.get("再開点ID") != path.stem or not ID_RE.fullmatch(path.stem):
        raise SystemExit(f"{path.name}: 再開点IDとファイル名が一致しません")
    return r


def _inventory(record, items):
    """「所持品」列（`ID=個数;…`）→ {ID: 個数}。台帳に無い品・重複・1 未満や数字でない個数は FAIL。"""
    ident = record["再開点ID"]
    inventory = {}
    for part in str(record.get("所持品") or "").split(";"):
        if not part.strip():
            continue
        m = re.fullmatch(r"\s*([a-z0-9_]+)=([1-9][0-9]*)\s*", part)
        if not m:
            raise SystemExit(f"{ident}: 所持品 は ID=個数（1 以上）を ; で区切る: {part!r}")
        if m[1] not in items:
            raise SystemExit(f"{ident}: 所持品 {m[1]} がアイテム台帳にありません")
        if m[1] in inventory:
            raise SystemExit(f"{ident}: 所持品 {m[1]} が重複しています")
        inventory[m[1]] = int(m[2])
    return inventory


def _blades(record, party, blades):
    """「刀」列（`人物ID=刀候補ID;…`）→ {人物ID: 刀候補ID}。パーティ外・持ち主違い・重複は FAIL。"""
    ident = record["再開点ID"]
    held = {}
    for part in str(record.get("刀") or "").split(";"):
        if not part.strip():
            continue
        owner, _, blade = part.strip().partition("=")
        if owner not in party:
            raise SystemExit(f"{ident}: 刀 の人物 {owner} がパーティに居ません")
        if blades.get(blade) != owner:
            raise SystemExit(f"{ident}: 刀 {blade} は {owner} の採用の刀ではありません")
        if owner in held:
            raise SystemExit(f"{ident}: 刀 の人物 {owner} が重複しています")
        held[owner] = blade
    return held


def _gold(record):
    text = str(record.get("所持金") or "")
    if text and not re.fullmatch(r"0|[1-9][0-9]*", text):
        raise SystemExit(f"{record['再開点ID']}: 所持金 は 0 以上の整数: {text!r}")
    return int(text) if text else PROVISIONAL["gold"]


def save_of(record, people, enemies, scenes, items, blades, stones=None):
    """再開点 1 件 → SaveSlotData（dict）。台帳に無い人物・敵・場面は FAIL。"""
    ident = record["再開点ID"]
    if str(record["場面ID"]) not in scenes:
        raise SystemExit(f"{ident}: 場面ID {record['場面ID']} が play/ の場面にありません")
    m = re.fullmatch(r"(\d+),(\d+)", str(record["位置"]))
    if not m:
        raise SystemExit(f"{ident}: 位置は x,y の形で書く")
    if record["向き"] not in FACINGS:
        raise SystemExit(f"{ident}: 向き は {FACINGS} のどれか: {record['向き']!r}")
    party = [c.strip() for c in str(record["パーティ"]).split(",") if c.strip()]
    for cid in party:
        if cid not in people:
            raise SystemExit(f"{ident}: パーティ {cid} が人物台帳にありません")
    mons = [c.strip() for c in str(record.get("戦闘") or "").split(",") if c.strip()]
    for mid in mons:
        if mid not in enemies:
            raise SystemExit(f"{ident}: 戦闘 {mid} が敵台帳にありません")
    script_id = str(record.get("戦闘脚本ID") or "")
    if script_id:
        if not mons:
            raise SystemExit(f"{ident}: 戦闘脚本ID は 戦闘 のある再開点だけに付ける")
        # 前提: 場面ID と同名のイベント台帳（イベント/<場面ID>.yaml）に [戦闘 id] を宣言する
        event = ROOT / "docs/ledger/イベント" / f"{record['場面ID']}.yaml"
        body = str((yaml.safe_load(event.read_text(encoding="utf-8")) if event.exists() else {}).get("脚本") or "")
        if f"[戦闘 {script_id}]" not in body.splitlines():
            raise SystemExit(f"{ident}: 戦闘脚本ID {script_id} が場面 {record['場面ID']} のイベント台帳の脚本に [戦闘 {script_id}] として宣言されていません")
    fire = str(record.get("再開直後") or "")
    if fire not in ("", FIRE_AUTO):
        raise SystemExit(f"{ident}: 再開直後 は {FIRE_AUTO!r} か空欄だけ: {fire!r}")
    if fire and mons:
        raise SystemExit(f"{ident}: 戦闘中のセーブには 再開直後 を付けない")
    held = _blades(record, party, blades)
    # name-name は、セーブの equipment に人物のキーがあると [パーティ] の 魔石: を入れないので、ここにも書く
    equipment = {}
    for owner in party:
        worn = [held[owner]] if owner in held else []
        if owner in (stones or {}):
            worn.append(stones[owner])
        if worn:
            equipment[owner] = worn
    rpg = {
        "version": 1,
        "party": [{"id": c, "hp": PROVISIONAL["party_hp"], "mp": 0} for c in party],
        "items": _inventory(record, items),
        "equipment": equipment,
        "gold": _gold(record),
        "field": {"sceneId": str(record["場面ID"]), "x": int(m[1]), "y": int(m[2]), "facing": record["向き"]},
    }
    if held:
        # name-name の gearShop のあるゲームは、gear に無い店の刀を未購入として外す
        rpg["gear"] = {"owned": {o: [b] for o, b in held.items()}, "blade": held}
    if fire:
        rpg["field"]["fireAuto"] = True
    if mons:
        rpg["battle"] = {
            "enemies": [{"id": mid, "hp": PROVISIONAL["monster_hp"]} for mid in mons],
            "atb": {"partyGauge": ([1000, 600, 300, 0] + [0] * len(party))[: len(party)],
                    "enemyGauge": [0] * len(mons), "queue": [0]},
        }
        if script_id:
            # 脚本制御の戦闘の進行（name-name #1233）。ゲージは最初のコマンド待ち＝まだ誰も行動していないので、経過ターン 0・発動済み/参戦/逃走なし
            rpg["battle"]["script"] = {"id": script_id, "turn": 0, "fired": [], "joined": [], "fled": []}
    return {
        "slot": 0, "sceneId": None, "eventIndex": 0, "textIndex": 0, "flags": {},
        "backgroundPath": None, "isBlackout": False, "characters": [], "currentBgmPath": None,
        "savedAt": SAVED_AT, "sceneName": str(record["名称"]), "rpg": rpg,
    }


def outputs(scenes):
    """[(生成物ID, 種別, 相対パス, 元の表, bytes)]。scenes は play/ の場面ID の集合。"""
    people = {r["人物ID"] for r in yaml.safe_load((ROOT / "docs/ledger/人物.yaml").read_text(encoding="utf-8"))}
    enemies = {r["敵ID"] for r in yaml.safe_load((ROOT / "docs/ledger/敵.yaml").read_text(encoding="utf-8"))}
    goods = {r["アイテムID"] for r in yaml.safe_load((ROOT / "docs/ledger/アイテム.yaml").read_text(encoding="utf-8"))}
    blades = {r["刀候補ID"]: r["人物ID"] for r in yaml.safe_load((ROOT / "docs/ledger/刀配分案.yaml").read_text(encoding="utf-8")) if r["状態"] == "採用"}
    import field_md  # 同じ scripts/ 内。_provenance の付け方と魔石の検査は field_md が正本

    stones = {r["人物ID"]: r["魔石ID"] for r in field_md.magicites()}
    items = []
    for path in sorted(DIR.glob("*.yaml")):
        rec = _load(path)
        text = field_md.with_provenance(save_of(rec, people, enemies, scenes, goods, blades, stones))
        items.append((f"G-play-save-{path.stem}", "name-name 再開用セーブJSON", f"play/saves/{path.stem}.save.json",
                      f"再開点:{path.stem}|人物|敵|アイテム|刀配分案|魔石|召喚獣", text.encode("utf-8")))
    return items
