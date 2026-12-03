# 州の資源を2000年の産出量（data.py）から作り直すスクリプト。ゲームはこのフォルダを読み込まない。
# 使い方: python gen_resources.py "<modのフォルダ>"
#  - history/states/*.txt の resources ブロックを書き換える（天然ガス以外）
#  - common/scripted_effects/ma_energy_effects.txt の ma_energy_add_gas_deposits を書き換える
# 配分: 国の量 = 世界の合計 × その国の産出の割合。州へは data.W の重み、なければ今その資源がある州の比率、
#       それもなければ人的資源が最大の州。
import os,re,sys,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from data import WORLD,PROD,W
ROOT=sys.argv[1]; SD=os.path.join(ROOT,'history','states')
ORDER=['oil','steel','aluminium','tungsten','chromium','rubber','coal']
rows=[]
for f in os.listdir(SD):
    t=open(os.path.join(SD,f),encoding='utf-8').read()
    m=re.search(r'resources\s*=\s*\{([^}]*)\}',t)
    rows.append(dict(f=f,t=t,id=int(re.search(r'\bid\s*=\s*(\d+)',t).group(1)),
        owner=(re.search(r'owner\s*=\s*(\w+)',t) or [None,None])[1],
        mp=int((re.search(r'manpower\s*=\s*(\d+)',t) or [0,0])[1]),
        res={k:float(v) for k,v in re.findall(r'(\w+)\s*=\s*([\d.]+)',m.group(1))} if m else {}))
own={r['id']:r['owner'] for r in rows}; byown=collections.defaultdict(list)
for r in rows: byown[r['owner']].append(r)
def distribute(A,w):
    tw=sum(w.values()); raw={s:A*x/tw for s,x in w.items()}; fl={s:int(v) for s,v in raw.items()}
    for s in sorted(raw,key=lambda s:raw[s]-fl[s],reverse=True)[:A-sum(fl.values())]: fl[s]+=1
    return {s:v for s,v in fl.items() if v>0}
new=collections.defaultdict(dict)
for res,prod in PROD.items():
    tot=sum(prod.values())
    for c,p in prod.items():
        A=int(round(WORLD[res]*p/tot))
        if A<1 or c not in byown: continue
        w={s:x for s,x in W.get(res,{}).get(c,{}).items() if own.get(s)==c}
        if not w and res!='gas': w={r['id']:r['res'][res] for r in byown[c] if r['res'].get(res,0)>0}
        if not w: w={max(byown[c],key=lambda r:r['mp'])['id']:1}
        for s,v in distribute(A,w).items(): new[s][res]=v
for r in rows:
    d={k:v for k,v in new.get(r['id'],{}).items() if k!='gas'}
    blk='\tresources = {\n'+''.join(f'\t\t{k} = {d[k]}\n' for k in ORDER if k in d)+'\t}\n' if d else ''
    t=r['t']; m=re.search(r'\n[ \t]*resources\s*=\s*\{[^}]*\}[ \t]*\n',t)
    if m: t2=t[:m.start()]+'\n'+blk+t[m.end():]
    else:
        mm=re.search(r'\n[ \t]*state_category\s*=\s*\w+[ \t]*\n',t) or re.search(r'\n[ \t]*manpower\s*=\s*\d+[ \t]*\n',t)
        t2=t[:mm.end()]+blk+t[mm.end():]
    if t2!=t: open(os.path.join(SD,r['f']),'w',encoding='utf-8',newline='\n').write(t2)
g=sorted(((s,d['gas']) for s,d in new.items() if 'gas' in d),key=lambda x:-x[1])
EP=os.path.join(ROOT,'common','scripted_effects','ma_energy_effects.txt'); src=open(EP,encoding='utf-8').read()
a=src.index('ma_energy_add_gas_deposits = {\n')+len('ma_energy_add_gas_deposits = {\n'); b=src.index('\n}\n',a)+1
hdr='\t# 2000年の天然ガス生産量（bcm）の比率で配分。世界の合計 約1250（1 ≒ 2 bcm）。tools/resources/gen_resources.py で生成\n'
src=src[:a]+hdr+''.join(f'\tadd_resource = {{ type = ma_gas amount = {v} state = {s} show_state_in_tooltip = no }}\n' for s,v in g)+src[b:]
open(EP,'w',encoding='utf-8',newline='\n').write(src)
print('done')
