"""Before generating remaining exploratory candidates, clarify material/state.
Generated A-R1 and C1-B-R1 prompts remain unchanged. Motif bank stays 1.0.
"""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];p=R/'03_导演/imagegen_jobs_R1.json';jobs=json.loads(p.read_text('utf-8'))
for j in jobs[14:]:
    if '导演补充' in j:continue
    extra='主体内部大部分可直接透见黑底，花瓣和手掌由彼此分离且间距清楚的微光点排列成完整轮廓，点阵如稀薄星座雕塑，极少量光丝只连接脉络' if j['方向']=='B' else '花瓣和手形由数十根间距可见的平行光纤弧线层叠成轮廓，各薄层之间透见黑底，材料像轻薄发光丝纱的分层截面'
    state={'C1':'','C2':'原本五瓣花的当前状态为三瓣连着花心、恰好两瓣在右侧离开，花冠明确有两个黑色缺口','C3':'原五瓣花中三瓣连着花心、两瓣正靠近各自缺口但保留细黑缝，两手指尖之间也保留黑缝','C4':'原五瓣花中只有三瓣留在花心、另两瓣分别化成远处光点，右手粒子密度只有左手的四分之一'}[j['chapter_id']]
    j['image_prompt']=j['image_prompt'].replace('，TouchDesigner','，'+extra+('，'+state if state else '')+'，TouchDesigner')
    j['request']['prompt']=j['image_prompt'];j['导演补充']='A-R1发现花瓣状态易失真后、此候选生成前明确状态计数与方向材料；意象库仍为1.0'
p.write_text(json.dumps(jobs,ensure_ascii=False,indent=2),encoding='utf-8')
for s in json.loads((R/'03_导演/styles.json').read_text('utf-8')):
    for cid in ['C1','C2','C3','C4']:
        q=R/f'03_导演/{s["folder"]}/{cid}.json';data=json.loads(q.read_text('utf-8'));matching=[j for j in jobs if j['方向']==s['id'] and j['chapter_id']==cid];data['image_prompt']=matching[0]['image_prompt'];data['candidate_prompts']=[{'id':j['id'],'image_prompt':j['image_prompt']} for j in matching];q.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('pending exploratory prompts refined; generated prompts unchanged')
