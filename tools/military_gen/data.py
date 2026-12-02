# -*- coding: utf-8 -*-
"""Millennium Age 軍事システムの定義データ（ジェネレーター用）"""

YEARS = [1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025, 2030, 2035, 2040, 2045]

# 1世代ごとの伸び
STAT_STEP = 0.08   # 攻撃・防御など
COST_STEP = 0.04   # 生産コスト

# ---------------------------------------------------------------------------
# 研究の系統
# key, ja, en, folder, x
# ---------------------------------------------------------------------------
LINES = [
    ("small_arms",       "小火器・支援装備", "Small Arms & Support Equipment", "infantry_folder",  0),
    ("armored_vehicles", "装甲車両",         "Armored Vehicles",               "armour_folder",    0),
    ("artillery",        "火砲・防空",       "Artillery & Air Defense",        "artillery_folder", 0),
    ("rotorcraft",       "回転翼機",         "Rotorcraft",                     "support_folder",   0),
    ("large_surface",    "大型水上艦",       "Large Surface Combatants",       "naval_folder",     0),
    ("small_surface",    "小型水上艦",       "Small Surface Combatants",       "naval_folder",     1),
    ("submarine",        "潜水艦",           "Submarines",                     "naval_folder",     2),
    ("land_aircraft",    "陸上機",           "Land-Based Aircraft",            "air_techs_folder", 0),
    ("carrier_aircraft", "艦上機",           "Carrier Aircraft",               "air_techs_folder", 1),
]
# 研究画面：各系統の列の位置（ピクセル）。最後の数字は上の LINES の列番号
GUI_COL_X = 200        # 1列目の x
GUI_COL_STEP = 240     # 列の間隔
GUI_TOP_Y = 140        # 1990年型の y
GUI_ROW_H = 140        # 1世代の高さ（研究の y 2マス分 = 70px × 2）
# 列の間隔をフォルダごとに変える（艦船の研究は横幅が広い）
GUI_COL_STEP_BY_FOLDER = {"naval_folder": 370}
# 研究の少ないフォルダは横に並べる（左から右へ 1990→2045 年、装備ごとに1行）
HORIZONTAL_FOLDERS = ["infantry_folder", "support_folder"]
GUI_H_X = 280          # 横並びの 1990年型の x
GUI_H_STEP_SLOTS = 3   # 横並びの1世代の幅（マス。1マス70px）
GUI_H_TOP_Y = 120      # 横並びの1行目の y

# 研究のアイコン（バニラの画像を流用）。世代が進むにつれて、リストの後ろの画像を使う
TECH_ICONS = {
    "ma_small_arms": ["infantry_weapons1", "improved_infantry_weapons", "improved_infantry_weapons_2", "advanced_infantry_weapons", "advanced_infantry_weapons2"],
    "ma_support_equipment": ["support_weapons4"],
    "ma_vehicle": ["motorised_infantry", "motorized_equipment_1", "armored_car3"],
    "ma_ifv": ["mechanised_infantry", "mechanised_infantry2", "mechanised_infantry3"],
    "ma_light_tank": ["improved_light_tank", "advanced_light_tank"],
    "ma_medium_tank": ["advanced_medium_tank", "main_battle_tank", "generic_modern_tank"],
    "ma_heavy_tank": ["advanced_heavy_tank", "GER_main_battle_tank", "GER_main_battle_tank_2"],
    "ma_field_artillery": ["artillery3", "artillery4", "artillery5"],
    "ma_sp_artillery": ["rocket_artillery2", "rocket_artillery3", "rocket_artillery4", "motorized_rocket_unit"],
    "ma_air_defense": ["antiair3", "antiair4", "antiair5", "sam_missile_equipment"],
    "ma_helicopter": ["helicopter_equipment", "archetype_helicopter_equipment"],
    "ma_carrier": ["advanced_carrier", "modern_carrier"],
    "ma_cruiser": ["advanced_heavy_cruiser", "modern_heavy_cruiser", "modern_light_cruiser"],
    "ma_destroyer": ["advanced_destroyer", "modern_destroyer"],
    "ma_frigate": ["improved_destroyer", "semi_modern_destroyer"],
    "ma_submarine": ["advanced_submarine", "modern_submarine", "nuclear_missile_submarine"],
    "ma_fighter": ["jet_fighter1", "jet_fighter2", "supersonic_fighter1"],
    "ma_cas": ["CAS3", "jet_tactical_bomber1", "jet_tactical_bomber2", "jet_tactical_bomber3"],
    "ma_bomber": ["strategic_bomber3", "jet_strategic_bomber1"],
    "ma_transport_plane": ["transport_plane_equipment_2", "transport_plane_equipment_3"],
    "ma_carrier_fighter": ["fighter3", "jet_fighter1", "jet_fighter2"],
    "ma_carrier_attack": ["naval_bomber2", "naval_bomber3", "USA_cv_CAS3"],
}
NUCLEAR_ICON = "nukes"


