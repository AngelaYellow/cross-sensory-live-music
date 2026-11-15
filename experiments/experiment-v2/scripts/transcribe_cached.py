"""Use the successfully downloaded local small checkpoint; no network inference."""
from pathlib import Path
import json
import soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
R=Path(__file__).resolve().parents[1]
checkpoint=R/'.cache/whisper/models--Systran--faster-whisper-small/snapshots/536b0662742c02347bc0e980a01041f333bce120'
model=WhisperModel(str(checkpoint),device='cpu',compute_type='int8',cpu_threads=4,local_files_only=True)
x,sr=sf.read(R/'01_输入/本地私有/vocals.wav',dtype='float32',always_2d=True)
audio=resample_poly(x.mean(axis=1),160,441)
assert sr==44100
segments,info=model.transcribe(audio,language='zh',beam_size=5,word_timestamps=True,vad_filter=False,condition_on_previous_text=False,no_speech_threshold=None)
result=[]
for s in segments:
    result.append({'start':s.start,'end':s.end,'text':s.text,'avg_logprob':s.avg_logprob,'no_speech_prob':s.no_speech_prob,'words':[{'word':w.word,'start':w.start,'end':w.end,'probability':w.probability} for w in s.words or []]})
    print(f'Anchors {s.start:.2f}-{s.end:.2f}',flush=True)
(R/'01_输入/本地私有/asr_words.json').write_text(json.dumps({'model':'faster-whisper small, CPU int8, no_speech_threshold=None','segments':result},ensure_ascii=False,indent=2),encoding='utf-8')
