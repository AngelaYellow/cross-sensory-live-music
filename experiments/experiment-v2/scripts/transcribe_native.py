"""Alternative local ASR path if the CTranslate2 weight host stalls."""
from pathlib import Path
import os,json,sys
R=Path(__file__).resolve().parents[1]
os.environ['NUMBA_CACHE_DIR']=str(R/'.cache/numba');sys.stdout.reconfigure(encoding='utf-8')
import torch,whisper
torch.set_num_threads(4)
print('Loading original Whisper tiny from official checkpoint source',flush=True)
model=whisper.load_model('tiny',device='cpu',download_root=str(R/'.cache/whisper_native'))
result=model.transcribe(str(R/'01_输入/本地私有/vocals.wav'),language='zh',word_timestamps=True,fp16=False,verbose=None,condition_on_previous_text=False,beam_size=5)
data={'model':'openai-whisper tiny (local CPU)','language':'zh','segments':[{k:s[k] for k in ['start','end','text','avg_logprob','no_speech_prob','words']} for s in result['segments']]}
(R/'01_输入/本地私有/asr_native_words.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('Saved local native ASR anchors:',len(data['segments']),flush=True)
