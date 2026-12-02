# -*- coding: utf-8 -*-
"""Millennium Age 軍事システムのファイルを生成する。
使い方: python3 gen.py <vanilla common dir> <output mod dir>
"""
import os, re, sys
from data import *

VAN = sys.argv[1]
OUT = sys.argv[2]

FILES = {}   # path -> text
LOC = {"ja": [], "en": []}


def put(path, text):
    FILES[path] = text


def loc(key, ja, en):
    LOC["ja"].append((key, ja))
    LOC["en"].append((key, en))


def fmt(v):
    if isinstance(v, str):
        return v
    if isinstance(v, int):
        return str(v)
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return s if s else "0"


def gen_index(year):
    return YEARS.index(year)


HEADER = "# Millennium Age - 軍事システム（自動生成。tools/military_gen/gen.py で再生成できます）\n"

# ===========================================================================
# 装備
# ===========================================================================

def equipment_block(e):
    k = e["key"]
    out = []
    out.append("\t%s = {" % k)
    out.append("\t\tyear = 1990")
    out.append("\t\tis_archetype = yes")
    out.append("\t\tis_buildable = no")
    out.append("\t\ttype = %s" % e["type"])
    if e.get("ai_type"):
        out.append("\t\tai_type = %s" % e["ai_type"])
    if e["key"] in ("ma_carrier_fighter", "ma_carrier_attack"):
        out.append("\t\tcarrier_capable = yes")  # 空母に載せられる艦上機
    out.append("\t\tgroup_by = archetype")
    if e.get("picture"):
        out.append("\t\tpicture = %s" % e["picture"])
    if e.get("sprite"):
        out.append("\t\tsprite = %s" % e["sprite"])
    if e.get("air"):
        out.append("\t\tinterface_category = interface_category_air")
        out.append("\t\tinterface_overview_category_index = %d" % e["overview"])
        out.append("\t\tair_map_icon_frame = %d" % e["icon_frame"])
        out.append("\t\tis_convertable = yes")
        if e.get("missions"):
            out.append("\t\tallow_mission_type = { %s }" % " ".join(e["missions"]))
    else:
        out.append("\t\tinterface_category = %s" % e["cat"])
    for s, v in e["fixed"].items():
        out.append("\t\t%s = %s" % (s, fmt(v)))
    for s, v in e["scaled"].items():
        out.append("\t\t%s = %s" % (s, fmt(v)))
    for s, v in e.get("inverse", {}).items():
        out.append("\t\t%s = %s" % (s, fmt(v)))
    out.append("\t\tbuild_cost_ic = %s" % fmt(e["cost"]))
    if e.get("manpower"):
        out.append("\t\tmanpower = %d" % e["manpower"])
    out.append("\t\tresources = { %s }" % " ".join("%s = %d" % (r, n) for r, n in e["resources"].items()))
    out.append("\t}")

    if e.get("single"):
        out.append("\t%s_1 = {" % k)
        out.append("\t\tyear = 1990")
        out.append("\t\tarchetype = %s" % k)
        out.append("\t\tpriority = 10")
        out.append("\t}")
        return out

    prev = None
    for i, y in enumerate(YEARS):
        m = 1 + STAT_STEP * i
        mslow = 1 + 0.02 * i
        mc = 1 + COST_STEP * i
        out.append("\t%s_%d = {" % (k, y))
        out.append("\t\tyear = %d" % y)
        out.append("\t\tarchetype = %s" % k)
        if prev:
            out.append("\t\tparent = %s" % prev)
        out.append("\t\tpriority = %d" % (10 + i))
        out.append("\t\tvisual_level = %d" % min(i // 3, 3))
        for s, v in e["scaled"].items():
            mult = mslow if (e.get("speed_slow") and s in ("maximum_speed", "air_range")) else m
            out.append("\t\t%s = %s" % (s, fmt(v * mult)))
        for s, v in e.get("inverse", {}).items():
            out.append("\t\t%s = %s" % (s, fmt(v * (1 - 0.03 * i))))
        out.append("\t\tbuild_cost_ic = %s" % fmt(e["cost"] * mc))
        out.append("\t}")
        prev = "%s_%d" % (k, y)
    return out


def gen_equipment():
    groups = {"land": [], "naval": [], "air": []}
    for e in EQUIPMENT:
        g = "naval" if e.get("naval") else "air" if e.get("air") else "land"
        groups[g].extend(equipment_block(e))
        # loc
        loc(e["key"], e["ja"], e["en"])
        loc(e["key"] + "_short", e["ja"], e["en"])
        loc(e["key"] + "_desc", e["desc_ja"], e["desc_en"])
        if e.get("single"):
            loc(e["key"] + "_1", e["ja"], e["en"])
            loc(e["key"] + "_1_short", e["ja"], e["en"])
            loc(e["key"] + "_1_desc", e["desc_ja"], e["desc_en"])
        else:
            for y in YEARS:
                vk = "%s_%d" % (e["key"], y)
                loc(vk, "%d年型%s" % (y, e["ja"]), "%s (%d)" % (e["en"], y))
                loc(vk + "_short", "%d年型%s" % (y, e["ja"]), "%s (%d)" % (e["en"], y))
                loc(vk + "_desc", e["desc_ja"], e["desc_en"])
    for g, lines in groups.items():
        put("common/units/equipment/ma_%s_equipment.txt" % g,
            HEADER + "# 装備はモジュール枠を持たないので、デザイナーでは作れない\n\nequipments = {\n" + "\n".join(lines) + "\n}\n")

    # バニラから残すもの（輸送船・列車）
    convoy = open(os.path.join(VAN, "units/equipment/convoys.txt"), encoding="utf-8-sig").read()
    trains = """equipments = {
	train_equipment = {
		year = 1910
		is_archetype = yes
		is_buildable = no
		active = no
		type = train
		picture = archetype_train
		group_by = archetype
		sprite = train
		interface_category = interface_category_land
		armor_value = 0
		lend_lease_cost = 20
		build_cost_ic = 70
		resources = { steel = 1 }
	}
	train_equipment_1 = {
		year = 1910
		archetype = train_equipment
		priority = 10
		armor_value = 0
		build_cost_ic = 70
		resources = { steel = 1 }
	}
}
"""
    put("common/units/equipment/ma_vanilla_kept.txt",
        HEADER + "# 輸送船と列車はゲーム本体が補給・海上輸送で使うので、バニラから残す\n\n" + convoy + "\n" + trains)


# ===========================================================================
# 部隊
# ===========================================================================

TERRAIN_LIGHT = """		forest = { attack = -0.05 movement = -0.1 }
		jungle = { attack = -0.1 movement = -0.2 }
		urban = { defence = 0.1 }"""
TERRAIN_MOBILE = """		forest = { attack = -0.15 movement = -0.4 }
		mountain = { attack = -0.1 }
		jungle = { attack = -0.25 movement = -0.4 }
		marsh = { attack = -0.1 movement = -0.3 }
		urban = { attack = -0.15 }
		river = { attack = -0.15 movement = -0.15 }
		amphibious = { attack = -0.4 }"""
TERRAIN_ARMOR = """		forest = { attack = -0.3 movement = -0.4 }
		hills = { attack = -0.1 }
		mountain = { attack = -0.2 }
		jungle = { attack = -0.4 movement = -0.4 }
		marsh = { attack = -0.1 movement = -0.1 }
		urban = { attack = -0.4 defence = -0.1 }
		river = { attack = -0.2 movement = -0.2 }
		amphibious = { attack = -0.8 }"""
TERRAIN_ARTY = """		forest = { attack = -0.2 movement = -0.2 }
		mountain = { movement = -0.2 }
		jungle = { attack = -0.25 movement = -0.2 }
		marsh = { movement = -0.2 }"""


def land_unit(key, abbr, sprite, icon, prio, typ, group, cats, width, strength, org, morale, manpower,
              train, need, extra="", terrain="", transport=None, essential=None, weight=0.5, supply=0.06,
              suppression=1.0):
    s = []
    s.append("\t%s = {" % key)
    s.append('\t\tabbreviation = "%s"' % abbr)
    s.append("\t\tsprite = %s" % sprite)
    s.append("\t\tmap_icon_category = %s" % icon)
    s.append("\t\tpriority = %d" % prio)
    s.append("\t\tai_priority = 200")
    s.append("\t\tactive = no")
    s.append("\t\ttype = { %s }" % typ)
    s.append("\t\tgroup = %s" % group)
    s.append("\t\tcategories = {\n%s\n\t\t}" % "\n".join("\t\t\t" + c for c in cats))
    s.append("\t\tcombat_width = %s" % fmt(width))
    s.append("\t\tmax_strength = %s" % fmt(strength))
    s.append("\t\tmax_organisation = %s" % fmt(org))
    s.append("\t\tdefault_morale = %s" % fmt(morale))
    s.append("\t\tmanpower = %d" % manpower)
    s.append("\t\ttraining_time = %d" % train)
    s.append("\t\tsuppression = %s" % fmt(suppression))
    s.append("\t\tweight = %s" % fmt(weight))
    s.append("\t\tsupply_consumption = %s" % fmt(supply))
    if transport:
        s.append("\t\ttransport = %s" % transport)
    if essential:
        s.append("\t\tessential = { %s }" % " ".join(essential))
    s.append("\t\tneed = { %s }" % " ".join("%s = %d" % kv for kv in need.items()))
    if extra:
        s.append(extra)
    if terrain:
        s.append(terrain)
    s.append("\t}")
    return "\n".join(s)


def support_unit(key, abbr, prio_cats, manpower, need, extra, strength=2, org=20, parachute="yes", same=None):
    s = []
    s.append("\t%s = {" % key)
    s.append('\t\tabbreviation = "%s"' % abbr)
    s.append("\t\tsprite = infantry")
    s.append("\t\tmap_icon_category = infantry")
    s.append("\t\tpriority = 0")
    s.append("\t\tai_priority = 0")
    s.append("\t\tactive = no")
    s.append("\t\taffects_speed = no")
    s.append("\t\ttype = { infantry support }")
    s.append("\t\tgroup = support")
    s.append("\t\tcategories = {\n%s\n\t\t}" % "\n".join("\t\t\t" + c for c in
             ["category_support_battalions", "category_divisional_support_battalions", "category_army"] + prio_cats))
    s.append("\t\tregimental = no")
    s.append("\t\tcombat_width = 0")
    s.append("\t\tmax_strength = %s" % fmt(strength))
    s.append("\t\tmax_organisation = %s" % fmt(org))
    s.append("\t\tdefault_morale = 0.3")
    s.append("\t\tmanpower = %d" % manpower)
    s.append("\t\ttraining_time = 120")
    s.append("\t\tweight = 0.1")
    s.append("\t\tsupply_consumption = 0.02")
    s.append("\t\tcan_be_parachuted = %s" % parachute)
    s.append("\t\tessential = { %s }" % " ".join(need.keys()))
    s.append("\t\tneed = { %s }" % " ".join("%s = %d" % kv for kv in need.items()))
    s.append(extra)
    s.append("\t\tsame_support_type = %s" % (same or key))
    s.append("\t}")
    return "\n".join(s)


def gen_units():
    L = []
    L.append(land_unit("ma_infantry", "INF", "infantry", "infantry", 600, "infantry", "infantry",
                       ["category_front_line", "category_light_infantry", "category_all_infantry", "category_army",
                        "category_infantry_and_bicycle"],
                       2, 25, 60, 0.3, 800, 90, {"ma_small_arms": 100}, terrain=TERRAIN_LIGHT, suppression=1.5))
    L.append(land_unit("ma_motorized", "MOT", "motorized", "infantry", 599, "motorized", "mobile",
                       ["category_front_line", "category_all_infantry", "category_army", "category_vehicle_infantry",
                        "category_mobile_and_mobile_combat_sup"],
                       2, 27.5, 60, 0.3, 900, 90, {"ma_small_arms": 100, "ma_vehicle": 30},
                       transport="ma_vehicle", weight=0.75, supply=0.065, terrain=TERRAIN_MOBILE, suppression=2))
    L.append(land_unit("ma_mechanized", "MEC", "mechanized", "infantry", 610, "mechanized", "mobile",
                       ["category_front_line", "category_all_infantry", "category_army", "category_vehicle_infantry",
                        "category_mobile_and_mobile_combat_sup"],
                       2, 30, 60, 0.3, 900, 120, {"ma_small_arms": 100, "ma_ifv": 40},
                       transport="ma_ifv", essential=["ma_small_arms", "ma_ifv"], weight=1, supply=0.14,
                       terrain=TERRAIN_MOBILE, suppression=2))
    for key, abbr, eq, n, man, speedx in [("ma_light_armor", "LTK", "ma_light_tank", 50, 400, 0),
                                          ("ma_medium_armor", "MTK", "ma_medium_tank", 50, 450, 0),
                                          ("ma_heavy_armor", "HTK", "ma_heavy_tank", 40, 450, 0)]:
        sprite = {"ma_light_armor": "light_armor", "ma_medium_armor": "medium_armor", "ma_heavy_armor": "heavy_armor"}[key]
        L.append(land_unit(key, abbr, sprite, "armored", 2500, "armor", "armor",
                           ["category_tanks", "category_front_line", "category_all_armor", "category_army"],
                           2, 2, 10, 0.3, man, 180, {eq: n}, weight=1.25, supply=0.25,
                           extra="\t\tbreakthrough = 0.15", terrain=TERRAIN_ARMOR, suppression=2.5))
    L.append(land_unit("ma_field_artillery_bn", "ART", "artillery", "infantry", 1198, "infantry artillery", "combat_support",
                       ["category_army", "category_line_artillery", "category_artillery"],
                       3, 1.6, 0, 0.1, 500, 120, {"ma_field_artillery": 18},
                       extra="\t\tis_artillery_brigade = yes", weight=0.5, supply=0.21, terrain=TERRAIN_ARTY))
    L.append(land_unit("ma_sp_artillery_bn", "SPA", "artillery", "armored", 1199, "artillery", "combat_support",
                       ["category_army", "category_line_artillery", "category_artillery",
                        "category_self_propelled_artillery"],
                       3, 1.6, 0, 0.1, 450, 150, {"ma_sp_artillery": 18},
                       extra="\t\tis_artillery_brigade = yes", weight=0.75, supply=0.25, terrain=TERRAIN_ARTY))
    L.append(land_unit("ma_airborne", "PAR", "infantry", "infantry", 2, "infantry", "infantry",
                       ["category_front_line", "category_light_infantry", "category_all_infantry", "category_army",
                        "category_special_forces", "category_paratroopers", "category_special_forces_leg_infantry"],
                       2, 22, 70, 0.4, 800, 150, {"ma_small_arms": 120},
                       extra="\t\tspecial_forces = yes\n\t\tcan_be_parachuted = yes", supply=0.05))
    L.append(land_unit("ma_marines", "MRN", "infantry", "infantry", 601, "infantry", "infantry",
                       ["category_front_line", "category_light_infantry", "category_all_infantry", "category_army",
                        "category_special_forces", "category_marines", "category_special_forces_leg_infantry",
                        "category_marines_and_amphibious"],
                       2, 20, 70, 0.4, 800, 120, {"ma_small_arms": 130},
                       extra="\t\tspecial_forces = yes\n\t\tmarines = yes\n\t\tbreakthrough = 0.3", supply=0.05,
                       terrain="\t\tmarsh = { attack = 0.3 }\n\t\triver = { attack = 0.3 }\n\t\tamphibious = { attack = 0.5 }"))
    L.append(land_unit("ma_special_forces", "SOF", "infantry", "infantry", 602, "infantry", "infantry",
                       ["category_front_line", "category_light_infantry", "category_all_infantry", "category_army",
                        "category_special_forces", "category_mountaineers", "category_special_forces_leg_infantry"],
                       2, 20, 70, 0.4, 700, 150, {"ma_small_arms": 120, "ma_support_equipment": 10},
                       extra="\t\tspecial_forces = yes\n\t\tbreakthrough = 0.2", supply=0.05,
                       terrain="\t\thills = { attack = 0.15 movement = 0.1 }\n\t\tmountain = { attack = 0.3 movement = 0.25 defence = 0.1 }\n\t\tjungle = { attack = 0.1 }"))

    S = []
    S.append(support_unit("ma_recon", "REC", ["category_recon", "category_front_line"], 300,
                          {"ma_small_arms": 30, "ma_vehicle": 15},
                          "\t\trecon = 1\n\t\tdefense = -0.5\n\t\tbreakthrough = -0.5\n\t\tsoft_attack = -0.8\n\t\thard_attack = -0.8"))
    S.append(support_unit("ma_engineer", "ENG", ["category_front_line"], 300,
                          {"ma_small_arms": 10, "ma_support_equipment": 30},
                          "\t\tentrenchment = 2\n\t\tdefense = 0.1\n\t\tbreakthrough = 0.3\n\t\tsoft_attack = -0.5\n"
                          "\t\triver = { attack = 0.1 movement = 0.25 }\n\t\tforest = { defence = 0.15 movement = 0.05 }\n"
                          "\t\turban = { attack = 0.1 defence = 0.1 }"))
    S.append(support_unit("ma_air_defense_co", "AA", ["category_anti_air"], 300,
                          {"ma_air_defense": 20},
                          "\t\tdefense = -0.4\n\t\tbreakthrough = -0.4\n\t\tsoft_attack = -0.4\n\t\thard_attack = -0.4",
                          strength=0.2, org=0, parachute="no"))
    S.append(support_unit("ma_aviation", "AVN", ["category_helicopter_support_companies"], 400,
                          {"ma_helicopter": 12, "ma_support_equipment": 10},
                          "\t\trecon = 1\n\t\tbattalion_mult = {\n\t\t\tcategory = category_army\n\t\t\tbreakthrough = 0.05\n\t\t\tadd = yes\n\t\t}",
                          parachute="no"))
    S.append(support_unit("ma_logistics", "LOG", [], 400,
                          {"ma_support_equipment": 15, "ma_vehicle": 15},
                          "\t\tsupply_consumption_factor = -0.1\n\t\tfuel_consumption_factor = -0.05",
                          strength=1, org=10))

    put("common/units/ma_land_units.txt", HEADER + "sub_units = {\n\n" + "\n\n".join(L + S) + "\n}\n")

    # 海
    ships = []
    for key, sprite, typ, need, org, sup in [("ma_cv", "carrier", "carrier", "ma_carrier", 40, 0.8),
                                             ("ma_ca", "heavy_cruiser", "capital_ship", "ma_cruiser", 40, 0.3),
                                             ("ma_dd", "destroyer", "screen_ship", "ma_destroyer", 35, 0.06),
                                             ("ma_ff", "destroyer", "screen_ship", "ma_frigate", 30, 0.04),
                                             ("ma_ss", "submarine", "submarine", "ma_submarine", 30, 0.04)]:
        ships.append("""	%s = {
		sprite = %s
		map_icon_category = ship
		priority = %d
		active = no
		type = { %s }
		need = { %s = 1 }
		max_organisation = %d
		supply_consumption = %s
		hit_profile_mult = 1.0
	}""" % (key, sprite, {"ma_cv": 10, "ma_ca": 6, "ma_dd": 3, "ma_ff": 2, "ma_ss": 1}[key], typ, need, org, fmt(sup)))
    put("common/units/ma_naval_units.txt", HEADER + "sub_units = {\n" + "\n".join(ships) + "\n}\n")

    # 空
    air = []
    for key, sprite, typ, need, cats, extra in [
        ("ma_fighter_wing", "jet_plane", "fighter", "ma_fighter", "category_fighter", ""),
        ("ma_cas_wing", "light_plane", "cas", "ma_cas", "category_cas", ""),
        ("ma_bomber_wing", "heavy_plane", "strategic_bomber", "ma_bomber", "category_strat_bomber", ""),
        ("ma_transport_wing", "heavy_plane", "air_transport", "ma_transport_plane", "", ""),
        ("ma_cv_fighter_wing", "jet_plane", "fighter", "ma_carrier_fighter", "category_fighter category_carrier_fighter",
         "\t\tcarrier_air_wing_size = 10"),
        ("ma_cv_attack_wing", "light_plane", "naval_bomber", "ma_carrier_attack", "category_nav_bomber category_carrier_nav_bomber",
         "\t\tcarrier_air_wing_size = 10"),
    ]:
        b = ["\t%s = {" % key, "\t\tsprite = %s" % sprite, "\t\tpriority = 1", "\t\tactive = no",
             "\t\ttype = %s" % typ, "\t\tneed = { %s = 1 }" % need]
        if cats:
            b.append("\t\tcategories = { %s }" % cats)
        b.append("\t\tland_air_wing_size = 100")
        if extra:
            b.append(extra)
        b.append("\t}")
        air.append("\n".join(b))
    put("common/units/ma_air_units.txt", HEADER + "sub_units = {\n" + "\n".join(air) + "\n}\n")

    for k, (ja, en, dja, den) in SUBUNIT_LOC.items():
        loc(k, ja, en)
        loc(k + "_desc", dja, den)


# ===========================================================================
# 研究
# ===========================================================================

def gen_tech():
    out = [HEADER, "technologies = {\n"]
    for key, ja, en, folder, x in LINES:
        loc("ma_cat_" + key, ja, en)
    for e in EQUIPMENT:
        folder = line_folder(e["line"])
        years = equip_years(e)
        loc("ma_title_" + e["key"][3:], e["ja"], e["en"])
        for i, y in enumerate(years):
            t = tech_name(e["key"], y)
            b = ["\t%s = {" % t]
            eqs = ["%s_1" % e["key"]] if y is None else ["%s_%d" % (e["key"], y)]
            if i == 0:
                eqs += EQUIP_EXTRA.get(e["key"], [])
                b.append("\t\tenable_subunits = { %s }" % " ".join(EQUIP_SUBUNITS[e["key"]]))
            b.insert(1, "\t\tenable_equipments = { %s }" % " ".join(eqs))
            if i + 1 < len(years):
                b.append("\t\tpath = { leads_to_tech = %s research_cost_coeff = 1 }" % tech_name(e["key"], years[i + 1]))
            b.append("\t\tresearch_cost = %s" % ("1" if (y or 1990) <= 2000 else "1.5"))
            b.append("\t\tstart_year = %d" % (y or 1990))
            px, py = tech_position(folder, i)
            b.append("\t\tfolder = { name = %s position = { x = %d y = %d } }" % (folder, px, py))
            b.append("\t\tcategories = { ma_cat_%s }" % e["line"])
            b.append("\t\tai_will_do = {\n\t\t\tfactor = 1\n\t\t\tmodifier = { factor = 2 is_major = yes }\n\t\t}")
            b.append("\t}")
            out.append("\n".join(b) + "\n")
            if y is None:
                loc(t, e["ja"], e["en"])
            else:
                loc(t, "%d年型%s" % (y, e["ja"]), "%s (%d)" % (e["en"], y))
            loc(t + "_desc", e["desc_ja"], e["desc_en"])
    # 核兵器
    out.append("""	ma_nuclear_weapons = {
		enable_building = { building = nuclear_reactor level = 1 }
		nuclear_production = 1
		research_cost = 4
		start_year = 1990
		folder = { name = electronics_folder position = { x = 0 y = 0 } }
		categories = { ma_cat_nuclear }
		ai_will_do = { factor = 0 }
	}
""")
    out.append("}\n")
    loc("ma_cat_nuclear", "核兵器", "Nuclear Weapons")
    loc("ma_nuclear_weapons", "核兵器", "Nuclear Weapons")
    loc("ma_nuclear_weapons_desc", "原子炉を建てて核爆弾を生産できるようになる。",
        "Allows building nuclear reactors and producing nuclear bombs.")
    put("common/technologies/ma_military_tech.txt", "".join(out))

    # バニラの軍事研究ファイルを同名の空ファイルで上書き
    for f in ["infantry.txt", "support.txt", "armor.txt", "NSB_armor.txt", "artillery.txt", "naval.txt",
              "MTG_naval.txt", "MTG_naval_Support.txt", "air_techs.txt", "bba_air_techs.txt",
              "special_projects_tech.txt"]:
        put("common/technologies/" + f,
            "# Millennium Age: バニラの軍事研究を無効化するための空ファイル（同名で上書き）\ntechnologies = {\n}\n")

    # 電子工学：装備・モジュールの解禁と核研究を取り除いたコピー
    src = open(os.path.join(VAN, "technologies/electronic_mechanical_engineering.txt"), encoding="utf-8-sig").read()
    src = strip_blocks(src, ["enable_equipment_modules", "enable_equipments", "enable_subunits"])
    for t in ["atomic_research", "nuclear_reactor", "nuclear_reactor_heavy_water", "nukes"]:
        src = strip_named_block(src, t)
    # 軍事系フォルダにも置かれている研究（無線など）は、そのフォルダから外す
    src = strip_folder_entries(src, [l[3] for l in LINES])
    put("common/technologies/electronic_mechanical_engineering.txt",
        "# Millennium Age: バニラのコピーから、装備・モジュールの解禁と核研究（ma_nuclear_weapons に統合）を取り除いたもの\n" + src)

    # technology_tags：フォルダの表示を DLC に関係なく同じにし、カテゴリを追加
    tags = open(os.path.join(VAN, "technology_tags/00_technology.txt"), encoding="utf-8-sig").read()
    cats = "\n".join("\tma_cat_" + l[0] for l in LINES) + "\n\tma_cat_nuclear\n"
    tags = tags.replace("technology_categories = {\n", "technology_categories = {\n\t# Millennium Age\n" + cats, 1)

    def set_avail(text, folder, value):
        i = text.index("\t%s = {" % folder)
        j = find_close(text, text.index("{", i))
        body = text[i:j + 1]
        if "available" in body:
            a = body.index("available")
            ab = body.index("{", a)
            ae = find_close(body, ab)
            body = body[:a] + "available = { %s }" % value + body[ae + 1:]
        else:
            body = body.replace("{", "{\n\t\tavailable = { %s }" % value, 1)
        return text[:i] + body + text[j + 1:]

    for f in ["armour_folder", "naval_folder", "air_techs_folder"]:
        tags = set_avail(tags, f, "always = yes")
    for f in ["nsb_armour_folder", "mtgnavalfolder", "mtgnavalsupportfolder", "bba_air_techs_folder",
              "special_forces_doctrine_folder"]:
        tags = set_avail(tags, f, "always = no")
    put("common/technology_tags/00_technology.txt",
        "# Millennium Age: バニラのコピー。DLCで切り替わるフォルダを、DLCに関係なく同じものだけ表示するよう変更\n" + tags)


def find_close(text, open_idx):
    depth = 0
    i = open_idx
    in_comment = False
    in_str = False
    while i < len(text):
        c = text[i]
        if in_comment:
            if c == "\n":
                in_comment = False
        elif in_str:
            if c == '"':
                in_str = False
        elif c == "#":
            in_comment = True
        elif c == '"':
            in_str = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError("unbalanced")


def strip_blocks(text, names):
    for n in names:
        pat = re.compile(r"^[ \t]*%s\s*=\s*\{" % re.escape(n), re.M)
        while True:
            m = pat.search(text)
            if not m:
                break
            o = text.index("{", m.start())
            c = find_close(text, o)
            end = c + 1
            if end < len(text) and text[end] == "\n":
                end += 1
            text = text[:m.start()] + text[end:]
    return text


def strip_folder_entries(text, folders):
    """folder = { name = <folders のどれか> ... } のブロックを取り除く（コメント行は無視）"""
    pat = re.compile(r"^[ \t]*folder\s*=\s*\{", re.M)
    pos = 0
    while True:
        m = pat.search(text, pos)
        if not m:
            break
        o = text.index("{", m.start())
        c = find_close(text, o)
        body = text[o:c + 1]
        nm = re.search(r"name\s*=\s*(\w+)", body)
        if nm and nm.group(1) in folders:
            end = c + 1
            if end < len(text) and text[end] == "\n":
                end += 1
            text = text[:m.start()] + text[end:]
            pos = m.start()
        else:
            pos = c + 1
    return text


def strip_named_block(text, name):
    m = re.search(r"^\t%s\s*=\s*\{" % re.escape(name), text, re.M)
    if not m:
        raise ValueError(name)
    o = text.index("{", m.start())
    c = find_close(text, o)
    return text[:m.start()] + text[c + 1:]


# ===========================================================================
# 兵役法・核のナショナルスピリット
# ===========================================================================

def gen_ideas():
    laws = [
        ("ma_volunteer_army", 4, 0.015, "\t\t\t\ttraining_time_army_factor = -0.1\n\t\t\t\texperience_gain_army_factor = 0.1", "", False,
         "志願制", "Volunteer Army",
         "兵士は志願者だけで集める。数は少ないが、よく訓練された軍になる。",
         "Soldiers are recruited from volunteers only. A small but well-trained force."),
        ("ma_selective_service", 3, 0.03, "", "", True,
         "選抜徴兵制", "Selective Service",
         "国民の一部を選んで徴兵する。",
         "A portion of the population is selected for conscription."),
        ("ma_universal_conscription", 2, 0.06, "\t\t\t\tindustrial_capacity_factory = -0.05", "", False,
         "一般徴兵制", "Universal Conscription",
         "成人のほぼ全員に兵役の義務がある。",
         "Nearly all adults are obliged to perform military service."),
        ("ma_total_mobilization", 1, 0.12, "\t\t\t\tindustrial_capacity_factory = -0.15\n\t\t\t\tstability_factor = -0.1",
         "\t\t\tavailable = { has_war = yes }\n", False,
         "総動員", "Total Mobilization",
         "戦争のために国の人的資源をすべて動員する。戦争中のみ。",
         "All of the nation's manpower is mobilized for war. Only during war."),
    ]
    b = [HEADER, "ideas = {\n\tmobilization_laws = {\n\t\tlaw = yes\n\t\tuse_list_view = yes\n"]
    for key, level, cons, mods, avail, default, ja, en, dja, den in laws:
        b.append("\t\t%s = {\n\t\t\tcost = 150\n\t\t\tremoval_cost = -1\n\t\t\tlevel = %d\n" % (key, level))
        if avail:
            b.append(avail)
            b.append("\t\t\tcancel_if_invalid = yes\n")
        else:
            b.append("\t\t\tcancel_if_invalid = no\n")
        if default:
            b.append("\t\t\tdefault = yes\n")
        b.append("\t\t\tmodifier = {\n\t\t\t\tconscription = %s\n%s\n\t\t\t}\n" % (fmt(cons), mods))
        b.append("\t\t\tai_will_do = {\n\t\t\t\tfactor = 1\n\t\t\t\tmodifier = { factor = 10 has_war = yes }\n\t\t\t}\n\t\t}\n")
        loc(key, ja, en)
        loc(key + "_desc", dja, den)
    b.append("\t}\n}\n")
    put("common/ideas/_manpower.txt",
        "# Millennium Age: バニラの兵役法を同名ファイルで置き換え\n" + "".join(b))

    put("common/ideas/ma_nuclear_ideas.txt", HEADER + """ideas = {
	country = {
		# 核保有国
		ma_nuclear_deterrent = {
			removal_cost = -1
			modifier = {
				enemy_justify_war_goal_time = 2.0
			}
		}
		# イスラエル：核の保有を公式には認めない「曖昧政策」。効果は核抑止と同じ
		ma_nuclear_ambiguity = {
			removal_cost = -1
			modifier = {
				enemy_justify_war_goal_time = 2.0
			}
		}
	}
}
""")
    loc("ma_nuclear_deterrent", "核抑止", "Nuclear Deterrent")
    loc("ma_nuclear_deterrent_desc", "この国は核兵器を持っている。核報復をおそれて、他国はこの国との戦争をためらう。",
        "This nation possesses nuclear weapons. Fearing retaliation, other nations hesitate to go to war with it.")
    loc("ma_nuclear_ambiguity", "核の曖昧政策", "Nuclear Ambiguity")
    loc("ma_nuclear_ambiguity_desc", "この国は核兵器の保有を認めも否定もしない。それでも他国は、この国が核を持っていると考えている。",
        "This nation neither confirms nor denies possessing nuclear weapons. Other nations nonetheless assume it does.")


# ===========================================================================
# 開始時の処理・核攻撃
# ===========================================================================

def gen_effects():
    e = [HEADER, "# 開始時の核爆弾と原子炉を設定する（国スコープ）。\n# 研究（世代）・兵役法・核のナショナルスピリットは、通知が出ないよう history/countries に直接書く（apply_history.py）\nma_military_init = {\n"]
    first = True
    for tag, n in NUKES.items():
        kw = "if" if first else "else_if"
        first = False
        e.append("\t%s = {\n\t\tlimit = { original_tag = %s }\n\t\tadd_nuclear_bombs = %d\n"
                 "\t\tcapital_scope = { add_building_construction = { type = nuclear_reactor level = 1 instant_build = yes } }\n\t}\n"
                 % (kw, tag, n))
    e.append("}\n\n")
    e.append("""# 核攻撃した国への影響（国スコープ：核を使った国）
ma_nuclear_strike_effect = {
	add_stability = -0.10
	add_named_threat = { threat = 10 name = ma_nuclear_strike_threat }
	country_event = { id = ma_military.1 }
}
""")
    put("common/scripted_effects/ma_military_effects.txt", "".join(e))
    loc("ma_nuclear_strike_threat", "核兵器の使用", "Use of Nuclear Weapons")

    put("common/on_actions/ma_military_on_actions.txt", HEADER + """on_actions = {
	on_startup = {
		effect = {
			if = {
				limit = { NOT = { has_global_flag = ma_military_started } }
				set_global_flag = ma_military_started
				every_country = {
					ma_military_init = yes
				}
			}
		}
	}

	# 核攻撃：ROOT は核を使った国
	on_nuke_drop = {
		effect = {
			ma_nuclear_strike_effect = yes
		}
	}
}
""")

    put("events/ma_military_events.txt", HEADER + """add_namespace = ma_military

# 核兵器を使った国への通知
country_event = {
	id = ma_military.1
	title = ma_military.1.t
	desc = ma_military.1.d
	is_triggered_only = yes

	option = {
		name = ma_military.1.a
	}
}
""")
    loc("ma_military.1.t", "核兵器の使用", "Use of Nuclear Weapons")
    loc("ma_military.1.d",
        "我が国は核兵器を使用した。世界はこの決断に衝撃を受けており、国内にも動揺が広がっている。国際社会の緊張は大きく高まるだろう。",
        "We have used nuclear weapons. The world is shocked by this decision, and unrest is spreading at home. International tensions will rise sharply.")
    loc("ma_military.1.a", "やむを得ない決断だった。", "It was a necessary decision.")


# ===========================================================================
# ドクトリン（陸・海・空 1本道 4段階）
# ===========================================================================

def gen_doctrines():
    folders = open(os.path.join(VAN, "doctrines/folders/doctrine_folders.txt"), encoding="utf-8-sig").read()
    i = folders.index("special_forces = {")
    a = folders.index("allowed", i)
    ab = folders.index("{", a)
    ae = find_close(folders, ab)
    folders = folders[:a] + "allowed = { always = no }" + folders[ae + 1:]
    put("common/doctrines/folders/doctrine_folders.txt",
        "# Millennium Age: バニラのコピー。特殊部隊のドクトリンは使わない\n" + folders)

    D = [
        dict(folder="land", xp="army", grand="ma_modern_land_warfare", track="ma_land_track", sub="ma_combined_arms",
             gicon="GFX_doctrine_mobile_warfare_medium",
             bg="GFX_grand_battleplan_bg", ticon="GFX_doctrine_milestone_infantry_land", tframe="GFX_doctrine_decor_land",
             mastery="\t\tmultiplier = 1.0\n\t\tcategories = { category_army }",
             gjan="近代陸戦", gen="Modern Land Warfare",
             gdja="歩兵・機甲・砲兵・航空を組み合わせて戦う、現代の陸戦の考え方。",
             gden="The modern approach to land warfare, combining infantry, armor, artillery and aviation.",
             tja="諸兵科連合", ten="Combined Arms",
             sja="統合作戦", sen="Joint Operations",
             sdja="陸軍の各兵科を一つの作戦の中で連携させる。",
             sden="Coordinates every branch of the army within a single operation.",
             gfx="\tplanning_speed = 0.10\n\tcategory_army = { max_organisation = 5 }\n"
                 "\tenable_tactic = tactic_unexpected_thrust\n\tenable_tactic = tactic_delay\n\tenable_tactic = tactic_overwhelming_fire\n",
             milestone="\t\t\tland_reinforce_rate = 0.02\n\t\t\tcategory_army = { breakthrough = 0.05 }\n",
             sfx="\tcategory_army = { defense = 0.05 }\n",
             rewards=[("network_centric", "ネットワーク中心の戦い", "Network-Centric Warfare",
                       "\t\t\tmax_planning = 0.05\n\t\t\tplanning_speed = 0.05\n"),
                      ("precision_fires", "精密火力", "Precision Fires",
                       "\t\t\tcategory_artillery = { soft_attack = 0.10 }\n"),
                      ("maneuver_warfare", "機動戦", "Maneuver Warfare",
                       "\t\t\tcategory_all_armor = { breakthrough = 0.10 }\n\t\t\tcategory_vehicle_infantry = { breakthrough = 0.05 }\n"),
                      ("professional_force", "職業軍", "Professional Force",
                       "\t\t\tcategory_army = { max_organisation = 5 }\n\t\t\texperience_gain_army_factor = 0.10\n")]),
        dict(folder="naval", xp="navy", grand="ma_modern_naval_warfare", track="ma_naval_track", sub="ma_sea_control",
             gicon="GFX_doctrine_fleet_in_being_medium",
             bg="GFX_fleet_in_being_bg", ticon="GFX_doctrine_milestone_ships_naval", tframe="GFX_doctrine_decor_naval",
             mastery="\t\tmultiplier = 2.0\n\t\tequipment = { capital_ship screen_ship submarine carrier }",
             gjan="近代海戦", gen="Modern Naval Warfare",
             gdja="空母・ミサイル艦・潜水艦を組み合わせて海を支配する、現代の海戦の考え方。",
             gden="The modern approach to naval warfare, combining carriers, missile ships and submarines to control the sea.",
             tja="艦隊運用", ten="Fleet Operations",
             sja="制海", sen="Sea Control",
             sdja="艦隊の各艦種を連携させ、海域を支配する。",
             sden="Coordinates every ship type to control the seas.",
             gfx="\tnaval_coordination = 0.10\n\tnavy_org_factor = 0.05\n",
             milestone="\t\t\tpositioning = 0.05\n",
             sfx="\tnavy_screen_attack_factor = 0.05\n",
             rewards=[("aegis_air_defense", "艦隊防空", "Fleet Air Defense",
                       "\t\t\tnavy_anti_air_attack_factor = 0.15\n"),
                      ("anti_ship_missiles", "対艦ミサイル", "Anti-Ship Missiles",
                       "\t\t\tnavy_capital_ship_attack_factor = 0.10\n"),
                      ("anti_submarine_warfare", "対潜戦", "Anti-Submarine Warfare",
                       "\t\t\tnavy_submarine_detection_factor = 0.10\n\t\t\tconvoy_escort_efficiency = 0.10\n"),
                      ("silent_service", "沈黙の艦隊", "Silent Service",
                       "\t\t\tnavy_submarine_attack_factor = 0.10\n")]),
        dict(folder="air", xp="air", grand="ma_modern_air_warfare", track="ma_air_track", sub="ma_air_dominance",
             gicon="GFX_doctrine_strategic_destruction_medium",
             bg="GFX_air_superiority_bg", ticon="GFX_doctrine_milestone_fighter_air", tframe="GFX_doctrine_decor_air",
             mastery="\t\tmultiplier = 8.0\n\t\tequipment = { fighter interceptor cas naval_bomber strategic_bomber }",
             gjan="近代航空戦", gen="Modern Air Warfare",
             gdja="精密誘導兵器と早期警戒機を使い、空を支配する現代の航空戦の考え方。",
             gden="The modern approach to air warfare, using precision-guided munitions and airborne early warning to rule the skies.",
             tja="航空作戦", ten="Air Operations",
             sja="航空優勢", sen="Air Dominance",
             sdja="敵の航空戦力を排除し、空を自由に使う。",
             sden="Eliminates the enemy's air power to use the skies freely.",
             gfx="\tair_mission_efficiency = 0.05\n",
             milestone="\t\t\tair_superiority_efficiency = 0.05\n",
             sfx="\tair_accidents_factor = -0.10\n",
             rewards=[("airborne_early_warning", "早期警戒", "Airborne Early Warning",
                       "\t\t\tair_superiority_efficiency = 0.10\n"),
                      ("precision_guided_munitions", "精密誘導兵器", "Precision-Guided Munitions",
                       "\t\t\tair_cas_efficiency = 0.10\n"),
                      ("strategic_strike", "戦略打撃", "Strategic Strike",
                       "\t\t\tair_strategic_bomber_bombing_factor = 0.10\n"),
                      ("pilot_training", "パイロット養成", "Pilot Training",
                       "\t\t\tair_ace_generation_chance_factor = 0.10\n\t\t\texperience_gain_air_factor = 0.10\n")]),
    ]
    tracks, grands, subs = [], [], []
    for d in D:
        tracks.append("""%s = {
	name = %s
	background = "%s"
	icon = "%s"
	icon_frame = "%s"
	mastery = {
%s
	}
}
""" % (d["track"], d["track"], d["bg"], d["ticon"], d["tframe"], d["mastery"]))
        grands.append("""%s = {
	folder = %s
	name = %s
	description = %s_desc
	icon = %s
	available = { always = yes }

	xp_cost = 100
	xp_type = %s

	ai_will_do = { base = 1 }

	tracks = {
		%s
	}

	# 効果
%s
	milestones = {
		{
%s		}
	}
}
""" % (d["grand"], d["folder"], d["grand"], d["grand"], d["gicon"], d["xp"], d["track"], d["gfx"], d["milestone"]))
        rw = "".join("\t\t%s = {\n%s\t\t}\n" % (r[0], r[3]) for r in d["rewards"])
        subs.append((d["folder"], """%s = {
	track = %s
	name = %s
	description = %s_desc
	icon = %s

	xp_cost = 50
	xp_type = %s

	available = { always = yes }
	ai_will_do = { base = 1 }

	# 効果
%s
	rewards = {
%s	}
}
""" % (d["sub"], d["track"], d["sub"], d["sub"], d["gicon"], d["xp"], d["sfx"], rw)))
        loc(d["grand"], d["gjan"], d["gen"])
        loc(d["grand"] + "_desc", d["gdja"], d["gden"])
        loc(d["track"], d["tja"], d["ten"])
        loc(d["sub"], d["sja"], d["sen"])
        loc(d["sub"] + "_desc", d["sdja"], d["sden"])
        for r in d["rewards"]:
            loc("%s_%s" % (d["sub"], r[0]), r[1], r[2])
            loc("%s_%s_desc" % (d["sub"], r[0]), r[1], r[2])
    put("common/doctrines/tracks/ma_doctrine_tracks.txt", HEADER + "\n".join(tracks))
    put("common/doctrines/grand_doctrines/ma_grand_doctrines.txt", HEADER + "\n".join(grands))
    for folder, text in subs:
        sf = {"land": "land", "naval": "sea", "air": "air"}[folder]
        put("common/doctrines/subdoctrines/%s/ma_%s_subdoctrines.txt" % (sf, folder), HEADER + text)


# ===========================================================================
# 軍事産業組織（汎用）
# ===========================================================================

MIOS = [
    dict(key="ma_small_arms_mio", icon="GFX_idea_generic_infantry_equipment_manufacturer_2",
         eq="ma_small_arms ma_support_equipment", rc="ma_cat_small_arms",
         ja="小火器メーカー", en="Small Arms Manufacturer",
         a=("soft_attack", 0.05, "GFX_generic_mio_trait_icon_soft_attack", "改良型照準器", "Improved Optics"),
         b=("defense", 0.05, "GFX_generic_mio_trait_icon_defense", "防弾装備", "Body Armor"),
         c=("ap_attack", 0.10, "GFX_generic_mio_trait_icon_ap_attack", "携帯対戦車火器", "Portable Anti-Tank Weapons")),
    dict(key="ma_armor_mio", icon="GFX_idea_generic_tank_manufacturer_1",
         eq="ma_light_tank ma_medium_tank ma_heavy_tank ma_ifv ma_vehicle", rc="ma_cat_armored_vehicles",
         ja="装甲車両メーカー", en="Armored Vehicle Manufacturer",
         a=("armor_value", 0.05, "GFX_generic_mio_trait_icon_armor_value", "複合装甲", "Composite Armor"),
         b=("maximum_speed", 0.05, "GFX_generic_mio_trait_icon_maximum_speed", "高出力エンジン", "High-Output Engine"),
         c=("hard_attack", 0.10, "GFX_generic_mio_trait_icon_hard_attack", "射撃統制装置", "Fire Control System")),
    dict(key="ma_artillery_mio", icon="GFX_idea_generic_artillery_manufacturer_2",
         eq="ma_field_artillery ma_sp_artillery ma_air_defense", rc="ma_cat_artillery",
         ja="火砲メーカー", en="Artillery Manufacturer",
         a=("soft_attack", 0.05, "GFX_generic_mio_trait_icon_soft_attack", "誘導砲弾", "Guided Shells"),
         b=("breakthrough", 0.05, "GFX_generic_mio_trait_icon_breakthrough", "自動装填", "Autoloader"),
         c=("air_attack", 0.10, "GFX_generic_mio_trait_icon_anti_air_attack", "防空レーダー", "Air Defense Radar")),
    dict(key="ma_aircraft_mio", icon="GFX_idea_generic_air_manufacturer_1",
         eq="ma_fighter ma_cas ma_bomber ma_transport_plane ma_helicopter", rc="ma_cat_land_aircraft ma_cat_rotorcraft",
         ja="航空機メーカー", en="Aircraft Manufacturer",
         a=("air_agility", 0.05, "GFX_generic_mio_trait_icon_air_agility", "フライ・バイ・ワイヤ", "Fly-by-Wire"),
         b=("air_range", 0.10, "GFX_generic_mio_trait_icon_naval_range", "空中給油", "Aerial Refueling"),
         c=("air_attack", 0.10, "GFX_generic_mio_trait_icon_air_ground_attack", "アクティブ・レーダー", "Active Radar")),
    dict(key="ma_naval_aircraft_mio", icon="GFX_idea_generic_air_manufacturer_3",
         eq="ma_carrier_fighter ma_carrier_attack", rc="ma_cat_carrier_aircraft",
         ja="艦上機メーカー", en="Carrier Aircraft Manufacturer",
         a=("reliability", 0.05, "GFX_generic_mio_trait_icon_reliability", "耐塩害設計", "Corrosion Resistance"),
         b=("air_agility", 0.05, "GFX_generic_mio_trait_icon_air_agility", "短距離離着陸", "Short Takeoff and Landing"),
         c=("naval_strike_attack", 0.10, "GFX_generic_mio_trait_icon_torpedo_attack", "空対艦ミサイル", "Air-to-Ship Missiles")),
    dict(key="ma_shipyard_mio", icon="GFX_idea_generic_naval_manufacturer_1",
         eq="ma_carrier ma_cruiser ma_destroyer ma_frigate ma_submarine",
         rc="ma_cat_large_surface ma_cat_small_surface ma_cat_submarine",
         ja="造船所", en="Shipyard",
         a=("naval_speed", 0.05, "GFX_generic_mio_trait_icon_maximum_speed", "統合電気推進", "Integrated Electric Propulsion"),
         b=("surface_detection", 0.10, "GFX_generic_mio_trait_icon_surface_detection", "多機能レーダー", "Multifunction Radar"),
         c=("naval_range", 0.10, "GFX_generic_mio_trait_icon_naval_range", "航続距離の延伸", "Extended Range")),
]


def gen_mio():
    out = [HEADER, "# 汎用の軍事産業組織。国固有のものは後から追加する\n\n"]
    for m in MIOS:
        k = m["key"]
        out.append("""%(k)s = {
	icon = %(icon)s
	allowed = { always = yes }

	equipment_type = { %(eq)s }
	research_categories = { %(rc)s }

	initial_trait = {
		name = %(k)s_initial
		equipment_bonus = {
			reliability = 0.03
		}
	}

	trait = {
		token = %(k)s_a
		name = %(k)s_a
		icon = %(ai)s
		position = { x = 0 y = 0 }
		equipment_bonus = { %(as)s = %(av)s }
	}
	trait = {
		token = %(k)s_b
		name = %(k)s_b
		icon = %(bi)s
		position = { x = 2 y = 0 }
		equipment_bonus = { %(bs)s = %(bv)s }
	}
	trait = {
		token = %(k)s_efficiency
		name = %(k)s_efficiency
		icon = GFX_generic_mio_trait_icon_efficiency_gain
		position = { x = 1 y = 1 }
		all_parents = { %(k)s_a %(k)s_b }
		production_bonus = {
			production_efficiency_gain_factor = 0.10
		}
	}
	trait = {
		token = %(k)s_c
		name = %(k)s_c
		icon = %(ci)s
		position = { x = 0 y = 2 }
		any_parent = { %(k)s_efficiency }
		equipment_bonus = { %(cs)s = %(cv)s }
	}
	trait = {
		token = %(k)s_cost
		name = %(k)s_cost
		icon = GFX_generic_mio_trait_icon_build_cost_ic
		position = { x = 2 y = 2 }
		any_parent = { %(k)s_efficiency }
		production_bonus = {
			production_cost_factor = -0.05
		}
	}
	trait = {
		token = %(k)s_mass
		name = %(k)s_mass
		icon = GFX_generic_mio_trait_icon_production_capacity
		special_trait_background = yes
		position = { x = 0 y = 3 }
		any_parent = { %(k)s_c %(k)s_cost }
		mutually_exclusive = { %(k)s_quality }
		production_bonus = {
			production_capacity_factor = 0.10
			production_cost_factor = -0.05
		}
	}
	trait = {
		token = %(k)s_quality
		name = %(k)s_quality
		icon = GFX_generic_mio_trait_icon_reliability
		special_trait_background = yes
		position = { x = 2 y = 3 }
		any_parent = { %(k)s_c %(k)s_cost }
		mutually_exclusive = { %(k)s_mass }
		equipment_bonus = {
			%(qual)s
		}
	}
}

""" % dict(k=k, icon=m["icon"], eq=m["eq"], rc=m["rc"],
           ai=m["a"][2], **{"as": m["a"][0]}, av=fmt(m["a"][1]),
           qual=("reliability = 0.05" if m["a"][0] == "reliability"
                 else "reliability = 0.05\n\t\t\t%s = %s" % (m["a"][0], fmt(m["a"][1]))),
           bi=m["b"][2], bs=m["b"][0], bv=fmt(m["b"][1]),
           ci=m["c"][2], cs=m["c"][0], cv=fmt(m["c"][1])))
        loc(k, m["ja"], m["en"])
        loc(k + "_initial", "標準化された生産", "Standardized Production")
        loc(k + "_a", m["a"][3], m["a"][4])
        loc(k + "_b", m["b"][3], m["b"][4])
        loc(k + "_c", m["c"][3], m["c"][4])
        loc(k + "_efficiency", "生産ラインの改善", "Production Line Improvements")
        loc(k + "_cost", "部品の共通化", "Common Components")
        loc(k + "_mass", "大量生産", "Mass Production")
        loc(k + "_quality", "品質重視", "Quality Focus")
    put("common/military_industrial_organization/organizations/ma_generic_mio.txt", "".join(out))

    # 装備グループ（バニラはバニラの装備を参照しているので置き換える）
    put("common/equipment_groups/ma_equipment_groups.txt", HEADER + """ma_eq_all_tanks = {
	equipment_type = { ma_light_tank ma_medium_tank ma_heavy_tank }
}
ma_eq_all_artillery = {
	equipment_type = { ma_field_artillery ma_sp_artillery }
}
ma_eq_all_surface_ships = {
	equipment_type = { ma_carrier ma_cruiser ma_destroyer ma_frigate }
}
""")


# ===========================================================================
# AI の師団テンプレート
# ===========================================================================

def gen_ai():
    put("common/ai_templates/ma_ai_templates.txt", HEADER + """ma_infantry_generic = {
	role = infantry
	upgrade_prio = { factor = 1 }

	ma_infantry_brigade = {
		upgrade_prio = { factor = 1 }
		target_template = {
			support = { ma_engineer = 1 ma_recon = 1 ma_air_defense_co = 1 ma_logistics = 1 }
			regiments = { ma_infantry = 6 ma_field_artillery_bn = 1 }
		}
	}
}

ma_armor_generic = {
	role = armor
	upgrade_prio = { factor = 2 }

	ma_armored_brigade = {
		upgrade_prio = { factor = 1 }
		target_template = {
			support = { ma_engineer = 1 ma_recon = 1 ma_air_defense_co = 1 ma_logistics = 1 ma_aviation = 1 }
			regiments = { ma_medium_armor = 4 ma_mechanized = 4 ma_sp_artillery_bn = 1 }
		}
	}
}

ma_garrison_generic = {
	role = garrison
	upgrade_prio = { factor = 0 }

	ma_garrison_brigade = {
		upgrade_prio = { factor = 1 }
		reinforce_prio = 0
		target_template = {
			regiments = { ma_infantry = 4 }
		}
	}
}

ma_marines_generic = {
	role = marines
	upgrade_prio = { factor = 1 }

	ma_marine_brigade = {
		upgrade_prio = { factor = 1 }
		target_template = {
			support = { ma_engineer = 1 ma_recon = 1 }
			regiments = { ma_marines = 6 }
		}
	}
}

ma_paratroopers_generic = {
	role = paratroopers
	upgrade_prio = { factor = 1 }

	ma_airborne_brigade = {
		upgrade_prio = { factor = 1 }
		target_template = {
			support = { ma_engineer = 1 ma_recon = 1 }
			regiments = { ma_airborne = 6 }
		}
	}
}

ma_mountaineers_generic = {
	role = mountaineers
	upgrade_prio = { factor = 1 }

	ma_special_forces_brigade = {
		upgrade_prio = { factor = 1 }
		target_template = {
			support = { ma_engineer = 1 ma_recon = 1 }
			regiments = { ma_special_forces = 6 }
		}
	}
}
""")


# ===========================================================================
# 特殊プロジェクト（使えなくする）
# ===========================================================================

def gen_special_projects():
    note = "# Millennium Age: 特殊プロジェクトは使わない（将来追加するかもしれない）。replace_path で中身を空にしている\n"
    put("common/special_projects/projects/ma_no_projects.txt", note)
    put("common/special_projects/prototype_rewards/ma_no_prototype_rewards.txt", note)


# ===========================================================================
# ローカライズ
# ===========================================================================

def gen_loc():
    seen = set()
    for lang, head, path in [("ja", "l_japanese:", "localisation/japanese/ma_military_l_japanese.yml"),
                             ("en", "l_english:", "localisation/english/ma_military_l_english.yml")]:
        lines = [head]
        keys = set()
        for k, v in LOC[lang]:
            if k in keys:
                raise ValueError("dup loc " + k)
            keys.add(k)
            v = v.replace('"', '\\"')
            lines.append(' %s:0 "%s"' % (k, v))
        FILES[path] = "﻿" + "\n".join(lines) + "\n"


def gen_script_enums():
    """バニラの script_enums.txt に、このmodの装備名を追加する（起動時のエラーログの警告を消すため）"""
    t = open(os.path.join(VAN, "script_enums.txt"), encoding="utf-8-sig").read()
    names = []
    for e in EQUIPMENT:
        names.append(e["key"])
        names += ["%s_1" % e["key"]] if e.get("single") else ["%s_%d" % (e["key"], y) for y in YEARS]
    anchor = "script_enum_equipment_bonus_type = {\n"
    t = t.replace(anchor, anchor + "\t# Millennium Age\n" + "".join("\t%s\n" % n for n in names), 1)
    put("common/script_enums.txt", "# Millennium Age: バニラのコピーにこのmodの装備名を追加（gen.py で生成）\n" + t)


def main():
    gen_equipment()
    gen_units()
    gen_tech()
    gen_ideas()
    gen_effects()
    gen_doctrines()
    gen_mio()
    gen_ai()
    gen_special_projects()
    from gui_gen import build_gui, build_tech_gfx
    put("interface/countrytechtreeview.gui", build_gui(os.path.join(VAN, "..", "interface")))
    put("interface/ma_military_technologies.gfx", build_tech_gfx(os.path.join(VAN, "..", "interface")))
    gen_script_enums()
    gen_loc()
    for p, t in FILES.items():
        full = os.path.join(OUT, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print("\n".join(sorted(FILES)))


main()
