"""Voz em_alex (Kokoro, fonemas es-419) por oraciones, con limpieza y tiempos por palabra.
Uso: python3 voces.py carpeta_pz [velocidad]  -> voz/gN.wav + voz/tiempos.json"""
import sys,os,re,json,numpy as np,soundfile as sf,subprocess
from kokoro_onnx import Kokoro
D=sys.argv[1];SP=float(sys.argv[2]) if len(sys.argv)>2 else 0.95
K=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
FILTRO=('highpass=f=75,equalizer=f=280:t=q:w=1.2:g=-2.5,equalizer=f=3000:t=q:w=1.4:g=2,'
        'equalizer=f=9000:t=q:w=1.5:g=1.5,deesser=i=0.4,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5')
U=['cero','uno','dos','tres','cuatro','cinco','seis','siete','ocho','nueve','diez','once','doce','trece','catorce','quince','dieciséis','diecisiete','dieciocho','diecinueve','veinte']
DEC={3:'treinta',4:'cuarenta',5:'cincuenta',6:'sesenta',7:'setenta',8:'ochenta',9:'noventa'}
def num(n):
    if n<=20: return U[n]
    if n<30: return 'veinti'+U[n-20]
    if n<100: return DEC[n//10]+('' if n%10==0 else ' y '+U[n%10])
    if n<1000: c=['','ciento','doscientos','trescientos','cuatrocientos','quinientos','seiscientos','setecientos','ochocientos','novecientos'][n//100];return (c if n%100 else ('cien' if n==100 else c))+('' if n%100==0 else ' '+num(n%100))
    m=n//1000;r=n%1000;return ('mil' if m==1 else num(m)+' mil')+('' if r==0 else ' '+num(r))
def sil(w):
    w=w.lower();ds=re.sub(r'\D','',w)
    if ds: w=num(int(ds))
    return max(1,len(re.findall(r'[aeiouáéíóúü]+',w)))
def limpia(t): return re.sub(r'\s+',' ',t.replace('…','.').replace('—',', ').replace('–',', ')).strip()
def frase(t,q):
    ph=K.tokenizer.phonemize(limpia(t),'es-419');ph=ph.replace('pˌeɾuˈano','peɾwˈano')
    a,sr=K.create(ph,voice='em_alex',speed=SP-(0.02 if q else 0),is_phonemes=True)
    sf.write('/tmp/_v1.wav',a,sr)
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_v1.wav','-af','apad=pad_dur=0.12,'+FILTRO+',silenceremove=start_periods=1:start_threshold=-55dB:stop_periods=-1:stop_duration=0.3:stop_threshold=-60dB','/tmp/_v2.wav'],check=True)
    b,_=sf.read('/tmp/_v2.wav');fi=int(sr*.006);fo=int(sr*.04);b[:fi]*=np.linspace(0,1,fi);b[-fo:]*=np.linspace(1,0,fo);return b,sr
G=json.load(open(f'{D}/guion.json'));out={}
os.makedirs(f'{D}/voz',exist_ok=True)
for g in G:
    sv=[s for s in re.split(r'(?<=[\.\?\!:…])\s+',g['v']) if s];ss=[s for s in re.split(r'(?<=[\.\?\!:…])\s+',g['s']) if s]
    assert len(sv)==len(ss),(g['id'],len(sv),len(ss))
    parts=[];t=0;words=[]
    for v,s in zip(sv,ss):
        q=v.rstrip().endswith('?');b,sr=frase(v,q);d=len(b)/sr
        ws=s.split();wt=[sil(w) for w in ws];tot=sum(wt);acc=0
        for w,x in zip(ws,wt):
            words.append([w,round(t+d*acc/tot,3),round(t+d*(acc+x)/tot,3)]);acc+=x
        pau=0.36 if q else (0.14 if v.endswith(":") else 0.2)
        parts+=[b,np.zeros(int(sr*pau))];t+=d+pau
    a=np.concatenate(parts);sf.write(f"{D}/voz/{g['id']}.wav",a,24000)
    out[g['id']]={'dur':round(len(a)/24000,3),'words':words}
    print(g['id'],round(len(a)/24000,2))
json.dump(out,open(f'{D}/voz/tiempos.json','w'),ensure_ascii=False,indent=0)
print('TOTAL',round(sum(v['dur'] for v in out.values()),2))
