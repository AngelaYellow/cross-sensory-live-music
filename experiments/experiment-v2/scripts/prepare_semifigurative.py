"""Rebuild semantic art direction after the user's explicit style rejection."""
from pathlib import Path
import json,shutil,hashlib
R=Path(__file__).resolve().parents[1]
H=R/'历史版本/花与手_用户否定';H.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(p,o):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
for folder in ['02_编剧','03_导演']:
 if not (H/folder).exists():shutil.copytree(R/folder,H/folder)
for name in ['README.md','PRODUCT.md','DESIGN.md']:
 if (R/name).exists() and not (H/name).exists():shutil.copy2(R/name,H/name)
for name in ['参考说明.md','参考提示词.md','晴天语义生图工作流_v2.md']:
 if not (H/name).exists():shutil.copy2(R/'01_输入'/name,H/name)
for name in ['全部预评审.json','recommendations.json']:
 if not (H/name).exists():shutil.copy2(R/'04_生图'/name,H/name)
oldpage=R/'评审页_旧版_花与手.html'
if not oldpage.exists():shutil.copy2(R/'评审页.html',oldpage)
src=Path('D:/Users/Angela/xwechat_files/wxid_j0a3e1pgttn122_6bcf/temp/RWTemp/2026-11/456805f3602abe378e198bdf319eb39b/a7d4bb01df5d7e2a9e05346f6428d144.jpg')
shutil.copy2(src,R/'01_输入/参考图/09_蓝色虚化小花与彩色粒子光带.jpg')
shutil.copy2('D:/Users/Angela/Downloads/晴天语义生图工作流_v2 (1).md',R/'01_输入/晴天语义生图工作流_v2.md')
fixed={
 'M1':'蓝绿与冷白微粒构成的稀薄流场，细丝沿弯曲风向延伸，亮点有细密颗粒和虚化光晕两种尺度',
 'M2':'两处粉白与青白的柔散辉光，各自由密集星尘向外渐稀，中心轻微泛亮而边缘渗入光流',
 'M3':'一处冰蓝白的单层花形暗示，几片圆弧状透光区域松散围绕柔亮中心，轮廓间留着断口，边缘化为细粒'
}
motifs=[
 {'id':'M1','名称':'天气流场','具象度':'L1','歌词依据':'风雨遮挡、等待放晴与回望旧时天气的变化。','承载的意':'情感的阻力、松动与余波','固定外观':fixed['M1'],'可变状态':['舒缓回流','斜向雨流切开','回旋再靠近','稀薄流向远处'],'出现章节':['C1','C2','C3','C4']},
 {'id':'M2','名称':'错过的两处光','具象度':'L0–L1','歌词依据':'靠近、试图相伴、距离被拉远与告别。','承载的意':'关系的靠近与错过，依靠间距和方向表达','固定外观':fixed['M2'],'可变状态':['光晕相叠','被稀疏斜雨隔开','再次相向仍留黑隙','错向流散、一道余光留下'],'出现章节':['C1','C2','C3','C4']},
 {'id':'M3','名称':'花的短暂记忆','具象度':'L2','歌词依据':'开头的童年植物记忆与落瓣，之后对旧日的重复回望。','承载的意':'只在片刻聚拢的记忆锚点','固定外观':fixed['M3'],'可变状态':['短暂聚成小轮廓','被拉散成几段光弧','断续聚拢','轮廓消解为余光'],'出现章节':['C1','C2','C3','C4']}
]
for m in motifs:m['选择理由']=m['承载的意']
bank={'version':'2.0','选择逻辑':'用户明确否定上一轮具象和风格：移除双手、茎叶、固定瓣数；用天气与两处散光表达关系，只保留一个L2花形，在关键帧中也保持简单和不完整。','motifs':motifs,'粒子美学规则':['参考图的柔焦光晕、离散微点与成束光丝同时存在；只有局部微粒清晰。','主体是流动中短暂出现的光学形态，花只占局部；轮廓有开口、密度向外衰减。','深黑背景保留分离空间，前后景错开；发光区域连入环境而非像展柜中的完整模型。','蓝绿、银白为主，少量粉红、青黄与蓝紫干涉边光，固定意象颜色贯穿各章。','全曲只有一个L2意象，不使用L3；关系由两处光的距离和流向表达。'],'色彩演变':{'C1':'蓝绿流场带少量粉白、浅黄闪点，亮而柔。','C2':'冷蓝雨线增强，粉白/青白两处光退开。','C3':'蓝紫与绿色光纤回旋，粉白与青白轻微回暖。','C4':'虹彩逐渐稀薄，冷白微点和少量暖边光留在近黑中。'},'版本约束':'新一轮所有方向共用2.0；R2只改导演，不改意象原型。'}
save(R/'02_编剧/motif_bank.json',bank)
(R/'02_编剧/整曲理解.md').write_text('# 整曲理解\n\n明亮回忆与失去并存：曾靠近的关系被风雨隔开，再次回望和靠近后仍留下距离。画面用两处散光和天气流向承载这些变化；小花只作为短暂成形的回忆，不把歌词名词陈列成物件。\n\n本轮将上一轮的双手、茎叶、可数瓣数移除。全曲只有一个L2花形，L1天气与L0–L1散光是主体；密度增强表现拉扯，不等于欢庆。\n',encoding='utf-8')
chapters=read(H/'02_编剧/chapters.json')
configs=[
 ('旧光短暂聚拢','两处散光相叠，小花轮廓从流场一角短暂显出','舒缓的蓝绿弧流从前景掠过','两处辉光的稀薄边缘相互重叠','冰蓝小花轮廓在侧上方局部成形','成形','先看到光流和微粒，再在局部看出一朵小花','从流散中出现片刻聚合','相叠而松散的两处光'),
 ('雨把光分开','斜向微粒流把两处辉光分隔，花形被牵拉成断续光弧','冷蓝斜雨流穿过中央黑隙','粉白与青白辉光退到对角两侧','冰蓝花形只剩几段分离的圆弧薄光','半成形','斜向展开的流场，两处光之间是斜雨与黑色空隙','回流转斜雨，叠光被分开','两处散光之间的距离'),
 ('又近了一点','两处散光沿回旋曲线再次相向，仍留一道细黑隙','细光纤绕弯回旋，密度向中心缓慢回聚','两处辉光相向接近，但最亮处仍分离','小花在回旋侧边断续聚成简单轮廓','成形','清晰细点在前、虚化花形在后，主曲线经过但不封住黑隙','斜雨变稀，流向重新相向','靠近但尚未重合'),
 ('只剩经过的光','两处辉光沿不同方向流散，花形的记忆逐渐消解','稀薄风流经过大块深黑空隙','一处光成为近侧弱亮云，另一处远去并变稀','冰蓝花形残留短弧，边缘融入星尘','半成形','一近一远的不对称流场，松散边缘与小片余光','相向回流最终错开，亮处减少','余光与没有闭合的距离')
]
for ch,cfg in zip(chapters,configs):
 name,para,weather,lights,flower,phase,comp,trans,hold=cfg
 ch.update({'名称':name,'歌词转述':para,'叙事作用':para,'出场意象':[{'id':'M1','状态':weather,'成形程度':'流散'},{'id':'M2','状态':lights,'成形程度':'半成形'},{'id':'M3','状态':flower,'成形程度':phase}],'粒子环境':weather,'色彩':bank['色彩演变'][ch['id']],'构图与镜头':comp,'与上一章的转变':trans,'本章保持':hold,'关键帧说明':'章节目标帧的L2清晰程度有成形/半成形区别；时间轴的每句成形标签保留，后续动态需按事件变化。','motif_version':'2.0','L3使用':False})