def tech_icon(equip_key, i, n):
    """i 番目（0始まり）の世代のアイコン名。n は世代の数"""
    l = TECH_ICONS[equip_key]
    return l[min(len(l) - 1, i * len(l) // n)]


def tech_position(folder, i):
    """研究のフォルダ内の位置 (x, y)。i は世代の番号"""
    if folder in HORIZONTAL_FOLDERS:
        return i * GUI_H_STEP_SLOTS, 0
    return 0, i * 2

# ---------------------------------------------------------------------------
# 装備
# scaled: 世代ごとに伸びる能力値 / fixed: 固定の能力値
# ---------------------------------------------------------------------------
LAND = "interface_category_land"
ARMOR = "interface_category_armor"

EQUIPMENT = [
    # ---------------- 陸 ----------------
    dict(key="ma_small_arms", line="small_arms", ja="小火器", en="Small Arms",
         desc_ja="小銃・機関銃・携帯対戦車火器など、歩兵が持つ火器一式。",
         desc_en="Rifles, machine guns and portable anti-tank weapons carried by infantry.",
         type="infantry", picture="archetype_infantry_equipment", cat=LAND,
         fixed=dict(reliability=0.9, maximum_speed=4, hardness=0, armor_value=0, air_attack=0, lend_lease_cost=1),
         scaled=dict(defense=40, breakthrough=6, soft_attack=14, hard_attack=6, ap_attack=60),  # ap_attack: 携帯対戦車ミサイル込み。中戦車の装甲(70)に近い値
         cost=0.8, resources=dict(steel=2)),
    dict(key="ma_support_equipment", line="small_arms", ja="支援装備", en="Support Equipment",
         desc_ja="通信機材・工兵機材・対戦車ミサイルなど、支援中隊が使う装備。世代はなく、1種類だけ。",
         desc_en="Communications, engineering gear and anti-tank missiles used by support companies. Has a single model.",
         type="{ infantry motorized support }", picture="archetype_support_equipment", cat=LAND,
         fixed=dict(reliability=0.85, lend_lease_cost=1),
         scaled={}, cost=4, resources=dict(aluminium=1, steel=1), single=True),
    dict(key="ma_vehicle", line="armored_vehicles", ja="軍用車両", en="Military Vehicles",
         desc_ja="トラック・軽装甲車・高機動車など。自動車化歩兵・偵察・兵站が使う。",
         desc_en="Trucks, light armored cars and utility vehicles used by motorized infantry, recon and logistics.",
         type="motorized", picture="archetype_motorized_equipment", cat=LAND,
         fixed=dict(maximum_speed=14, reliability=0.85, hardness=0.15, lend_lease_cost=5, fuel_consumption=1.2, supply_truck="yes"),
         scaled=dict(breakthrough=5, defense=4),
         cost=3, resources=dict(rubber=1, steel=1)),
    dict(key="ma_ifv", line="armored_vehicles", ja="歩兵戦闘車", en="Infantry Fighting Vehicle",
         desc_ja="歩兵を乗せて戦う装甲車両（BMP、ブラッドレーなど）。機械化歩兵が使う。",
         desc_en="Armored vehicles that carry and fight alongside infantry (BMP, Bradley). Used by mechanized infantry.",
         type="mechanized", picture="archetype_motorized_equipment", cat=LAND,
         fixed=dict(maximum_speed=10, reliability=0.85, hardness=0.7, air_attack=0, lend_lease_cost=5, fuel_consumption=2.4, supply_truck="no"),
         scaled=dict(defense=30, breakthrough=8, armor_value=25, soft_attack=5, hard_attack=8, ap_attack=50),  # 対戦車ミサイル搭載
         cost=10, resources=dict(steel=2, rubber=1)),
    dict(key="ma_light_tank", line="armored_vehicles", ja="軽戦車", en="Light Tank",
         desc_ja="軽戦車・空挺戦車・装輪戦闘車（M8 AGS、PT-76、チェンタウロなど）。速くて安いが打たれ弱い。",
         desc_en="Light, airborne and wheeled tanks (M8 AGS, PT-76, Centauro). Fast and cheap but vulnerable.",
         type="armor", picture="archetype_light_tank_equipment", cat=ARMOR,
         fixed=dict(maximum_speed=12, reliability=0.85, hardness=0.8, air_attack=0, lend_lease_cost=8, fuel_consumption=2.5),
         scaled=dict(defense=12, breakthrough=30, armor_value=40, soft_attack=18, hard_attack=20, ap_attack=60),
         cost=10, resources=dict(steel=2, chromium=1)),
    dict(key="ma_medium_tank", line="armored_vehicles", ja="中戦車", en="Medium Tank",
         desc_ja="40t台までの主力戦車（T-72、T-90、96式など）。数をそろえやすい。",
         desc_en="Main battle tanks up to the 40-tonne class (T-72, T-90, Type 96). Easy to field in numbers.",
         type="armor", picture="archetype_medium_tank_equipment", cat=ARMOR,
         fixed=dict(maximum_speed=10, reliability=0.85, hardness=0.9, air_attack=0, lend_lease_cost=10, fuel_consumption=3),
         scaled=dict(defense=18, breakthrough=45, armor_value=70, soft_attack=24, hard_attack=32, ap_attack=90),
         cost=15, resources=dict(steel=3, chromium=1)),
    dict(key="ma_heavy_tank", line="armored_vehicles", ja="重戦車", en="Heavy Tank",
         desc_ja="50t以上の重い主力戦車（M1A2、レオパルト2、チャレンジャー2など）。強いが高価で遅い。",
         desc_en="Main battle tanks of 50 tonnes and above (M1A2, Leopard 2, Challenger 2). Powerful but costly and slow.",
         type="armor", picture="archetype_heavy_tank_equipment", cat=ARMOR,
         fixed=dict(maximum_speed=8, reliability=0.8, hardness=0.95, air_attack=0, lend_lease_cost=12, fuel_consumption=4),
         scaled=dict(defense=25, breakthrough=55, armor_value=95, soft_attack=28, hard_attack=40, ap_attack=120),
         cost=22, resources=dict(steel=4, chromium=2)),
    dict(key="ma_field_artillery", line="artillery", ja="野戦砲", en="Field Artillery",
         desc_ja="車両で引っぱる牽引式の砲。安いが移動と展開が遅い。",
         desc_en="Towed guns. Cheap, but slow to move and deploy.",
         type="{ artillery infantry }", picture="archetype_artillery_equipment", cat=LAND,
         fixed=dict(maximum_speed=4, reliability=0.85, hardness=0, armor_value=0, air_attack=0, lend_lease_cost=4),
         scaled=dict(defense=12, breakthrough=12, soft_attack=32, hard_attack=4, ap_attack=8),
         cost=4, resources=dict(tungsten=1, steel=2)),
    dict(key="ma_sp_artillery", line="artillery", ja="自走砲", en="Self-Propelled Artillery",
         desc_ja="車体に砲を載せた火砲。多連装ロケットを含む。高価だが速く、反撃を避けやすい。",
         desc_en="Guns mounted on vehicles, including multiple rocket launchers. Costly but fast and hard to counter-fire.",
         type="artillery", picture="archetype_artillery_equipment", cat=LAND,
         fixed=dict(maximum_speed=10, reliability=0.85, hardness=0.6, air_attack=0, lend_lease_cost=6, fuel_consumption=2),
         scaled=dict(defense=10, breakthrough=14, armor_value=20, soft_attack=36, hard_attack=5, ap_attack=10),
         cost=9, resources=dict(tungsten=1, steel=2)),
    dict(key="ma_air_defense", line="artillery", ja="防空システム", en="Air Defense System",
         desc_ja="対空砲と地対空ミサイル。",
         desc_en="Anti-aircraft guns and surface-to-air missiles.",
         type="{ anti_air infantry }", picture="archetype_anti_air_equipment", cat=LAND,
         fixed=dict(maximum_speed=4, reliability=0.85, hardness=0, armor_value=0, lend_lease_cost=3),
         scaled=dict(defense=5, breakthrough=1, soft_attack=2, hard_attack=6, ap_attack=30, air_attack=30),
         cost=6, resources=dict(steel=1, aluminium=1)),
    dict(key="ma_helicopter", line="rotorcraft", ja="ヘリコプター", en="Helicopter",
         desc_ja="攻撃ヘリと輸送ヘリ。航空中隊が地上部隊の装備として使う。",
         desc_en="Attack and transport helicopters, used by aviation companies as ground-unit equipment.",
         type="{ infantry motorized support }", picture="archetype_helicopter_equipment", cat=LAND,
         fixed=dict(maximum_speed=10, reliability=0.75, hardness=0.4, lend_lease_cost=3, fuel_consumption=1.8),
         scaled=dict(defense=8, breakthrough=12, armor_value=6, soft_attack=10, hard_attack=8, ap_attack=20),
         cost=12, resources=dict(aluminium=2, steel=1)),

    # ---------------- 海 ----------------
    dict(key="ma_carrier", line="large_surface", ja="空母", en="Aircraft Carrier",
         desc_ja="艦上機を載せる主力艦。",
         desc_en="Capital ship that carries carrier aircraft.",
         type="carrier", sprite="carrier", cat="interface_category_capital_ships", naval=True,
         fixed=dict(reliability=0.85, naval_speed=30, naval_range=8000, carrier_size=6, lg_attack=0, lg_armor_piercing=0,
                    torpedo_attack=0, fuel_consumption=20, max_strength=150),
         scaled=dict(anti_air_attack=30, armor_value=10, surface_detection=40, sub_detection=5),
         inverse=dict(surface_visibility=40),
         cost=6000, manpower=3000, resources=dict(steel=5, aluminium=3)),
    dict(key="ma_cruiser", line="large_surface", ja="巡洋艦", en="Cruiser",
         desc_ja="大型のミサイル艦（タイコンデロガ級、スラヴァ級、キーロフ級など）。主力艦。",
         desc_en="Large missile ships (Ticonderoga, Slava and Kirov classes). Capital ship.",
         type="capital_ship", sprite="heavy_cruiser", cat="interface_category_capital_ships", naval=True,
         fixed=dict(reliability=0.85, naval_speed=30, naval_range=6000, fuel_consumption=10, max_strength=60),
         scaled=dict(lg_attack=20, lg_armor_piercing=20, hg_attack=30, hg_armor_piercing=30, torpedo_attack=20,
                     sub_attack=10, anti_air_attack=30, armor_value=10, surface_detection=50, sub_detection=20),
         inverse=dict(surface_visibility=20),
         cost=2500, manpower=800, resources=dict(steel=4, aluminium=1)),
    dict(key="ma_destroyer", line="small_surface", ja="駆逐艦", en="Destroyer",
         desc_ja="艦隊防空と対潜を担う護衛艦。",
         desc_en="Screen ship responsible for fleet air defense and anti-submarine warfare.",
         type="screen_ship", sprite="destroyer", cat="interface_category_screen_ships", naval=True,
         fixed=dict(reliability=0.85, naval_speed=31, naval_range=5000, fuel_consumption=6, max_strength=40),
         scaled=dict(lg_attack=15, lg_armor_piercing=15, torpedo_attack=15, sub_attack=20, anti_air_attack=25,
                     armor_value=6, surface_detection=40, sub_detection=25),
         inverse=dict(surface_visibility=15),
         cost=1500, manpower=350, resources=dict(steel=2, aluminium=1)),
    dict(key="ma_frigate", line="small_surface", ja="フリゲート", en="Frigate",
         desc_ja="小型の護衛艦。コルベットを含む。安くて数をそろえやすい。",
         desc_en="Small screen ship, including corvettes. Cheap and easy to build in numbers.",
         type="screen_ship", sprite="destroyer", cat="interface_category_screen_ships", naval=True,
         fixed=dict(reliability=0.85, naval_speed=28, naval_range=4000, fuel_consumption=4, max_strength=25),
         scaled=dict(lg_attack=8, lg_armor_piercing=10, torpedo_attack=6, sub_attack=22, anti_air_attack=12,
                     armor_value=4, surface_detection=30, sub_detection=25),
         inverse=dict(surface_visibility=12),
         cost=700, manpower=200, resources=dict(steel=1)),
    dict(key="ma_submarine", line="submarine", ja="潜水艦", en="Submarine",
         desc_ja="原子力潜水艦と通常型潜水艦。",
         desc_en="Nuclear and conventional submarines.",
         type="submarine", sprite="submarine", cat="interface_category_other_ships", naval=True,
         fixed=dict(reliability=0.85, naval_speed=22, naval_range=10000, fuel_consumption=4, max_strength=25, armor_value=0),
         scaled=dict(torpedo_attack=30, sub_attack=6, surface_detection=15, sub_detection=10),
         inverse=dict(sub_visibility=8),
         cost=1200, manpower=120, resources=dict(steel=2)),

    # ---------------- 空 ----------------
    dict(key="ma_fighter", line="land_aircraft", ja="戦闘機", en="Fighter",
         desc_ja="制空と迎撃を行う。",
         desc_en="Performs air superiority and interception.",
         type="{ fighter interceptor }", picture="archetype_fighter_equipment", sprite="jet_plane", air=True,
         icon_frame=1, overview=1,
         fixed=dict(air_superiority=1, reliability=0.85, naval_strike_targetting=10, lend_lease_cost=8, fuel_consumption=0.5),
         scaled=dict(air_range=1500, maximum_speed=1800, air_agility=70, air_attack=40, air_defence=20,
                     naval_strike_attack=2, surface_detection=10, sub_detection=2),
         speed_slow=True, cost=60, manpower=20, resources=dict(aluminium=3, rubber=1)),
    dict(key="ma_cas", line="land_aircraft", ja="近接航空支援機", en="Close Air Support Aircraft",
         desc_ja="地上部隊を空から支援する攻撃機（A-10、Su-25など）。",
         desc_en="Attack aircraft supporting ground forces (A-10, Su-25).",
         type="cas", picture="archetype_CAS_equipment", sprite="light_plane", air=True,
         icon_frame=2, overview=2,
         fixed=dict(air_superiority=0, reliability=0.85, naval_strike_targetting=10, lend_lease_cost=8, fuel_consumption=0.4),
         scaled=dict(air_range=1000, maximum_speed=900, air_agility=40, air_attack=10, air_defence=25,
                     air_ground_attack=40, naval_strike_attack=6, surface_detection=10, sub_detection=2),
         speed_slow=True, cost=45, manpower=20, resources=dict(aluminium=3, rubber=1)),
    dict(key="ma_bomber", line="land_aircraft", ja="爆撃機", en="Bomber",
         desc_ja="戦略爆撃・港湾攻撃・核攻撃を行う大型機。",
         desc_en="Large aircraft for strategic bombing, port strikes and nuclear strikes.",
         type="strategic_bomber", picture="archetype_strat_bomber_equipment", sprite="heavy_plane", air=True,
         icon_frame=11, overview=5,
         fixed=dict(air_superiority=0.01, reliability=0.85, naval_strike_targetting=0.6, lend_lease_cost=12, fuel_consumption=1.5),
         scaled=dict(air_range=6000, maximum_speed=1100, air_agility=25, air_attack=5, air_defence=40,
                     air_bombing=60, naval_strike_attack=4, surface_detection=10, sub_detection=2),
         speed_slow=True, cost=150, manpower=50, resources=dict(aluminium=4, rubber=2)),
    dict(key="ma_transport_plane", line="land_aircraft", ja="輸送機", en="Transport Plane",
         desc_ja="空挺降下と空輸補給を行う。",
         desc_en="Performs paradrops and air supply.",
         type="air_transport", picture="archetype_strat_bomber_equipment", sprite="medium_plane", air=True,
         icon_frame=12, overview=6, missions=["paradrop", "air_supply"],
         fixed=dict(air_superiority=0, reliability=0.85, naval_strike_attack=0, naval_strike_targetting=0, fuel_consumption=1.0),
         scaled=dict(air_range=4000, maximum_speed=700, air_agility=10, air_defence=20),
         speed_slow=True, cost=40, manpower=40, resources=dict(aluminium=3, rubber=2)),
    dict(key="ma_carrier_fighter", line="carrier_aircraft", ja="艦上戦闘機", en="Carrier Fighter",
         desc_ja="空母に載せる戦闘機。制空と迎撃を行う。",
         desc_en="Carrier-based fighter for air superiority and interception.",
         type="{ fighter interceptor }", ai_type="cv_fighter", picture="archetype_fighter_equipment", sprite="jet_plane", air=True,
         icon_frame=1, overview=1,
         fixed=dict(air_superiority=1, reliability=0.85, naval_strike_targetting=10, lend_lease_cost=8, fuel_consumption=0.5),
         scaled=dict(air_range=1200, maximum_speed=1700, air_agility=65, air_attack=36, air_defence=20,
                     naval_strike_attack=3, surface_detection=12, sub_detection=3),
         speed_slow=True, cost=65, manpower=20, resources=dict(aluminium=3, rubber=1)),
    dict(key="ma_carrier_attack", line="carrier_aircraft", ja="艦上攻撃機", en="Carrier Attack Aircraft",
         desc_ja="空母に載せる攻撃機。対艦攻撃と近接航空支援を行う。",
         desc_en="Carrier-based attack aircraft for anti-ship strikes and close air support.",
         type="{ naval_bomber cas }", ai_type="cv_naval_bomber", picture="archetype_CAS_equipment", sprite="light_plane", air=True,
         icon_frame=3, overview=3,
         fixed=dict(air_superiority=0, reliability=0.85, naval_strike_targetting=4, lend_lease_cost=8, fuel_consumption=0.5),
         scaled=dict(air_range=1100, maximum_speed=1100, air_agility=40, air_attack=10, air_defence=22,
                     air_ground_attack=25, naval_strike_attack=20, surface_detection=15, sub_detection=5),
         speed_slow=True, cost=55, manpower=20, resources=dict(aluminium=3, rubber=1)),
]

# ---------------------------------------------------------------------------
# 研究で解禁する部隊（1990年型の研究で解禁）
# ---------------------------------------------------------------------------
# 研究は装備ごとに分ける（研究名 ma_tech_<装備名から ma_ を除いたもの>_<年>）。
# 1990年型の研究で解禁する部隊・装備
EQUIP_SUBUNITS = {
    "ma_small_arms": ["ma_infantry", "ma_airborne", "ma_marines", "ma_special_forces"],
    "ma_support_equipment": ["ma_engineer"],
    "ma_vehicle": ["ma_motorized", "ma_recon", "ma_logistics"],
    "ma_ifv": ["ma_mechanized"],
    "ma_light_tank": ["ma_light_armor"],
    "ma_medium_tank": ["ma_medium_armor"],
    "ma_heavy_tank": ["ma_heavy_armor"],
    "ma_field_artillery": ["ma_field_artillery_bn"],
    "ma_sp_artillery": ["ma_sp_artillery_bn"],
    "ma_air_defense": ["ma_air_defense_co"],
    "ma_helicopter": ["ma_aviation"],
    "ma_carrier": ["ma_cv"],
    "ma_cruiser": ["ma_ca"],
    "ma_destroyer": ["ma_dd"],
    "ma_frigate": ["ma_ff"],
    "ma_submarine": ["ma_ss"],
    "ma_fighter": ["ma_fighter_wing"],
    "ma_cas": ["ma_cas_wing"],
    "ma_bomber": ["ma_bomber_wing"],
    "ma_transport_plane": ["ma_transport_wing"],
    "ma_carrier_fighter": ["ma_cv_fighter_wing"],
    "ma_carrier_attack": ["ma_cv_attack_wing"],
}
# 1990年型の研究でいっしょに解禁する、バニラから残す装備
EQUIP_EXTRA = {
    "ma_support_equipment": ["convoy_1", "train_equipment_1"],
}


def tech_name(equip_key, year):
    """装備の研究名。世代のない装備（支援装備）は年を付けない"""
    base = "ma_tech_" + equip_key[3:]
    return base if year is None else "%s_%d" % (base, year)


def equip_years(e):
    return [None] if e.get("single") else YEARS


def line_folder(line):
    for l in LINES:
        if l[0] == line:
            return l[3]


def folder_columns():
    """フォルダごとの列の並び（EQUIPMENT の順）: {folder: [equip, ...]}"""
    cols = {}
    for e in EQUIPMENT:
        cols.setdefault(line_folder(e["line"]), []).append(e)
    return cols


# ---------------------------------------------------------------------------
# 部隊の日英名
# ---------------------------------------------------------------------------
SUBUNIT_LOC = {
    "ma_infantry": ("歩兵", "Infantry", "小火器を持つ基本の歩兵大隊。", "The basic infantry battalion armed with small arms."),
    "ma_motorized": ("自動車化歩兵", "Motorized Infantry", "軍用車両で移動する歩兵大隊。", "Infantry battalion moving in military vehicles."),
    "ma_mechanized": ("機械化歩兵", "Mechanized Infantry", "歩兵戦闘車に乗って戦う歩兵大隊。", "Infantry battalion fighting from infantry fighting vehicles."),
    "ma_light_armor": ("軽戦車", "Light Armor", "軽戦車の大隊。速いが打たれ弱い。", "Light tank battalion. Fast but vulnerable."),
    "ma_medium_armor": ("中戦車", "Medium Armor", "中戦車の大隊。", "Medium tank battalion."),
    "ma_heavy_armor": ("重戦車", "Heavy Armor", "重戦車の大隊。強力だが遅い。", "Heavy tank battalion. Powerful but slow."),
    "ma_field_artillery_bn": ("野戦砲", "Field Artillery", "牽引式の砲の大隊。安いが遅い。", "Towed artillery battalion. Cheap but slow."),
    "ma_sp_artillery_bn": ("自走砲", "Self-Propelled Artillery", "自走砲と多連装ロケットの大隊。機甲部隊についていける。", "Self-propelled gun and rocket battalion able to keep up with armor."),
    "ma_airborne": ("空挺", "Airborne", "空から降下できる歩兵大隊。", "Infantry battalion able to paradrop."),
    "ma_marines": ("海兵", "Marines", "上陸作戦が得意な歩兵大隊。", "Infantry battalion specialized in amphibious assaults."),
    "ma_special_forces": ("特殊部隊", "Special Forces", "山岳や悪地形での戦いが得意な精鋭大隊。", "Elite battalion skilled in mountains and rough terrain."),
    "ma_recon": ("偵察", "Recon", "偵察を行い、戦術の選択を有利にする。", "Scouts ahead and improves tactic selection."),
    "ma_engineer": ("工兵", "Engineers", "渡河・塹壕・防御を助ける。", "Helps with river crossings, entrenchment and defense."),
    "ma_air_defense_co": ("防空", "Air Defense", "敵の航空機から部隊を守る。", "Protects the division from enemy aircraft."),
    "ma_aviation": ("航空", "Aviation", "攻撃ヘリと輸送ヘリの中隊。", "Company of attack and transport helicopters."),
    "ma_logistics": ("兵站", "Logistics", "補給の消費を減らす。", "Reduces supply consumption."),
    "ma_cv": ("空母", "Aircraft Carrier", "艦上機を載せる主力艦。", "Capital ship carrying aircraft."),
    "ma_ca": ("巡洋艦", "Cruiser", "大型のミサイル艦。", "Large missile ship."),
    "ma_dd": ("駆逐艦", "Destroyer", "艦隊防空と対潜を担う護衛艦。", "Screen ship for fleet air defense and ASW."),
    "ma_ff": ("フリゲート", "Frigate", "小型の護衛艦。", "Small screen ship."),
    "ma_ss": ("潜水艦", "Submarine", "敵の艦船と輸送船を攻撃する。", "Attacks enemy ships and convoys."),
    "ma_fighter_wing": ("戦闘機", "Fighter", "制空と迎撃を行う航空団。", "Air wing for air superiority and interception."),
    "ma_cas_wing": ("近接航空支援機", "Close Air Support", "地上部隊を支援する航空団。", "Air wing supporting ground forces."),
    "ma_bomber_wing": ("爆撃機", "Bomber", "戦略爆撃・港湾攻撃・核攻撃を行う航空団。", "Air wing for strategic bombing, port strikes and nuclear strikes."),
    "ma_transport_wing": ("輸送機", "Transport Plane", "空挺降下と空輸補給を行う航空団。", "Air wing for paradrops and air supply."),
    "ma_cv_fighter_wing": ("艦上戦闘機", "Carrier Fighter", "空母に載せる戦闘機の航空団。", "Carrier-based fighter wing."),
    "ma_cv_attack_wing": ("艦上攻撃機", "Carrier Attack Aircraft", "空母に載せる攻撃機の航空団。", "Carrier-based attack wing."),
}

# ---------------------------------------------------------------------------
# 開始時の世代（2000年1月）
# ---------------------------------------------------------------------------
ALL_LINES = [l[0] for l in LINES]
TIER1 = ["USA", "SOV", "ENG", "FRA", "GER"]                   # 2000年型まで（すべて）
TIER2 = ["JAP", "KOR", "CHI", "ISR", "ITA"]                   # 2000年型まで（一部）
TIER2_2000 = ["small_arms", "armored_vehicles", "artillery", "rotorcraft", "small_surface", "land_aircraft"]
TIER3 = ["PRC", "RAJ", "TUR"]                                 # 1995年型まで（一部2000年型）
TIER3_2000 = ["small_arms"]
# それ以外の国：1990年型

# 兵役法
VOLUNTEER = ["USA", "ENG", "JAP", "CAN", "AST", "NZL", "HOL", "BEL", "IRE", "LUX"]
UNIVERSAL = ["ISR", "NKO"]

# 核兵器（決定済み）
NUKES = {"USA": 30, "SOV": 30, "ENG": 5, "FRA": 5, "PRC": 5, "RAJ": 2, "PAK": 2, "ISR": 2}
