"""Copy an actual built-in imagegen output without altering pixels."""
from pathlib import Path
import sys,json,hashlib,shutil,datetime
R=Path(__file__).resolve().parents[1]
jid,source=sys.argv[1:3]
jobs=[]
for f in (R/'03_导演').glob('imagegen_jobs_R*.json'):
    jobs+=json.loads(f.read_text('utf-8'))
j=next(j for j in jobs if j['id']==jid)
src=Path(source).resolve();dest=R/j['output'];dest.parent.mkdir(parents=True,exist_ok=True)
if dest.exists():
    assert hashlib.sha256(dest.read_bytes()).digest()==hashlib.sha256(src.read_bytes()).digest(),'拒绝覆盖不同候选'
else:
    shutil.copy2(src,dest)
from PIL import Image
with Image.open(dest) as im:
    width,height=im.size
record={**j,'status':'generated','tool':'built-in imagegen','source_filename':src.name,'image_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'width':width,'height':height,'model_version':None,'seed':None,'generated_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),'note':'原图直接复制；未拼图切片、未程序绘制替代、未事后改像素。工具未提供模型版本或seed。'}
dest.with_suffix('.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'id':jid,'output':j['output'],'size':[width,height]},ensure_ascii=False))
