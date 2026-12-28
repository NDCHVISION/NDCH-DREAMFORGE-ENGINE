from faster_whisper import WhisperModel
from scipy.io import wavfile
import numpy as np,sys,json
m=WhisperModel('small.en',compute_type='int8')
sr,a=wavfile.read(sys.argv[1]);a=a.astype(np.float32)/32768
W=[(w.word.strip(),round(float(w.start),2),round(float(w.end),2)) for s in m.transcribe(a,word_timestamps=True,condition_on_previous_text=False)[0] for w in s.words]
print(' '.join(f'{w}[{s}-{e}]' for w,s,e in W));json.dump(W,open(sys.argv[2],'w'))
