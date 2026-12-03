# -*- coding: utf-8 -*-
"""Millennium Age 工業・工学研究のジェネレーター

使い方（Python 3）:
  python3 gen.py <modフォルダ> <HOI4のインストール先> <出力先フォルダ>

modフォルダから読むもの:
  history/countries（開始GDP ma_gdp_start）、history/states（人口＝manpower）、
  interface/countrytechtreeview.gui（tools/military_gen/gui_gen.py が作ったもの）
HOI4から読むもの:
  interface/Technologies.gfx（研究アイコンの画像の場所）

出力:
  common/technologies/ma_industry_tech.txt
  common/technologies/industry.txt（バニラの工業研究を無効にする空ファイル）
  interface/ma_industry_technologies.gfx
  interface/countrytechtreeview.gui（工業・工学フォルダを差し替えたもの）
  localisation/{japanese,english}/ma_industry_tech_l_*.yml
  history/countries/*.txt（末尾の ma_industry_tech ブロック。何度実行してもよい）

注意：tools/military_gen/gui_gen.py で研究画面を作り直したら、このスクリプトも実行し直す。
"""
import os, re, sys
from data import *

MOD, VAN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
LOC = {"japanese": [], "english": []}


def put(rel, text, bom=False):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))


def loc(k, ja, en):
    LOC["japanese"].append(' %s:0 "%s"' % (k, ja))
    LOC["english"].append(' %s:0 "%s"' % (k, en))


def fmt(v):
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return s


# ---------------------------------------------------------------------------
# 研究
# ---------------------------------------------------------------------------
def gen_tech():
    out = ["# Millennium Age: 工業・工学の研究（tools/industry_gen/gen.py で生成）\n",
           "# 系統ごとに1990〜2045年の5年ごとの世代。1つの世代の効果はどれも同じで、開始時に持っている世代の分も効く\n",
           "technologies = {\n"]
    for line in LINES:
        loc("ma_title_" + line["key"], line["ja"], line["en"])
        for i, y in enumerate(YEARS):
            t = tech_name(line["key"], y)
            b = ["\t%s = {" % t]
            for k, v in line["effects"]:
                b.append("\t\t%s = %s" % (k, fmt(v)))
            for x in line.get("extra", {}).get(y, []):
                b.append("\t\t" + x)
            if i + 1 < len(YEARS):
                b.append("\t\tpath = { leads_to_tech = %s research_cost_coeff = 1 }" % tech_name(line["key"], YEARS[i + 1]))
            b.append("\t\tresearch_cost = %s" % ("1" if y <= 2000 else "1.5"))
            b.append("\t\tstart_year = %d" % y)
            b.append("\t\tfolder = { name = %s position = { x = 0 y = %d } }" % (line["folder"], i * 2))
            b.append("\t\tcategories = { %s }" % " ".join(line["cats"]))
            b.append("\t\tai_will_do = {\n\t\t\tfactor = %d\n\t\t\tmodifier = { factor = 2 is_major = yes }\n\t\t}" % line["ai"])
            b.append("\t}")
            out.append("\n".join(b) + "\n")
            loc(t, "%s（%d年）" % (line["ja"], y), "%s (%d)" % (line["en"], y))
            loc(t + "_desc", line["desc_ja"], line["desc_en"])
    out.append("}\n")
    put("common/technologies/ma_industry_tech.txt", "".join(out))
    put("common/technologies/industry.txt",
        "# Millennium Age: バニラの工業研究を無効化するための空ファイル（同名で上書き。ma_industry_tech.txt に置き換え）\n"
        "technologies = {\n}\n")
    loc("ma_title_nuclear", NUCLEAR_TITLE[0], NUCLEAR_TITLE[1])
    for k, ja, en in CATEGORY_LOC:
        loc(k, ja, en)

    # スクリプトで数える効果（情報化 → 生産性成長率）。ma_finance_effects.txt から呼ぶ
    eff = ["# Millennium Age: 研究の有無から数える効果（tools/industry_gen/gen.py で生成）",
           "# 情報化の研究の生産性成長率（研究の modifier ma_growth_rate と同じ値）。国家財政のツールチップで国民精神などの補正と分けて表示するために数える",
           "ma_industry_tech_growth_calc = {",
           "\tset_variable = { ma_growth_it = 0 }"]
    for line in LINES:
        v = line.get("script_growth")
        if not v:
            continue
        for y in YEARS:
            eff.append("\tif = { limit = { has_tech = %s } add_to_variable = { ma_growth_it = %s } }" % (tech_name(line["key"], y), fmt(v)))
    eff.append("}")
    put("common/scripted_effects/ma_industry_tech_effects.txt", "\n".join(eff) + "\n")


