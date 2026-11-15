from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
p=R/'03_导演/imagegen_jobs_R1_半具象.json'
jobs=json.loads(p.read_text('utf-8'))
for j in jobs:
 if (R/j['output']).exists():continue
 extra='两处辉光都呈柔长而不规则的雾团，轮廓直接渐隐在周围微点中，流动占画面绝大部分'
 if j['chapter_id'] in ['C2','C4']:
  extra+='，花的当前状态只剩侧边低对比的短弧碎光，短弧彼此松开，中央黑隙完整可见'
 else:extra+='，花形只占画面一小角，似在散光中偶然聚成的模糊轮廓'
 j['image_prompt']=j['image_prompt'].replace('，暗黑背景', '，'+extra+'，暗黑背景')
 j['request']['prompt']=j['image_prompt']
 if j['方向']=='A' and j['chapter_id'] in ['C2','C4']:
  j['request']['referenced_image_paths']=[str(R/'01_输入/参考图/03_虚化花朵与光纤丝带.jpg'),str(R/'01_输入/参考图/05_触手管道与点阵粒子.jpg')]
 j['校准记录']='前5张发现散光花化；生成前增加雾团与低对比短弧的正向描述，已生成图不改提示词。'
p.write_text(json.dumps(jobs,ensure_ascii=False,indent=2),encoding='utf-8')
for folder in ['A2_虹彩流雾','B2_柔焦光纤','C2_脉冲点阵']:
 for c in ['C1','C2','C3','C4']:
  f=R/'03_导演'/folder/(c+'.json');d=json.loads(f.read_text('utf-8'))
  d['candidate_prompts']=[j for j in jobs if '/'+folder+'/' in j['output'] and j['chapter_id']==c]
  d['image_prompt']=d['candidate_prompts'][0]['image_prompt'];f.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print('Pending jobs calibrated; completed prompts preserved.')
