# -*- coding: utf-8 -*-
"""各国の開始時の部隊（history/units/<TAG>_2000.txt）を作る。
使い方: python3 oob_gen.py <history/states> <history/countries> <出力先 mod フォルダ>
- 部隊の数は forces.py（2000年1月時点のおおよその史実）
- 師団は首都の州から順に、その国の州のプロヴィンスに置く
- 艦隊は海軍基地のある州、航空機は航空基地のある州に置く。航空基地がない国は、航空機を備蓄に入れる
- 装備の世代は、その国が持っている研究の最新世代（apply_history.py と同じ区分）
"""
import os, re, sys, math
from data import *
from forces import LAND, DEFAULT_LAND, NO_ARMY, HEAVY_ARMOR, NAVY, AIR

HEADER = "# Millennium Age: 開始時の部隊（tools/military_gen/oob_gen.py で生成）\n"


def parse_state(p):
    t = open(p, encoding="utf-8-sig", errors="replace").read()
    t = re.sub(r"#[^\n]*", "", t)
    own = re.search(r"\bowner\s*=\s*(\w+)", t)
    return dict(
        id=int(re.search(r"\bid\s*=\s*(\d+)", t).group(1)),
        owner=own.group(1) if own else None,
        provs=[int(x) for x in re.search(r"provinces\s*=\s*\{([^}]*)\}", t).group(1).split()],
        vp=[int(a) for a, b in re.findall(r"victory_points\s*=\s*\{\s*(\d+)\s+([\d.]+)", t)],
        naval=[int(x) for x in re.findall(r"(\d+)\s*=\s*\{\s*naval_base\s*=\s*\d+", t)],
        air=int((re.search(r"air_base\s*=\s*(\d+)", t) or [0, 0])[1]),
    )


def upto(tag, line):
    if tag in TIER1:
        return 2000
    if tag in TIER2:
        return 2000 if line in TIER2_2000 else 1995
    if tag in TIER3:
        return 2000 if line in TIER3_2000 else 1995
    return 1990


EQ = {e["key"]: e for e in EQUIPMENT}


def eq(tag, key):
    return "%s_%d" % (key, upto(tag, EQ[key]["line"]))


def template(name, regiments, support):
    out = ["division_template = {", '\tname = "%s"' % name, "\tregiments = {"]
    for x, col in enumerate(regiments):
        for y, u in enumerate(col):
            out.append("\t\t%s = { x = %d y = %d }" % (u, x, y))
    out.append("\t}")
    if support:
        out.append("\tsupport = {")
        for y, u in enumerate(support):
            out.append("\t\t%s = { x = 0 y = %d }" % (u, y))
        out.append("\t}")
    out.append("}")
    return "\n".join(out)


SUP = ["ma_engineer", "ma_recon", "ma_air_defense_co", "ma_logistics"]
TEMPLATES = {
    "inf": ("歩兵師団", [["ma_infantry"] * 3, ["ma_infantry"] * 3, ["ma_field_artillery_bn"]], SUP),
    "arm": ("機甲師団", [["ma_medium_armor"] * 3, ["ma_medium_armor"] * 3, ["ma_mechanized"] * 3, ["ma_mechanized"] * 3, ["ma_sp_artillery_bn"] * 2], SUP + ["ma_aviation"]),
    "harm": ("機甲師団", [["ma_heavy_armor"] * 3, ["ma_heavy_armor"] * 3, ["ma_mechanized"] * 3, ["ma_mechanized"] * 3, ["ma_sp_artillery_bn"] * 2], SUP + ["ma_aviation"]),
    "mar": ("海兵師団", [["ma_marines"] * 3, ["ma_marines"] * 3, ["ma_field_artillery_bn"]], ["ma_engineer", "ma_recon", "ma_logistics"]),
    "abn": ("空挺師団", [["ma_airborne"] * 3, ["ma_airborne"] * 3], ["ma_engineer", "ma_recon", "ma_aviation"]),
    "sf": ("特殊部隊群", [["ma_special_forces"] * 2, ["ma_special_forces"] * 2], ["ma_recon"]),
}
DIV_NAME = {"inf": "歩兵師団", "arm": "機甲師団", "harm": "機甲師団", "mar": "海兵師団", "abn": "空挺師団", "sf": "特殊部隊群"}
SHIPS = [("ma_carrier", "ma_cv", "空母"), ("ma_cruiser", "ma_ca", "巡洋艦"), ("ma_destroyer", "ma_dd", "駆逐艦"),
         ("ma_frigate", "ma_ff", "フリゲート"), ("ma_submarine", "ma_ss", "潜水艦")]
PLANES = ["ma_fighter", "ma_cas", "ma_bomber", "ma_transport_plane", "ma_carrier_fighter", "ma_carrier_attack"]
CARRIER_PLANES = 60   # 空母1隻に載せる機数（carrier_size 6）
WING = 100            # 航空団1つの最大機数


