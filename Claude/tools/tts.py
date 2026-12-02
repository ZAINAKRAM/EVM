import sys, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
M="/home/user/EVM/Claude/models/"
k=Kokoro(M+"kokoro-v1.0.onnx", M+"voices-v1.0.bin")
lines=[l.strip() for l in open(sys.argv[1]) if l.strip()]
voice=sys.argv[2]; out=sys.argv[3]; speed=float(sys.argv[4]) if len(sys.argv)>4 else 1.0
parts=[]
for i,l in enumerate(lines):
    a,sr=k.create(l, voice=voice, speed=speed, lang="en-us")
    # trim edges
    idx=np.where(np.abs(a)>0.01)[0]; a=a[max(0,idx[0]-600):idx[-1]+1200]
    parts.append(a); parts.append(np.zeros(int(sr*(0.12 if i<len(lines)-1 else 0.5)),dtype=a.dtype))
y=np.concatenate([np.zeros(int(sr*0.15),dtype=parts[0].dtype)]+parts)
sf.write(out,y,sr); print(out, len(y)/sr)
