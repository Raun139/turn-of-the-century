import re,os,unicodedata
from PIL import Image
O="/mnt/user-data/outputs/b22/"
for d in ['common/characters','localisation/english','localisation/japanese','history/countries','gfx/leaders']: os.makedirs(O+d,exist_ok=True)
groups={'conservative':['christian_democracy','liberal_conservatism','national_conservatism'],'liberal':['social_liberalism','classical_liberalism','centrism'],'social_democrat':['third_way','democratic_socialism','green_politics'],'nationalist':['right_wing_populism','ultranationalism','ethnic_nationalism'],'communist':['marxism_leninism','chinese_socialism','juche'],'islamist':['theocracy','islamic_democracy','jihadism'],'authoritarian':['military_junta','absolute_monarchy','dominant_party_rule','personalist_dictatorship']}
IDEO={'c':'conservative','l':'liberal','s':'social_democrat','n':'nationalist','k':'communist','i':'islamist','a':'authoritarian'}
ruling={}
for l in open('data.txt',encoding='utf-8'):
  if l.strip() and not l.startswith('#'): t,r,*_=l.split('|'); ruling[t]=IDEO[r]
blank=Image.new('RGB',(156,210),(58,60,66))
chars=['# Millennium Age: 主要国以外の2000年1月時点の指導者（国家元首または政府首班）。データ：tools/parties/leaders.txt','# 肖像画：gfx/leaders/<TAG>/Portrait_<キャラクター名>.dds（156×210、DDS DXT1）。今は無地の仮画像。','characters = {']
ja=['﻿l_japanese:'];en=['﻿l_english:'];err=[];hist={}
src="/mnt/user-data/outputs/b21/history/countries/"
files={f[:3]:f for f in os.listdir(src)}
for l in open('leaders.txt',encoding='utf-8'):
  l=l.strip()
  if not l or l.startswith('#'): continue
  tag,enn,jan,ideo=l.split('|')
  if ideo not in groups[ruling[tag]]: err.append(f'{tag} {ideo} not in {ruling[tag]}')
  slug=unicodedata.normalize('NFKD',enn).encode('ascii','ignore').decode().lower()
  slug=re.sub(r'[^a-z0-9]+','_',slug).strip('_')
  key=f'{tag}_{slug}'; path=f'gfx/leaders/{tag}/Portrait_{key}.dds'
  chars.append(f'''\t{key} = {{
\t\tname = {key}
\t\tportraits = {{
\t\t\tcivilian = {{
\t\t\t\tlarge = "{path}"
\t\t\t}}
\t\t}}
\t\tcountry_leader = {{
\t\t\tideology = {ideo}
\t\t\texpire = "2050.1.1"
\t\t\tid = -1
\t\t}}
\t}}''')
  ja.append(f' {key}:0 "{jan}"'); en.append(f' {key}:0 "{enn}"')
  os.makedirs(O+f'gfx/leaders/{tag}',exist_ok=True); blank.save(O+path,pixel_format='DXT1')
  f=files[tag]; x=open(src+f,encoding='utf-8').read()
  assert 'ma_leaders' not in x, tag
  x=x.rstrip('\n')+f'\n\n# >>> ma_leaders（2000年の指導者。common/characters/ma_leaders_world.txt）\nrecruit_character = {key}\n# <<< ma_leaders\n'
  open(O+'history/countries/'+f,'w',encoding='utf-8',newline='\n').write(x)
chars.append('}')
open(O+'common/characters/ma_leaders_world.txt','w',encoding='utf-8',newline='\n').write('\n'.join(chars)+'\n')
open(O+'localisation/japanese/ma_leaders_world_l_japanese.yml','w',encoding='utf-8',newline='\n').write('\n'.join(ja)+'\n')
open(O+'localisation/english/ma_leaders_world_l_english.yml','w',encoding='utf-8',newline='\n').write('\n'.join(en)+'\n')
print('errors',err); print('missing leaders',sorted(set(ruling)-{l.split('|')[0] for l in open('leaders.txt',encoding='utf-8') if not l.startswith('#')}))
