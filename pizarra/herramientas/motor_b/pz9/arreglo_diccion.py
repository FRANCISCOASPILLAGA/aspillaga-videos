"""Rehace frases puntuales de la voz (dicción auditada con Whisper) sin mover la línea de tiempo:
cada segmento conserva su duración exacta (se ajustan las pausas internas y el silencio final)."""
import json,re,numpy as np,soundfile as sf,subprocess
from kokoro_onnx import Kokoro
D='/home/claude/sim3d/pz9';K=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
FILTRO=('highpass=f=75,equalizer=f=280:t=q:w=1.2:g=-2.5,equalizer=f=3000:t=q:w=1.4:g=2,'
        'equalizer=f=9000:t=q:w=1.5:g=1.5,deesser=i=0.4,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5')
import sys; sys.path.insert(0,'/home/claude/sim3d')
U=['cero','uno','dos','tres','cuatro','cinco','seis','siete','ocho','nueve','diez']
def sil(w):
    w=w.lower();ds=re.sub(r'\D','',w)
    if ds: return {'19':4,'10':2,'9':2,'80':3,'2003':4,'3':1,'1':2,'0':2,'4':2,'2300':6}.get(ds,3)
    return max(1,len(re.findall(r'[aeiouáéíóúü]+',w)))
def frase(ph,q):
    a,sr=K.create(ph,voice='em_alex',speed=1.0-(0.02 if q else 0),is_phonemes=True);sf.write('/tmp/_v1.wav',a,sr)
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_v1.wav','-af','apad=pad_dur=0.12,'+FILTRO+',silenceremove=start_periods=1:start_threshold=-55dB:stop_periods=-1:stop_duration=0.3:stop_threshold=-60dB','/tmp/_v2.wav'],check=True)
    b,_=sf.read('/tmp/_v2.wav');fi=int(sr*.006);fo=int(sr*.04);b[:fi]*=np.linspace(0,1,fi);b[-fo:]*=np.linspace(1,0,fo);return b
def ph_of(t,rep):
    p=K.tokenizer.phonemize(re.sub(r'\s+',' ',t.replace('…','.')).strip(),'es-419').replace('pˌeɾuˈano','peɾwˈano')
    for a,b in rep: p=p.replace(a,b,1)
    return p
CAMBIOS={
 'g1':{'s':['Te lo explico en la pizarra:','la ida, la vuelta y el tiro libre.','Y al final, un dato del que lo pateó.'],'rep':{1:[('la ˈiða','lˈa ˈiða')]}},
 'g6':{'s':['El viernes 19 de diciembre.','Al inicio del segundo tiempo, expulsan a La Rosa:','Cienciano queda con 10.'],
       'v':['El viernes diecinueve de diciembre.','Al inicio del segundo tiempo, expulsan a La Rosa:','Cienciano queda con diez.'],'rep':{}},
 'g7':{'rep':{3:[('ɡˈol!','ɡˈoːl!')]}},
 'g8':{'s':['Lección de camarín:','la barrera va, hombro con hombro.','Si uno se abre, deja el hueco.'],'rep':{}},
}
SOLO=sys.argv[1].split(',') if len(sys.argv)>1 else list(CAMBIOS)
G=json.load(open(f'{D}/guion.json'));GI={g['id']:g for g in G};TI=json.load(open(f'{D}/voz/tiempos.json'))
for k,c in [(k,c) for k,c in CAMBIOS.items() if k in SOLO]:
    g=GI[k];old=TI[k]['dur']
    ss=c.get('s') or [s for s in re.split(r'(?<=[\.\?\!:…])\s+',g['s']) if s]
    vv=c.get('v') or ([s for s in re.split(r'(?<=[\.\?\!:…])\s+',g['v']) if s] if 's' not in c else c['s'])
    if k=='g1' or k=='g8': vv=ss
    assert len(ss)==len(vv)
    parts=[];paus=[]
    for i,(v,s) in enumerate(zip(vv,ss)):
        q=v.rstrip().endswith('?');b=frase(ph_of(v,c['rep'].get(i,[])),q);parts.append(b)
        paus.append(0.36 if q else (0.14 if v.endswith(':') else 0.2))
    voiced=sum(len(b) for b in parts)/24000;need=old-voiced
    tot_p=sum(paus[:-1]);last=paus[-1]
    if voiced+tot_p+.02>old:   # comprimir pausas internas
        f=max(.3,(old-voiced-.02)/tot_p);paus=[p*f for p in paus[:-1]]+[0]
    out=[];t=0;words=[]
    for i,(b,s) in enumerate(zip(parts,ss)):
        d=len(b)/24000;ws=s.split();wt=[sil(w) for w in ws];tt=sum(wt);acc=0
        for w,x in zip(ws,wt): words.append([w,round(t+d*acc/tt,3),round(t+d*(acc+x)/tt,3)]);acc+=x
        out+=[b];t+=d
        if i<len(parts)-1: out.append(np.zeros(int(24000*paus[i])));t+=paus[i]
    a=np.concatenate(out);n=int(round(old*24000))
    if len(a)<n: a=np.concatenate([a,np.zeros(n-len(a))])
    print(k,'antes',old,'voz',round(voiced,2),'final',round(len(a)/24000,3),'recorte' if len(a)>n else '')
    a=a[:n];sf.write(f'{D}/voz/{k}.wav',a,24000);TI[k]={'dur':old,'words':words}
    g['s']=' '.join(ss);g['v']=' '.join(vv) if k!='g7' else g['v']
json.dump(TI,open(f'{D}/voz/tiempos.json','w'),ensure_ascii=False,indent=0);json.dump(G,open(f'{D}/guion.json','w'),ensure_ascii=False,indent=1)