# ---------------------------------------------------------------------------
# アイコン
# ---------------------------------------------------------------------------
def gen_gfx():
    src = open(os.path.join(VAN, "interface/Technologies.gfx"), encoding="utf-8-sig").read()
    tex = dict(re.findall(r'name\s*=\s*"GFX_(\w+)_medium"(?:[ \t]*#[^\n]*)?\s*texturefile\s*=\s*"([^"]+)"', src))
    out = ["# Millennium Age: 工業・工学の研究のアイコン（バニラの画像を流用。tools/industry_gen/gen.py で生成）",
           "spriteTypes = {"]
    for line in LINES:
        for i, y in enumerate(YEARS):
            icon = tech_icon(line, i)
            if icon not in tex:
                raise KeyError("バニラに画像がありません: " + icon)
            out.append('\tspriteType = {\n\t\tname = "GFX_%s_medium"\n\t\ttexturefile = "%s"\n\t}' % (tech_name(line["key"], y), tex[icon]))
    out.append("}")
    put("interface/ma_industry_technologies.gfx", "\n".join(out) + "\n")


# ---------------------------------------------------------------------------
# 研究画面
# ---------------------------------------------------------------------------
def find_close(t, o):
    d = 0
    for i in range(o, len(t)):
        if t[i] == "{":
            d += 1
        elif t[i] == "}":
            d -= 1
            if d == 0:
                return i
    raise ValueError("unbalanced")


def folder_block(t, name):
    i = t.index('name = "%s"' % name)
    s = t.rfind("containerWindowType", 0, i)
    return s, find_close(t, t.index("{", s))


FOLDER_TMPL = """containerWindowType = {
			name = "%(name)s"
			position = { x=0 y=47 }
			size = { width = 100%%%% height = 100%%%% }
			margin = { top = 13 left = 13 bottom = 24 right = 25}
			drag_scroll = { left middle }
			verticalScrollbar = "right_vertical_slider"
			horizontalScrollbar = "bottom_horizontal_slider"
			scroll_wheel_factor = 40

			background = {
				name = "Background"
				quadTextureSprite ="GFX_tiled_window_2b_border"
			}

			# Millennium Age: 工業・工学（tools/industry_gen/gen.py で生成）
			containerWindowType = {
				name = "techtree_stripes"
				position = { x= 0 y= 0 }
				size = {
					width = %(w)d height = %(h)d
					min = { width = 100%%%% height = 100%%%% }
				}
				clipping = no

				background = {
					name = "Background"
					quadTextureSprite ="GFX_techtree_stripes"
				}
			}
%(body)s
		}"""

YEAR_BOX = """			instantTextBoxType = {
				name = "ma_year_%(y)d"
				position = { x = 20 y = %(py)d }
				textureFile = ""
				font = "hoi_36header"
				borderSize = { x = 0 y = 4 }
				text = "%(y)d"
				maxWidth = 100
				maxHeight = 40
				format = left
			}"""

TITLE_BOX = """			instantTextBoxType = {
				name = "ma_title_%(key)s"
				position = { x = %(px)d y = %(py)d }
				textureFile = ""
				font = "hoi_20b"
				borderSize = { x = 0 y = 4 }
				text = "ma_title_%(key)s"
				maxWidth = %(w)d
				maxHeight = 40
				format = left
			}"""

GRID = """			gridboxtype = {
				name = "%(tree)s_tree"
				position = { x = %(px)d y = %(py)d }
				size = { width = %(w)d height = %(h)d }
				slotsize = { width = 70 height = 70 }
				format = "UP"
			}"""

HIGHLIGHT = """			iconType = {
				name = "%(name)s"
				spriteType = "GFX_tutorial_research_small_item_icon_glow"
				position = { x = %(px)d y = %(py)d }
				hide = yes
				alwaystransparent = yes
			}"""


