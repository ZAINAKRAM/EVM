import sys, json
from faster_whisper import WhisperModel
m=WhisperModel("small.en", device="cpu", compute_type="int8")
import subprocess, numpy as np
raw=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
audio=np.frombuffer(raw,dtype=np.float32)
segs,_=m.transcribe(audio, word_timestamps=True, language="en", beam_size=5)
words=[]
for s in segs:
    for w in s.words: words.append(dict(w=w.word.strip(), s=round(w.start,3), e=round(w.end,3)))
print(" ".join(x["w"] for x in words))
if len(sys.argv)>2: json.dump(words, open(sys.argv[2],"w"), indent=1)
