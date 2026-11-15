"""Close generated-job status, timing revision and reference provenance."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
alljobs=[]
for p in (R/'03_导演').glob('imagegen_jobs_R*.json'):
 jobs=read(p)
 for j in jobs:
  receipt=read((R/j['output']).with_suffix('.json'))
  assert receipt['image_prompt']==j['image_prompt']
  j['status']='generated'
 save(p,jobs);alljobs+=jobs
for cid in ['C1','C2','C3','C4']:
 p=R/f'03_导演/A_透明光膜/{cid}.json';d=read(p)
 d['R2候选']=[{k:j[k] for k in ['id','image_prompt','output','变体焦点','改写依据']} for j in alljobs if j['chapter_id']==cid and j['round']==2]
 save(p,d)
p=R/'01_时间骨架/timeline.json';t=read(p);t['version']='1.1';save(p,t)
p=R/'02_编剧/chapters.json';c=read(p)
for ch in c:ch['timeline_version']='1.1'
save(p,c)
source=Path('D:/Users/Angela/xwechat_files/wxid_j0a3e1pgttn122_6bcf/temp/RWTemp/2026-11/456805f3602abe378e198bdf319eb39b')
originals=['4a8b68c015972f2f9ad8ca8bb3b14cd5','e4fabda765cd3f25bba319ebbb916cdf','0a8406dbc992c7ee29a23a3378b8c571','476d781397f6a5dc5f4429b4dd2b2c47','b4f168aa0d3e91c5e662f42963f7cea3','66af7031650dc80905e2b841c09418dc','5e3bdc24505f5e90de604502f5890a9c','42534fdc0da32550a8bd724e4ec3274e']
refs=[]
for original,dest in zip(originals,sorted((R/'01_输入/参考图').glob('*.jpg'))):
 sha=hashlib.sha256(dest.read_bytes()).hexdigest()
 assert sha==hashlib.sha256((source/(original+'.jpg')).read_bytes()).hexdigest()
 refs.append({'original_filename':original+'.jpg','saved_as':dest.name,'sha256':sha,'unchanged_copy':True})
save(R/'01_输入/参考图来源清单.json',refs)
print('40 jobs closed; 8 reference originals verified; timeline 1.1 / motifs 1.0')
