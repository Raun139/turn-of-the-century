# -*- coding: utf-8 -*-
"""Millennium Age 工業・工学研究の定義（gen.py が読む）"""

YEARS = [1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025, 2030, 2035, 2040, 2045]

# 研究画面の並べ方（軍事と同じ縦並び。上から下へ1990→2045年、系統ごとに1列）
GUI_COL_X = 200
GUI_COL_STEP = 240
GUI_TOP_Y = 140
GUI_ROW_H = 140

# 系統
#  key: 研究のキーは ma_tech_<key>_<年>
#  effects: 1世代ごとの効果（どの世代も同じ。開始時に持っている世代の分も効く）
#  extra: 特定の世代だけに付ける行（建物の解禁など）
#  icons: バニラの研究アイコン（世代が進むと後ろの画像になる）
LINES = [
    dict(folder="industry_folder", key="construction", ja="建設技術", en="Construction Technology",
         cats=["industry", "construction_tech"], ai=3,
         effects=[("production_speed_buildings_factor", 0.04), ("industry_repair_factor", 0.05)],
         desc_ja="建設機械・工法・資材の進歩。全ての建物の建設速度が上がる。",
         desc_en="Advances in construction machinery, methods and materials. All buildings are built faster.",
         icons=["construction1", "construction2", "construction3", "construction4", "construction5"]),
    dict(folder="industry_folder", key="production", ja="生産技術", en="Production Technology",
         cats=["industry", "cat_production"], ai=2,
         effects=[("production_factory_max_efficiency_factor", 0.03),
                  ("production_factory_efficiency_gain_factor", 0.05),
                  ("equipment_conversion_speed", 0.05)],
         desc_ja="工作機械・自動化・生産管理の進歩。生産効率の上限と伸びが上がる。",
         desc_en="Advances in machine tools, automation and production management. Raises production efficiency cap and growth.",
         icons=["basic_machine_tools", "improved_machine_tools", "advanced_machine_tools",
                "assembly_line_production", "flexible_line", "streamlined_line"]),
    dict(folder="industry_folder", key="resources", ja="資源採掘・精製", en="Extraction and Refining",
         cats=["industry", "excavation_tech", "synth_resources"], ai=1,
         effects=[("local_resources_factor", 0.02), ("fuel_gain_factor", 0.05)],
         extra={1990: ["enable_building = { building = fuel_silo level = 3 }",
                       "enable_building = { building = synthetic_refinery level = 3 }"]},
         desc_ja="採掘・精製技術の進歩。州の資源の産出量と燃料の生産が増える。",
         desc_en="Advances in mining and refining. Increases resource output and fuel production.",
         icons=["excavation1", "fuel_refining", "excavation2", "fuel_refining2", "excavation3",
                "fuel_refining3", "excavation4", "fuel_refining4", "excavation5", "fuel_refining5"]),
    dict(folder="industry_folder", key="informatization", ja="情報化", en="Informatization",
         cats=["industry", "ma_cat_informatization"], ai=2,
         effects=[("ma_growth_rate", 0.001)],
         # 国家財政のツールチップで「情報化の研究」として分けて表示するため、研究の有無からも数える
         # （ma_finance_effects.txt が modifier@ma_growth_rate からこの分を差し引いて別の行にする）
         script_growth=0.001,
         desc_ja="企業や行政への情報技術の普及。生産性成長率が上がる。",
         desc_en="Spread of information technology through business and government. Raises productivity growth.",
         icons=["concentrated_industry", "concentrated_industry2", "concentrated_industry3",
                "concentrated_industry4", "concentrated_industry5"]),
    dict(folder="electronics_folder", key="computing", ja="計算機・IT", en="Computing and IT",
         cats=["electronics", "computing_tech"], ai=2,
         effects=[("research_speed_factor", 0.03)],
         desc_ja="計算機の性能と研究開発への活用。研究速度が上がる。",
         desc_en="Computing power and its use in research and development. Increases research speed.",
         icons=["mechanical_computing", "computing_machine", "improved_computing_machine", "advanced_computing_machine"]),
    dict(folder="electronics_folder", key="comms", ja="通信・ネットワーク", en="Communications and Networks",
         cats=["electronics", "ma_cat_comms"], ai=1,
         effects=[("coordination_bonus", 0.01), ("land_reinforce_rate", 0.01), ("command_power_gain_mult", 0.03)],
         desc_ja="通信網とネットワーク化された指揮。部隊の連携と指揮力の回復が良くなる。",
         desc_en="Communication networks and networked command. Improves coordination and command power gain.",
         icons=["radio", "improved_radio", "advanced_radio", "sp_physics_radio",
                "sp_physics_improved_radio", "sp_physics_advanced_radio"]),
    dict(folder="electronics_folder", key="crypto_sensor", ja="暗号・解読・センサー", en="Cryptology and Sensors",
         cats=["electronics", "encryption_tech", "decryption_tech", "radar_tech"], ai=1,
         effects=[("encryption_factor", 0.05), ("decryption_factor", 0.05),
                  ("static_anti_air_hit_chance_factor", 0.03)],
         extra={1990: ["enable_building = { building = radar_station level = 3 }"],
                1995: ["enable_building = { building = radar_station level = 4 }"],
                2000: ["enable_building = { building = radar_station level = 5 }"],
                2005: ["enable_building = { building = radar_station level = 6 }"]},
         desc_ja="暗号・解読とレーダーなどのセンサー。暗号化・解読が強くなり、レーダー基地を高いレベルまで建てられる。",
         desc_en="Cryptology and sensors such as radar. Stronger encryption and decryption, and higher radar station levels.",
         icons=["basic_encryption", "basic_decryption", "radio_detection", "improved_encryption",
                "improved_decryption", "cavity_magnatron", "centimetric_radar", "advanced_encryption",
                "advanced_decryption", "phased_array", "monopulse_radar"]),
]

# 研究画面の系統の見出し（フォルダ内の列の順）
FOLDER_NAMES = {"industry_folder": "工業", "electronics_folder": "工学"}

# 核兵器（tools/military_gen で定義）は工学フォルダの右端の列に置く
NUCLEAR_TECH = "ma_nuclear_weapons"
NUCLEAR_TITLE = ("核兵器", "Nuclear Weapons")


def tech_name(key, year):
    return "ma_tech_%s_%d" % (key, year)


def tech_icon(line, i):
    l = line["icons"]
    return l[min(len(l) - 1, i * len(l) // len(YEARS))]


# 開始時に持っている世代は、2000年の1人あたりGDP（最も豊かな国との比）で決める。
# 国家財政の発展段階と同じ境目（世界銀行の2000年の所得区分）：
#   24.5%以上（高所得）→ 2000年型まで、8〜24.5%（上位中所得）→ 1995年型まで、それ未満 → 1990年型
TIER_HIGH = 0.245
TIER_MID = 0.08

# 独自の研究カテゴリ（common/technology_tags/00_technology.txt に登録。研究ボーナスでまとめて指定するため）
CATEGORY_LOC = [
    ("ma_cat_informatization", "情報化", "Informatization"),
    ("ma_cat_comms", "通信・ネットワーク", "Communications and Networks"),
]
