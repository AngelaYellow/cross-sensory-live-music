"""Check deliverable integrity; never infer artistic acceptance from file checks."""
from pathlib import Path
import json,hashlib,subprocess,collections
from PIL import Image
R=Path(__file__).resolve().parents[1];repo=R.parents[1]
def read(p):return json.loads((R/p).read_text('utf-8-sig'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
t=read('01_时间骨架/timeline.json');c=read('02_编剧/chapters.json');m=read('02_编剧/motif_bank.json')
reviews=read('04_生图/全部预评审.json')['images']
assert len(c)==4 and c[0]['start']==0 and abs(c[-1]['end']-t['duration'])<1e-6
assert all(abs(a['end']-b['start'])<1e-6 for a,b in zip(c,c[1:]))
assert len(t['lyric_units'])==50
assert all(0<=u['start']<u['end']<=t['duration'] and u['成形程度'] in ['成形','半成形'] for u in t['lyric_units'])
assert all(a['end']<=b['start']+.001 for a,b in zip(t['lyric_units'],t['lyric_units'][1:]))
assert all(next(ch for ch in c if ch['id']==u['chapter_id'])['start']<=u['start'] and u['end']<=next(ch for ch in c if ch['id']==u['chapter_id'])['end']+.001 for u in t['lyric_units'])
assert len(reviews)==40
assert all(x['id'].startswith('S2_') and x['motif_version']=='2.0' for x in reviews)
assert len([x for x in m['motifs'] if x['具象度']=='L2'])==1
assert not any('L3' in x['具象度'] for x in m['motifs'])
assert not any(ch['L3使用'] for ch in c)
counts=collections.Counter((x['chapter_id'],x['方向'],x['round']) for x in reviews)
for ch in c:
 for style,rnd,n in [('A',1,3),('A',2,3),('B',1,2),('C',1,2)]:
  assert counts[(ch['id'],style,rnd)]==n
 assert any(x['通过']=='yes' for x in reviews if x['chapter_id']==ch['id'])
hashes=[]
for x in reviews:
 p=R/x['output'];sha=digest(p);hashes.append(sha)
 assert sha==x['image_sha256']
 with Image.open(p) as im:assert im.size==(x['width'],x['height'])
 assert all(motif['固定外观'] in x['image_prompt'] for motif in m['motifs'])
 assert x['total']==sum(x['scores'].values())
 assert (x['通过']=='yes')==(min(x['scores'].values())>=3 and x['total']>=22)
assert len(set(hashes))==40
assert len(list((R/'01_输入/参考图').glob('*.jpg')))==9
private=list((R/'01_输入/本地私有').glob('*'))+list((R/'01_时间骨架/本地音频').glob('*'))
assert private
for p in private:
 assert subprocess.run(['git','check-ignore','-q',str(p)],cwd=repo).returncode==0,p.name
tracked=subprocess.check_output(['git','ls-files','-z'],cwd=repo).decode('utf-8').split('\0')
assert not any(p.endswith(('.mp3','.flac','.wav','.lrc')) for p in tracked)
assert subprocess.run(['git','diff','--exit-code','--','experiments/qingtian-mir-v1'],cwd=repo,capture_output=True).returncode==0
# Verify two click tracks have identical duration and nonidentical waveforms.
import soundfile as sf
a,sa=sf.read(R/'01_时间骨架/本地音频/速度核对_68BPM.wav')
b,sb=sf.read(R/'01_时间骨架/本地音频/速度核对_136BPM.wav')
assert sa==sb and len(a)==len(b) and abs(len(a)/sa-t['duration'])<.002
assert (a!=b).any()
ui=read('logs/ui_半具象/verification.json')
assert all(v['bad']==0 and v['images']==56 and not v['remoteRequests'] and not v['errors'] and v['audioPlayback'] and v['escapeClosed'] and v['modalNavigation'] and v['width']==v['scrollWidth'] for v in ui)
# Public deliverables must not contain a sequence of full lyric lines.
private_lines=read('01_输入/本地私有/public_lyrics.json')['lines']
leaks=[]
for p in R.rglob('*'):
 if not p.is_file() or p.suffix not in ['.md','.json','.html','.py','.tsv','.txt']:continue
 rel=p.relative_to(R).as_posix()
 if any(part in p.relative_to(R).parts for part in ['.venv','.cache','本地私有']):continue
 txt=p.read_text('utf-8-sig',errors='replace')
 matched=[l['id'] for l in private_lines if len(l['text'])>=8 and l['text'] in txt]
 if len(matched)>=3:leaks.append({'file':rel,'ids':matched})
assert not leaks,leaks
result={'status':'passed','actual_images':40,'unique_image_hashes':len(set(hashes)),'pre_review_pass':sum(x['通过']=='yes' for x in reviews),'pre_review_fail':sum(x['通过']=='no' for x in reviews),'chapters_continuous':True,'lyric_units':50,'low_confidence_units':len(t['manual_review']),'click_tracks':2,'reference_images':9,'private_files_ignored':len(private),'tracked_audio_or_lyrics':0,'v1_diff_empty':True,'offline_ui':ui,'caveats':['文件检查不等于人工审美通过','固定外观2.0已完整注入40次，但生成存在散光花化、花影重复、黑隙被填满、消解不足等偏差，见逐图评审','歌词对齐仍有21个低置信度单元','未验证Unity粒子转换或性能']}
(R/'logs/验收检查.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='offline_ui'},ensure_ascii=False))
manifest=[{'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in (R/'04_生图').rglob('S2_*.png')]
(R/'logs/图片清单.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
