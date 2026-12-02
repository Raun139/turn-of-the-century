import re,glob,os,sys
U="/mnt/user-data/uploads/Millennium Age/history/countries/"
O="/mnt/user-data/outputs/b21/"
IDEO={'c':'conservative','l':'liberal','s':'social_democrat','n':'nationalist','k':'communist','i':'islamist','a':'authoritarian'}
ORDER=['c','l','s','n','k','i','a']
files={os.path.basename(f)[:3]:f for f in glob.glob(U+"*.txt")}
ja=['﻿l_japanese:'];en=['﻿l_english:']
seen=set();warn=[]
def esc(s): return s.replace('"','\\"')
for line in open('/home/claude/parties/data.txt',encoding='utf-8'):
  line=line.strip()
  if not line or line.startswith('#'): continue
  tag,rul,E,nxt,term,pops,names=line.split('|',6)
  assert tag not in seen,tag; seen.add(tag)
  vals=list(map(int,pops.split(',')));assert len(vals)==7,tag
  tot=sum(vals); 
  # normalise to 100
  sc=[v*100/tot for v in vals]; r=[int(x) for x in sc]
  rem=100-sum(r)
  for idx in sorted(range(7),key=lambda i:-(sc[i]-r[i]))[:rem]: r[idx]+=1
  if r[ORDER.index(rul)]==0: warn.append(f'{tag}: ruling {rul} has 0')
  # names
  for part in names.split(';'):
    k,v=part.split('=',1); jn,enn=v.split('|',1)
    js,jl=(jn.split('~')+[None])[:2]; es,el=(enn.split('~')+[None])[:2]
    jl=jl or js; el=el or es
    key=f'{tag}_{IDEO[k]}_party'
    ja+= [f' {key}:0 "{esc(js)}"',f' {key}_long:0 "{esc(jl)}"']
    en+= [f' {key}:0 "{esc(es)}"',f' {key}_long:0 "{esc(el)}"']
  if tag not in files: warn.append(f'{tag}: no history file'); continue
  f=files[tag]; x=open(f,encoding='utf-8').read()
  if E=='y':
    y,m,d=map(int,nxt.split('.')); t=int(term)
    tot_m=y*12+(m-1)-t; ly,lm=divmod(tot_m,12)
    le=f'{ly}.{lm+1}.{d}'
    pol=f'set_politics = {{\n\t# 次の選挙：{y}年{m}月{d}日\n\truling_party = {IDEO[rul]}\n\tlast_election = "{le}"\n\telection_frequency = {t}\n\telections_allowed = yes\n}}'
  else:
    pol=f'set_politics = {{\n\truling_party = {IDEO[rul]}\n\tlast_election = "1996.1.1"\n\telection_frequency = 48\n\telections_allowed = no\n}}'
  popb='set_popularities = {\n'+''.join(f'\t{IDEO[o]} = {r[j]}\n' for j,o in enumerate(ORDER))+'}'
  x2,n1=re.subn(r'set_politics = \{.*?\n\}',lambda m:pol,x,count=1,flags=re.S)
  x2,n2=re.subn(r'set_popularities = \{.*?\n\}',lambda m:popb,x2,count=1,flags=re.S)
  if n1!=1 or n2!=1: warn.append(f'{tag}: replace failed {n1}{n2}'); continue
  open(O+'history/countries/'+os.path.basename(f),'w',encoding='utf-8',newline='\n').write(x2)
open(O+'localisation/japanese/ma_parties_world_l_japanese.yml','w',encoding='utf-8',newline='\n').write('\n'.join(ja)+'\n')
open(O+'localisation/english/ma_parties_world_l_english.yml','w',encoding='utf-8',newline='\n').write('\n'.join(en)+'\n')
majors={'USA','ENG','FRA','GER','ITA','JAP','KOR','SOV','PRC','RAJ','TUR','PER'}
rel={'ADU','BRI','CAT','COR','GLC','GUM','HAW','HRZ','KAS','KOS','KSH','KUR','MNT','NAV','OCC','SER','SIL','SMI','TRA','WLA'}
print('missing:',sorted(set(files)-seen-majors-rel))
print('\n'.join(warn)); print(len(seen),'countries')
