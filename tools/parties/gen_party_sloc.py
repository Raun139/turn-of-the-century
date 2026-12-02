# 政党一覧（政治画面の右側）用の scripted localisation を作る。
# localisation/japanese の ma_parties_l_japanese.yml と ma_parties_world_l_japanese.yml にある
# <TAG>_<ideology>_party キーを全部拾い、common/scripted_localisation/ma_party_list_sloc.txt を書き出す。
# 使い方: mod フォルダで  python tools/parties/gen_party_sloc.py
import re, sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
IDEOS = ['conservative','liberal','social_democrat','nationalist','communist','islamist','authoritarian']
files = ['ma_parties_l_japanese.yml','ma_parties_world_l_japanese.yml']
tags = {i: [] for i in IDEOS}
for f in files:
    for line in open(os.path.join(root,'localisation','japanese',f),encoding='utf-8-sig'):
        m = re.match(r'^ ([A-Z0-9]{3})_(' + '|'.join(IDEOS) + r')_party:', line)
        if m and m.group(1) not in tags[m.group(2)]:
            tags[m.group(2)].append(m.group(1))
out = ['# 自動生成：tools/parties/gen_party_sloc.py（手で直さず、政党名を変えたらこれを再実行する）','defined_text = {','\tname = MA_GetPartyRow']
for n,i in enumerate(IDEOS,1):
    out += ['\ttext = {', f'\t\ttrigger = {{ check_variable = {{ v = {n} }} }}', f'\t\tlocalization_key = MA_PARTY_ROW_{i}', '\t}']
out.append('}')
for i in IDEOS:
    out += ['', 'defined_text = {', f'\tname = MA_PartyName_{i}']
    for t in tags[i]:
        out += ['\ttext = {', f'\t\ttrigger = {{ tag = {t} }}', f'\t\tlocalization_key = {t}_{i}_party', '\t}']
    out += ['\ttext = {', f'\t\tlocalization_key = {i}', '\t}', '}']
open(os.path.join(root,'common','scripted_localisation','ma_party_list_sloc.txt'),'w',encoding='utf-8').write('\n'.join(out)+'\n')
print({i: len(v) for i,v in tags.items()})
