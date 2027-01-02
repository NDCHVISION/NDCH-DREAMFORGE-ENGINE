import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small.en',compute_type='int8')
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    print('##',f,round(len(a)/16000,2)); 
    for s in m.transcribe(a,word_timestamps=True)[0]: print(' '.join(f'{x.word.strip()}[{x.start:.2f}-{x.end:.2f}]' for x in s.words))
