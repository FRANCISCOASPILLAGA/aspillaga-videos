import json,numpy as np,soundfile as sf
D='/home/claude/sim3d/pz9';T=json.load(open(f'{D}/voz/tiempos.json'));G=[g['id'] for g in json.load(open(f'{D}/guion.json'))]
EXTRA={'g7':1.35,'g0':.12,'g9':.95}   # respiro tras el gol y tras el gancho
t=0.45;seg={};SR=24000;TOTAL=90.0;voz=np.zeros(int(TOTAL*SR)+SR)
for k in G:
    a,_=sf.read(f'{D}/voz/{k}.wav');s=int(t*SR);voz[s:s+len(a)]+=a
    seg[k]={'t0':round(t,3),'dur':T[k]['dur'],'words':T[k]['words']};t+=T[k]['dur']+0.05+EXTRA.get(k,0)
print('fin de la voz',round(t,2))
json.dump({'seg':seg,'total':TOTAL},open(f'{D}/tl.json','w'),ensure_ascii=False)
sf.write(f'{D}/voz_total.wav',voz[:int(TOTAL*SR)],SR)
for k in G: print(k,seg[k]['t0'],round(seg[k]['t0']+seg[k]['dur'],2))
