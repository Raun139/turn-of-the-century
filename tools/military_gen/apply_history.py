# -*- coding: utf-8 -*-
"""history/countries の各ファイルに、開始時の研究（世代）・兵役法・核兵器の研究を書き込む。
ゲーム開始時の研究完了通知が出ないよう、on_startup ではなく history に直接書く。

使い方: python3 apply_history.py <history/countries フォルダ> [<出力フォルダ>] [<oob_tags.txt>]
出力フォルダを省略すると上書きする。
すでに書き込んだブロック（# >>> ma_military ～ # <<< ma_military）は置き換えるので、何度実行してもよい。
"""
import os, re, sys
from data import *

BEGIN = "# >>> ma_military（自動生成：tools/military_gen/apply_history.py）"
END = "# <<< ma_military"


OOB_TAGS = set()


def block(tag):
    if tag in TIER1:
        upto = lambda line: 2000
    elif tag in TIER2:
        upto = lambda line: 2000 if line in TIER2_2000 else 1995
    elif tag in TIER3:
        upto = lambda line: 2000 if line in TIER3_2000 else 1995
    else:
        upto = lambda line: 1990
    techs = []
    for e in EQUIPMENT:
        for y in equip_years(e):
            if y is None or y <= upto(e["line"]):
                techs.append(tech_name(e["key"], y))
    if tag in NUKES:
        techs.append("ma_nuclear_weapons")
    if tag in VOLUNTEER:
        law = "ma_volunteer_army"
    elif tag in UNIVERSAL:
        law = "ma_universal_conscription"
    else:
        law = "ma_selective_service"
    lines = [BEGIN]
    if tag in OOB_TAGS:
        lines.append('oob = "%s_2000"' % tag)
    lines.append("set_technology = {")
    lines += ["\t%s = 1" % t for t in techs]
    lines.append("}")
    lines.append("add_ideas = %s" % law)
    if tag in NUKES:
        lines.append("add_ideas = %s" % ("ma_nuclear_ambiguity" if tag == "ISR" else "ma_nuclear_deterrent"))
    lines.append(END)
    return "\n".join(lines) + "\n"


def apply(text, tag):
    pat = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", re.S)
    b = block(tag)
    if pat.search(text):
        return pat.sub(lambda m: b, text)
    if not text.endswith("\n"):
        text += "\n"
    return text + "\n" + b


def main():
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else src
    # 開始時の部隊がある国（oob_gen.py が書き出す一覧）
    tags = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oob_tags.txt")
    if len(sys.argv) > 3:
        tags = sys.argv[3]
    if os.path.exists(tags):
        OOB_TAGS.update(open(tags).read().split())
    os.makedirs(dst, exist_ok=True)
    n = 0
    for f in sorted(os.listdir(src)):
        if not f.endswith(".txt"):
            continue
        tag = f[:3]
        raw = open(os.path.join(src, f), "rb").read()
        bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw.decode("utf-8-sig")
        out = apply(text, tag)
        with open(os.path.join(dst, f), "wb") as fh:
            fh.write((b"\xef\xbb\xbf" if bom else b"") + out.encode("utf-8"))
        n += 1
    print("%d files" % n)


if __name__ == "__main__":
    main()