def build(tag, cap, own_states):
    ordered = [cap] + [s for s in own_states if s["id"] != cap["id"]]
    provs = []
    for s in ordered:
        vp = [p for p in s["vp"] if p in s["provs"]]
        provs += vp + [p for p in s["provs"] if p not in vp]
    rich = tag in TIER1 + TIER2
    exp = 0.3 if rich else 0.1
    eqf = 1.0 if rich else 0.7
    out = [HEADER]
    land = (0, 0, 0, 0, 0) if tag in NO_ARMY else LAND.get(tag, DEFAULT_LAND)
    kinds = [("inf", land[0]), ("harm" if tag in HEAVY_ARMOR else "arm", land[1]),
             ("mar", land[2]), ("abn", land[3]), ("sf", land[4])]
    used = ["inf"] + [k for k, n in kinds if n > 0 and k != "inf"]
    for k in used:
        out.append(template(*TEMPLATES[k]))
    units = []
    i = 0
    for k, n in kinds:
        for j in range(n):
            loc = provs[i % len(provs)]
            i += 1
            units.append('\tdivision = { name = "第%d%s" location = %d division_template = "%s" '
                         'start_experience_factor = %.1f start_equipment_factor = %.1f }'
                         % (j + 1, DIV_NAME[k], loc, TEMPLATES[k][0], exp, eqf))
    stock = []
    navy = NAVY.get(tag)
    if navy and any(navy):
        bases = [p for s in ordered for p in s["naval"]]
        base = bases[0]
        air = AIR.get(tag, (0,) * 6)
        cvf, cva = air[4], air[5]
        groups = [("第1艦隊", "水上打撃群", [0, 1, 2]), ("第2艦隊", "護衛隊群", [3]), ("第3艦隊", "潜水艦隊", [4])]
        fleets = []
        for fi, (fname, tfname, idx) in enumerate(groups):
            ships = []
            for si in idx:
                ekey, unit, ja = SHIPS[si]
                for n in range(navy[si]):
                    s = ['\t\t\t\tship = { name = "%s%d" definition = %s equipment = { %s = { amount = 1 owner = %s } }'
                         % (ja, n + 1, unit, eq(tag, ekey), tag)]
                    if False and ekey == "ma_carrier" and (cvf or cva):  # 空母への搭載はしない（開始時のクラッシュ対策）
                        f = min(cvf, CARRIER_PLANES // 2 if cva else CARRIER_PLANES)
                        a = min(cva, CARRIER_PLANES - f)
                        cvf -= f
                        cva -= a
                        wings = []
                        if f:
                            wings.append('%s = { owner = "%s" amount = %d }' % (eq(tag, "ma_carrier_fighter"), tag, f))
                        if a:
                            wings.append('%s = { owner = "%s" amount = %d }' % (eq(tag, "ma_carrier_attack"), tag, a))
                        if wings:
                            s[0] += " air_wings = { " + " ".join(wings) + " }"
                    s[0] += " }"
                    ships += s
            if not ships:
                continue
            b = bases[fi % len(bases)]
            # 1つの任務部隊は30隻まで
            tfs = []
            for c in range(0, len(ships), 30):
                tfs.append("\t\t\ttask_force = {\n\t\t\t\tname = \"%s%s\"\n\t\t\t\tlocation = %d\n%s\n\t\t\t}"
                           % (tfname, "" if c == 0 else str(c // 30 + 1), b, "\n".join(ships[c:c + 30])))
            fleets.append("\tfleet = {\n\t\tname = \"%s\"\n\t\tnaval_base = %d\n%s\n\t}" % (fname, b, "\n".join(tfs)))
        units += fleets
        left = {"ma_carrier_fighter": cvf, "ma_carrier_attack": cva}
    else:
        air = AIR.get(tag, (0,) * 6)
        left = {"ma_carrier_fighter": air[4], "ma_carrier_attack": air[5]}
    out.append("units = {\n%s\n}" % "\n".join(units))
    # 航空機
    air = AIR.get(tag, (0,) * 6)
    amounts = dict(zip(PLANES, air))
    amounts.update(left)
    abases = [s for s in ordered if s["air"] > 0]
    wings = {}
    for k in PLANES:
        n = amounts[k]
        if n <= 0:
            continue
        # 艦上機と輸送機は、航空団にせず備蓄に入れる（開始時のクラッシュ対策）
        if not abases or k in ("ma_carrier_fighter", "ma_carrier_attack", "ma_transport_plane"):
            stock.append("\t\tadd_equipment_to_stockpile = { type = %s amount = %d producer = %s }" % (eq(tag, k), n, tag))
            continue
        w = 0
        while n > 0:
            a = min(WING, n)
            st = abases[w % len(abases)]["id"]
            wings.setdefault(st, []).append('\t\t%s = { owner = "%s" amount = %d }' % (eq(tag, k), tag, a))
            n -= a
            w += 1
    if wings:
        out.append("air_wings = {\n%s\n}" % "\n".join(
            "\t%d = {\n%s\n\t}" % (st, "\n".join(v)) for st, v in wings.items()))
    if stock:
        out.append("instant_effect = {\n\t# 艦上機・輸送機と、航空基地のある州がない国の航空機は、備蓄に入れる\n%s\n}" % "\n".join(stock).replace("\t\t", "\t"))
    return "\n\n".join(out) + "\n"


def main():
    sdir, cdir, odir = sys.argv[1:4]
    states = [parse_state(os.path.join(sdir, f)) for f in os.listdir(sdir) if f.endswith(".txt")]
    by = {s["id"]: s for s in states}
    own = {}
    for s in states:
        own.setdefault(s["owner"], []).append(s)
    os.makedirs(os.path.join(odir, "history/units"), exist_ok=True)
    made = []
    for f in sorted(os.listdir(cdir)):
        tag = f[:3]
        t = open(os.path.join(cdir, f), encoding="utf-8-sig").read()
        m = re.search(r"^capital\s*=\s*(\d+)", t, re.M)
        if not m or by.get(int(m.group(1)), {}).get("owner") != tag:
            continue
        text = build(tag, by[int(m.group(1))], own.get(tag, []))
        with open(os.path.join(odir, "history/units/%s_2000.txt" % tag), "w", encoding="utf-8-sig") as fh:
            fh.write(text)
        made.append(tag)
    os.makedirs(os.path.join(odir, "tools/military_gen"), exist_ok=True)
    open(os.path.join(odir, "tools/military_gen/oob_tags.txt"), "w").write(" ".join(made) + "\n")
    print(len(made), "countries")


if __name__ == "__main__":
    main()