def gen_gui():
    path = os.path.join(MOD, "interface/countrytechtreeview.gui")
    t = open(path, encoding="utf-8-sig").read()
    n = len(YEARS)
    for folder, highlights in [("industry_folder", ["highlight_industry_1", "highlight_industry_2"]),
                               ("electronics_folder", ["highlight_engineering_1"])]:
        cols = [(l["key"], tech_name(l["key"], YEARS[0])) for l in LINES if l["folder"] == folder]
        if folder == "electronics_folder":
            cols.append(("nuclear", NUCLEAR_TECH))
        body = []
        for i, y in enumerate(YEARS):
            body.append(YEAR_BOX % dict(y=y, py=GUI_TOP_Y + i * GUI_ROW_H + 20))
        for c, (key, first) in enumerate(cols):
            px = GUI_COL_X + c * GUI_COL_STEP
            body.append(TITLE_BOX % dict(key=key, px=px - 20, py=GUI_TOP_Y - 60, w=GUI_COL_STEP - 20))
            h = GUI_ROW_H if key == "nuclear" else n * GUI_ROW_H
            body.append(GRID % dict(tree=first, px=px, py=GUI_TOP_Y, w=GUI_COL_STEP - 20, h=h))
        for k, name in enumerate(highlights):
            body.append(HIGHLIGHT % dict(name=name, px=GUI_COL_X + k * GUI_COL_STEP, py=GUI_TOP_Y))
        s, e = folder_block(t, folder)
        new = FOLDER_TMPL % dict(name=folder, w=max(1400, GUI_COL_X + len(cols) * GUI_COL_STEP + 100),
                                 h=GUI_TOP_Y + n * GUI_ROW_H + 100, body="\n".join(body))
        pass
        t = t[:s] + new + t[e + 1:]
    if t.count('name = "ma_nuclear_weapons_tree"') != 1:
        raise ValueError("ma_nuclear_weapons_tree が1つではありません")
    put("interface/countrytechtreeview.gui", t, bom=open(path, "rb").read(3) == b"\xef\xbb\xbf")


# ---------------------------------------------------------------------------
# 開始時の研究（history）
# ---------------------------------------------------------------------------
BEGIN = "# >>> ma_industry_tech（自動生成：tools/industry_gen/gen.py）"
END = "# <<< ma_industry_tech"


def population():
    pop = {}
    d = os.path.join(MOD, "history/states")
    for f in os.listdir(d):
        s = open(os.path.join(d, f), encoding="utf-8-sig", errors="ignore").read()
        o = re.search(r"\bowner\s*=\s*(\w+)", s)
        m = re.search(r"\bmanpower\s*=\s*(\d+)", s)
        if o and m:
            pop[o.group(1)] = pop.get(o.group(1), 0) + int(m.group(1))
    return pop


def gen_history():
    src = os.path.join(MOD, "history/countries")
    pop = population()
    files = {}
    gdp = {}
    for f in sorted(os.listdir(src)):
        if not f.endswith(".txt"):
            continue
        raw = open(os.path.join(src, f), "rb").read()
        files[f] = raw
        m = re.search(rb"ma_gdp_start\s*=\s*([\d.]+)", raw)
        if m:
            gdp[f[:3]] = float(m.group(1))
    pc = {t: g * 1e9 / pop[t] for t, g in gdp.items() if pop.get(t)}
    front = max(v for t, v in pc.items() if gdp[t] >= 500)
    tiers = {}
    pat = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", re.S)
    for f, raw in files.items():
        tag = f[:3]
        if tag not in pc:
            if b"ma_gdp_start" not in raw and b"set_technology" not in raw:
                continue          # リリース用の国など、開始時に存在しない国
            upto = 1990
        else:
            r = pc[tag] / front
            upto = 2000 if r >= TIER_HIGH else (1995 if r >= TIER_MID else 1990)
        tiers[tag] = upto
        techs = [tech_name(l["key"], y) for l in LINES for y in YEARS if y <= upto]
        block = "\n".join([BEGIN, "# 開始時の工業・工学研究：%d年型まで（2000年の1人あたりGDPによる）" % upto,
                           "set_technology = {"] + ["\t%s = 1" % x for x in techs] + ["}", END]) + "\n"
        bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw.decode("utf-8-sig")
        if pat.search(text):
            text = pat.sub(lambda m: block, text)
        else:
            if not text.endswith("\n"):
                text += "\n"
            text += "\n" + block
        put("history/countries/" + f, text, bom=bom)
    return tiers


def main():
    gen_tech()
    gen_gfx()
    gen_gui()
    tiers = gen_history()
    for lang in LOC:
        put("localisation/%s/ma_industry_tech_l_%s.yml" % (lang, lang),
            "l_%s:\n" % lang + "\n".join(LOC[lang]) + "\n", bom=True)
    for y in (2000, 1995, 1990):
        print(y, len([t for t in tiers if tiers[t] == y]))


if __name__ == "__main__":
    main()
