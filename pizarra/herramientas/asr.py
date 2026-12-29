import sys, numpy as np, soundfile as sf, sherpa_onnx, subprocess, os
D='/home/claude/asr/sherpa-onnx-whisper-small'
_rec=None
def rec():
    global _rec
    if _rec is None:
        _rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{D}/small-encoder.int8.onnx',decoder=f'{D}/small-decoder.int8.onnx',tokens=f'{D}/small-tokens.txt',language='es',task='transcribe',num_threads=1)
    return _rec
def load16(path):
    tmp='/tmp/_asr16_%d.wav' % os.getpid()
    subprocess.run(['ffmpeg','-v','error','-y','-i',path,'-ac','1','-ar','16000',tmp],check=True)
    a,sr=sf.read(tmp,dtype='float32'); return a,sr
def transcribe_array(a,sr=16000):
    r=rec(); s=r.create_stream(); s.accept_waveform(sr,a); r.decode_stream(s); return s.result.text.strip()
def transcribe(path,chunk=25.0):
    a,sr=load16(path); out=[]
    n=int(chunk*sr)
    for i in range(0,len(a),n):
        out.append(transcribe_array(a[i:i+n],sr))
    return ' '.join(out)
if __name__=='__main__':
    print(transcribe(sys.argv[1], float(sys.argv[2]) if len(sys.argv)>2 else 25.0))
