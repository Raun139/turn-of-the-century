# -*- coding: utf-8 -*-
"""研究画面（interface/countrytechtreeview.gui）を生成する。
研究ツリーは、GUI に「<最初の研究>_tree」という gridbox がないと表示されない。
バニラの GUI をコピーして、軍事系フォルダの年表示・見出しを差し替え、gridbox を足す。
"""
import os, re
from data import *

YEAR_BOX = """			instantTextBoxType = {
				name = "ma_year_%(y)d"
				position = { x = %(px)d y = %(py)d }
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
				text = "%(text)s"
				maxWidth = %(w)d
				maxHeight = 40
				format = left
			}"""

GRID = """			gridboxtype = {
				name = "%(tree)s"
				position = { x = %(px)d y = %(py)d }
				size = { width = %(w)d height = %(h)d }
				slotsize = { width = 70 height = 70 }
				format = "%(fmt)s"
			}"""


def find_close(text, open_idx):
    depth = 0
    for i in range(open_idx, len(text)):
        c = text[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
    raise ValueError("unbalanced")


def gui_block(t, name):
    i = t.index('name = "%s"' % name)
    s = t.rfind("{", 0, i)
    return s, find_close(t, s)


def strip_containers(seg, prefix):
    """名前が prefix で始まる containerWindowType（バニラの背景の枠など）を取り除く"""
    while True:
        i = seg.find('name = "%s' % prefix)
        if i < 0:
            return seg
        st = seg.rfind("containerWindowType", 0, i)
        o = seg.index("{", st)
        c = find_close(seg, o)
        end = c + 1
        if seg[end:end + 1] == "\n":
            end += 1
        seg = seg[:st] + seg[end:]


def set_stripes(seg, w, h):
    ss = seg.find('name = "techtree_stripes"')
    if ss < 0:
        return seg
    sub = seg[ss:]
    sub = re.sub(r"width = \d+", "width = %d" % w, sub, count=1)
    sub = re.sub(r"height = \d+", "height = %d" % h, sub, count=1)
    return seg[:ss] + sub


def build_gui(van_interface_dir):
    t = open(os.path.join(van_interface_dir, "countrytechtreeview.gui"), encoding="utf-8-sig").read()
    folders = folder_columns()
    n = len(YEARS)
    for folder, lines in folders.items():
        s, e = gui_block(t, folder)
        seg = t[s:e + 1]
        # バニラの年表示（4桁の数字）と見出し（*_TITLE_*）を空にし、背景の枠を取り除く
        seg = re.sub(r'text = "\d{4}"', 'text = ""', seg)
        seg = re.sub(r'text = "[A-Z_]*TITLE[A-Z_]*"', 'text = ""', seg)
        seg = strip_containers(seg, "tiled_research_bg")
        add = ["", "\t\t\t# Millennium Age"]
        if folder in HORIZONTAL_FOLDERS:
            # 横並び：左から右へ 1990→2045 年。装備ごとに1行
            step = GUI_H_STEP_SLOTS * 70
            seg = set_stripes(seg, max(1400, GUI_H_X + n * step + 100), max(800, GUI_H_TOP_Y + len(lines) * GUI_ROW_H + 200))
            for i, y in enumerate(YEARS):
                add.append(YEAR_BOX % dict(y=y, px=GUI_H_X + i * step + 20, py=GUI_H_TOP_Y - 70))
            for row, eq in enumerate(lines):
                py = GUI_H_TOP_Y + row * GUI_ROW_H
                key = eq["key"][3:]
                add.append(TITLE_BOX % dict(key=key, text="ma_title_" + key, px=20, py=py + 15, w=150))
                add.append(GRID % dict(tree=tech_name(eq["key"], equip_years(eq)[0]) + "_tree",
                                       px=GUI_H_X - 50, py=py, w=step, h=GUI_ROW_H, fmt="UP"))
                # 注意：format = "UP" の gridbox は、中身を横方向の中央に置く。幅を1世代分にして1990年型の位置を合わせる
        else:
            # 縦並び：上から下へ 1990→2045 年。装備ごとに1列
            cs = GUI_COL_STEP_BY_FOLDER.get(folder, GUI_COL_STEP)
            seg = set_stripes(seg, max(1400, GUI_COL_X + len(lines) * cs + 100), GUI_TOP_Y + n * GUI_ROW_H + 100)
            for i, y in enumerate(YEARS):
                add.append(YEAR_BOX % dict(y=y, px=20, py=GUI_TOP_Y + i * GUI_ROW_H + 20))
            for col, eq in enumerate(lines):
                px = GUI_COL_X + col * cs
                key = eq["key"][3:]
                add.append(TITLE_BOX % dict(key=key, text="ma_title_" + key, px=px - 20, py=GUI_TOP_Y - 60, w=cs - 20))
                add.append(GRID % dict(tree=tech_name(eq["key"], equip_years(eq)[0]) + "_tree",
                                       px=px, py=GUI_TOP_Y, w=cs - 20, h=n * GUI_ROW_H, fmt="UP"))
        seg = seg[:-1] + "\n".join(add) + "\n\t\t}"
        t = t[:s] + seg + t[e + 1:]
    # 核兵器：電子工学フォルダの atomic_research_tree と同じ場所に置く
    t = t.replace('name = "atomic_research_tree"', 'name = "ma_nuclear_weapons_tree"', 1)
    return ("# Millennium Age: バニラのコピー。軍事系フォルダの年表示を1990〜2045年に変え、"
            "研究ツリーの置き場所を追加（tools/military_gen/gui_gen.py で生成）\n" + t)


def build_tech_gfx(van_interface_dir):
    """研究のアイコン。バニラの Technologies.gfx から画像の場所を借りる"""
    src = open(os.path.join(van_interface_dir, "Technologies.gfx"), encoding="utf-8-sig").read()
    tex = dict(re.findall(r'name\s*=\s*"GFX_(\w+)_medium"(?:[ \t]*#[^\n]*)?\s*texturefile\s*=\s*"([^"]+)"', src))
    out = ["# Millennium Age: 研究のアイコン（バニラの画像を流用。tools/military_gen/gui_gen.py で生成）",
           "spriteTypes = {"]

    def sprite(name, icon):
        if icon not in tex:
            raise KeyError("バニラに画像がありません: " + icon)
        out.append('\tspriteType = {\n\t\tname = "GFX_%s_medium"\n\t\ttexturefile = "%s"\n\t}' % (name, tex[icon]))

    for eq in EQUIPMENT:
        years = equip_years(eq)
        for i, y in enumerate(years):
            sprite(tech_name(eq["key"], y), tech_icon(eq["key"], i, len(years)))
    sprite("ma_nuclear_weapons", NUCLEAR_ICON)
    out.append("}")
    return "\n".join(out) + "\n"
