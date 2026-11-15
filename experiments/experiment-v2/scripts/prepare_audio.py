"""Prepare local-only source, public lyric reference, vocal stem and ASR anchors.

Run using this experiment's .venv. No song audio or lyric text is uploaded.
Downloaded lyric text and ASR output remain under gitignored 本地私有.
"""
from pathlib import Path
import os, sys, json, hashlib, re, subprocess, time

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / '01_输入/本地私有'
CACHE = ROOT / '.cache'
for d in (PRIVATE, CACHE, ROOT / 'logs'):
    d.mkdir(parents=True, exist_ok=True)
os.environ['TORCH_HOME'] = str(CACHE / 'torch')
os.environ['HF_HOME'] = str(CACHE / 'huggingface')
os.environ['HF_HUB_DISABLE_XET'] = '1'
os.environ['NUMBA_CACHE_DIR'] = str(CACHE / 'numba')
os.environ['OMP_NUM_THREADS'] = '4'
sys.stdout.reconfigure(encoding='utf-8')

def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')

def log(s):
    print(time.strftime('%H:%M:%S'), s, flush=True)

def main():
    import requests, soundfile as sf, numpy as np
    from bs4 import BeautifulSoup
    source = ROOT.parents[2] / '周杰伦 - 晴天.flac'
    expected = json.loads((ROOT.parent/'qingtian-mir-v1/01_输入/source_manifest.json').read_text('utf-8-sig'))
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest == expected['sha256'], '音频与 v1 特征缓存不匹配'
    info = sf.info(source)
    save(ROOT/'01_输入/source_manifest.json', {'source':'本机用户提供的原始FLAC（未复制入git）', 'sha256':digest, 'duration':info.duration, 'sample_rate':info.samplerate, 'channels':info.channels})
    stereo = PRIVATE/'source_44100.wav'
    if not stereo.exists():
        subprocess.run(['ffmpeg','-v','error','-i',str(source),'-ar','44100','-ac','2',str(stereo)],check=True)
    lyric_file = PRIVATE/'public_lyrics.json'
    if not lyric_file.exists():
        url='https://www.kugou.com/song-36/c7i2yb5.html'
        r=requests.get(url,timeout=60);r.raise_for_status();r.encoding='utf-8'
        (PRIVATE/'kugou_lyrics_page.html').write_text(r.text,encoding='utf-8')
        soup=BeautifulSoup(r.text,'html.parser')
        plain=soup.get_text(' ',strip=True)
        matches=re.findall(r'\[(\d\d):(\d\d\.\d+)\]\s*([^\[]+)', plain)
        lines=[]
        for m,s,t in matches:
            sec=int(m)*60+float(s)
            if sec>=29 and sec<269:
                t=re.split(r'播放|下载|暂无|复制',t)[0].strip()
                if len(t)<100:
                    lines.append({'id':f'L{len(lines)+1:02d}','public_start':sec,'text':t})
        assert 45<=len(lines)<=52,(len(lines),'公开歌词解析异常')
        save(lyric_file,{'source':url,'lines':lines})
        # Independent published text for cross-check; store only locally.
        joox='https://www.joox.com/my-zh_cn/single/bLnv0PqDX_qAlIqapc%2BOkw=='
        r2=requests.get(joox,timeout=60);r2.raise_for_status()
        (PRIVATE/'joox_lyrics_page.html').write_text(r2.text,encoding='utf-8')
        log(f'公开歌词已保存本地，共 {len(lines)} 句；未将其公开时间直接当成本机时间')
    vocals = PRIVATE/'vocals.wav'
    if not vocals.exists():
        import torch
        from demucs.pretrained import get_model
        from demucs.apply import apply_model
        torch.set_num_threads(4)
        log('载入 htdemucs；仅CPU推理，人声与伴奏均保存在本地')
        model=get_model('htdemucs');model.cpu().eval()
        wav,sr=sf.read(stereo,dtype='float32',always_2d=True)
        tensor=torch.from_numpy(wav.T)
        ref=tensor.mean(0);mean=ref.mean();std=ref.std()
        with torch.no_grad():
            stems=apply_model(model,((tensor-mean)/std)[None],device='cpu',shifts=0,split=True,overlap=.25,progress=True,num_workers=0)[0]
        stems=stems*std+mean
        v=stems[model.sources.index('vocals')].T.numpy()
        sf.write(vocals,v,sr,subtype='PCM_16')
        sf.write(PRIVATE/'accompaniment.wav',wav-v,sr,subtype='PCM_16')
        save(ROOT/'logs/separation.json',{'method':'htdemucs','device':'cpu','shifts':0,'overlap':.25,'sample_rate':sr,'samples':len(v),'duration':len(v)/sr,'source_sha256':digest,'vocals_path':'01_输入/本地私有/vocals.wav'})
        log('人声分离完成')
    model_name=os.environ.get('QINGTIAN_WHISPER_MODEL','small')
    asr_path=PRIVATE/('asr_words.json' if model_name=='small' else f'asr_{model_name}_words.json')
    if not asr_path.exists():
        from faster_whisper import WhisperModel
        log(f'下载/载入 faster-whisper {model_name}，多语言CPU int8')
        model=WhisperModel(model_name,device='cpu',compute_type='int8',cpu_threads=4,download_root=str(CACHE/'whisper'))
        segments,info=model.transcribe(str(vocals),language='zh',beam_size=5,word_timestamps=True,vad_filter=False,condition_on_previous_text=False)
        results=[]
        for seg in segments:
            results.append({'start':seg.start,'end':seg.end,'text':seg.text,'avg_logprob':seg.avg_logprob,'no_speech_prob':seg.no_speech_prob,'words':[{'start':w.start,'end':w.end,'word':w.word,'probability':w.probability} for w in (seg.words or [])]})
            log(f'ASR 局部锚点 {seg.start:.1f}–{seg.end:.1f} 秒')
        save(asr_path,{'model':f'faster-whisper {model_name}','language':info.language,'segments':results})
        log('ASR 完成；下一步按公开歌词序列匹配，低置信度须保留')

if __name__=='__main__':
    main()