save(R/'02_编剧/chapters.json',chapters)
styles=[
 {'id':'A','name':'虹彩流雾','folder':'A2_虹彩流雾','description':'主方向：对齐参考的粉绿虹彩薄光、漂浮星尘、失焦光晕与局部花形，主体融在流场里。','treatment':'薄而近乎透明的虹彩光弧与细密星尘交织，粉红和青绿干涉边光轻微闪现，前景一小段粒子流清楚、后景大部分柔焦，亮处柔软扩散而中心仍有细粒'},
 {'id':'B','name':'柔焦光纤','folder':'B2_柔焦光纤','description':'探索方向：靠近参考中虚化花朵与光纤丝带，以景深和连续细丝表达记忆的远近。','treatment':'细密平行光纤组成轻柔弯曲的波带，前景只有短段银白纤维对焦、后方透光区域虚化成蓝紫与青绿光晕，尺度不同的粒点沿波带流散'},
 {'id':'C','name':'脉冲点阵','folder':'C2_脉冲点阵','description':'探索方向：借触手管道图的有序彩色点阵和模糊流束，仅取粒子排列与流向，不画实体管道。','treatment':'红绿蓝微点与冷白点沿几束弯曲流线有序排布，点阵随景深从清楚渐变为柔焦光云，束与束之间露出黑色，局部光丝像轻薄的流体膜'}
]
save(R/'03_导演/styles.json',styles)
(R/'03_导演/风格方向.md').write_text('# 本次重做：半具象 2.0\n\n'+'\n\n'.join(f'**{s["id"]} {s["name"]}**：{s["description"]}' for s in styles)+'\n\n所有方向共用三意象：天气流场L1、两处散光L0–L1、唯一小花L2；本轮不使用L3。旧版A/B/C属用户否定的花与手方向，不计入这轮张数或通过率。\n',encoding='utf-8')
refs={k:str(R/'01_输入/参考图'/v) for k,v in {'flower':'02_透明花朵与发光能量线.jpg','blur':'03_虚化花朵与光纤丝带.jpg','dots':'05_触手管道与点阵粒子.jpg','blue':'09_蓝色虚化小花与彩色粒子光带.jpg'}.items()}
refsets={'C1':['flower','blue'],'C2':['dots','flower'],'C3':['blur','blue'],'C4':['blur','dots']}
variants={
 'C1':['弯曲流场占画面下半部，两处散光在中下方轻轻重叠，小花形在左上局部闪现，主体像流动中的短暂停帧','让一段清晰微粒光波从右前景绕过，后方两处散光互相渗入，小花轮廓在远侧柔焦处隐约可辨','采用倾斜的宽景流场，两处光从左下向右上叠合，小花只在转弯处显出一圈不完整轮廓'],
 'C2':['两处散光分别停在左下与右上，一束稀疏斜雨粒子从中间划过，花形被拉散为几个松开的弧段','让冷白微点斜向下落，粉白与青白两处亮度团向两侧退开，小花轮廓在远处散成宽松弧光','低角度般的流束从近景横穿，两处散光被黑色间隔和斜雨隔开，冰蓝圆弧片向同一侧飘散'],
 'C3':['两束细粒流沿回旋弧线再次靠近，两处光的明亮区之间留窄黑隙，小花在侧上方短暂聚成松散轮廓','前景清楚的光纤绕出一条弯曲路径，后方粉白与青白散光相向却错开，小花轮廓藏在一侧虚化光晕中','让两处散光在前后不同深度靠近，中间仍有一道黑隙，一朵小花的简化光弧在回流边缘出现'],
 'C4':['一处散光停在左侧近景，另一处沿右上方向远去，花形消解为两三段冰蓝弧光，中央保留深黑空隙','两处散光的轨迹朝不同方向展开，一近一远，仅有短暂小花残影被拉成细点，流场变稀','让弱亮的近侧光云和远处小片辉光形成对角关系，冰蓝花形残弧沿稀薄流场散开，大部分画面回到黑色']
}
jobs=[]
for sty in styles:
 for ch in chapters:
  n=3 if sty['id']=='A' else 2
  pair=refsets[ch['id']].copy()
  if sty['id']=='B':pair=['blur', 'blue' if ch['id'] in ['C1','C3'] else 'flower']
  if sty['id']=='C':pair=['dots', 'flower' if ch['id'] in ['C1','C2'] else 'blur']
  for i in range(n):
   cid=ch['id'];jid=f'S2_{cid}_{sty["id"]}_R1_{i+1:02d}'
   prompt='以所附两张参考图的画面区域为材质与光效依据，重新构图为宽幅16:9单张音乐视觉关键帧，'+fixed['M1']+'，'+fixed['M2']+'，'+fixed['M3']+'，当前状态是'+variants[cid][i]+'，'+sty['treatment']+'，TouchDesigner风格噪波流体的瞬时形态，局部光点锐利与大片柔焦交错、薄光互相渗透、花形只占局部且具有断口和消散边缘，暗黑背景，无文字、无界面、无水印。'
   j={'id':jid,'key_idea':ch['名称'],'set_design':ch['粒子环境']+'，关系由两处散光的间距表达','image_prompt':prompt,'注入的意象外观':fixed,'具象度':'M1 L1；M2 L0–L1；M3 L2（本章'+ch['出场意象'][2]['成形程度']+'）','motif_version':'2.0','chapter_id':cid,'方向':sty['id'],'round':1,'variant':i+1,'output':f'04_生图/{sty["folder"]}/R1/{cid}/{jid}.png','request':{'prompt':prompt,'referenced_image_paths':[refs[k] for k in pair],'transparent_background':False},'变体焦点':variants[cid][i],'status':'pending'}
   jobs.append(j)
  save(R/f'03_导演/{sty["folder"]}/{ch["id"]}.json',{'key_idea':ch['名称'],'set_design':ch['粒子环境'],'image_prompt':jobs[-n]['image_prompt'],'注入的意象外观':fixed,'具象度':jobs[-n]['具象度'],'motif_version':'2.0','candidate_prompts':jobs[-n:]})
save(R/'03_导演/imagegen_jobs_R1_半具象.json',jobs)
save(R/'logs/半具象_预评审观察.json',[])
print('Prepared 28 R1 jobs; archived old design, preserved old images/page; motif version 2.0')
