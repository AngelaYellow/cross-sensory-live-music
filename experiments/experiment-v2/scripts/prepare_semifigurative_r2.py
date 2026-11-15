from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text('utf-8-sig'))
def save(p,x):(R/p).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
bank=read('02_编剧/motif_bank.json');chapters=read('02_编剧/chapters.json');obs=read('logs/半具象_预评审观察.json')
fixed={m['id']:m['固定外观'] for m in bank['motifs']}
states={
'C1':['两处低亮长雾在下方缓慢相叠，重叠部分仍清楚透出微粒，左后方偶然聚起很小的一处虚焦冰蓝花影，轻柔虹彩风带经过前景','近处一小段银白粒流清晰，后方粉白和青白长雾柔软相叠，远侧冰蓝花形只短暂显露圆弧，前后焦点错开','细碎微点沿不规则风向慢慢汇拢，两处稀薄长雾共享一片弱亮区域，冰蓝小花藏在靠边的朦胧光斑里'],
'C2':['粉白长雾停在左下，青白长雾退到右上，中间大块深黑被少量冷蓝斜雨穿过，唯一花的当前状态为左缘几个分开的短弧碎光','两处低亮长雾之间的黑色距离很宽，冷白细点从左上向右下缓慢下落，花只以远处一组低对比断弧留痕','前景微粒流在下边缘经过，两处散光在上方互相远离，中央斜雨细而清楚，花形的短弧被拉成同一方向的细点'],
'C3':['两处低亮长雾沿柔软回旋流线相向靠近，最亮处之间保持细窄而清楚的黑缝，唯一小花在右上后景虚焦地局部成形','前景细粒流从黑缝下方绕过，两处朦胧辉光从左右接近并停在黑缝两边，冰蓝小花只在远侧雾里显出断续的圆弧','粉白与青白长雾在不同景深中重新靠近，中央仍保留窄黑隙，极薄的冰蓝花弧在一侧回流里短暂聚拢'],
'C4':['近左下留下一片很淡的粉白长雾，右上只有远处微小且稀疏的青白点群，中央大面积深黑，冰蓝花的残痕只是左边两段短弧和少量飘散细点','两处散光分别朝左下和右上流走，远处青白光的密度明显低于近处，花的当前状态是宽松分开的极淡弧痕，周围是缓慢流散星尘','黑色占画面约三分之二，近侧一团低亮粉白微雾与远侧一小片青白残光形成距离，冰蓝花弧几乎化开，只在边角留下简短的弯曲细点']}
reasons={
'C1':'R1的叠光偏亮、花过完整：降低辉光峰值，让小花退入虚焦层，保留叠合与细粒。',
'C2':'R1部分候选把两处散光画成两朵花：改为低亮长雾并强调宽黑隙、细斜雨和唯一花的短弧残痕。',
'C3':'R1部分光带填满黑缝：让粒流从缝下绕过，两处亮度峰停在缝两边，小花局部成形。',
'C4':'R1两处辉光过旺、残花像盛放：压低亮度，远处缩小变稀，大块黑色，短弧只留角落。'}
refs={k:str(R/'01_输入/参考图'/v) for k,v in {'flower':'02_透明花朵与发光能量线.jpg','blur':'03_虚化花朵与光纤丝带.jpg','dots':'05_触手管道与点阵粒子.jpg','blue':'09_蓝色虚化小花与彩色粒子光带.jpg'}.items()}
pairs={'C1':[['flower','blur'],['blur','blue'],['flower','dots']],'C2':[['blur','dots']]*3,'C3':[['blue','blur'],['flower','blur'],['blue','dots']],'C4':[['dots','blur'],['blur','flower'],['dots','blue']]}
jobs=[]
for ch in chapters:
 cid=ch['id']
 evidence=[x['id'] for x in obs if x['id'].startswith('S2_'+cid+'_A_R1_')]
 for i,state in enumerate(states[cid],1):
  jid=f'S2_{cid}_A_R2_{i:02d}'
  prompt='以所附参考图的画面区域作光效与材质参照重新构图，宽幅16:9单张音乐视觉关键帧，TouchDesigner流体噪波形成的虹彩微光与松散星尘，先感到流散的光再察觉局部花形，'+fixed['M1']+'，'+fixed['M2']+'，'+fixed['M3']+'，当前瞬间为'+state+'，两处辉光均呈不规则的柔长雾状，雾的中心也能透出细碎黑色间隙，花形的面积很小并融在流场里，粉绿虹彩只在极薄光边显现，大片后景柔焦和少量前景清晰微点交错，细丝的疏密不均匀而彼此错落，整体亮度柔和且黑色清楚，暗黑背景，无文字、无界面、无水印。'
  j={'id':jid,'key_idea':ch['名称'],'set_design':state,'image_prompt':prompt,'注入的意象外观':fixed,'具象度':'M1 L1；M2 L0–L1；M3 L2（本章'+ch['出场意象'][2]['成形程度']+'）','motif_version':'2.0','chapter_id':cid,'方向':'A','round':2,'variant':i,'output':f'04_生图/A2_虹彩流雾/R2/{cid}/{jid}.png','request':{'prompt':prompt,'referenced_image_paths':[refs[k] for k in pairs[cid][i-1]],'transparent_background':False},'改写依据':reasons[cid],'来源评审':evidence,'变体焦点':state,'status':'pending'}
  jobs.append(j)
save('03_导演/imagegen_jobs_R2_半具象.json',jobs)
(R/'03_导演/R2改写记录_半具象.md').write_text('# R2改写依据\n\n所有改写来自本轮28张R1实际原图观察；使用相同2.0意象固定外观，保持歌词、时间、三意象身份，仅调整密度、景深、间距和花的成形状态。每章三张，均用内置imagegen。\n\n'+'\n\n'.join('**'+c+'**：'+v for c,v in reasons.items())+'\n\n参照为用户原图的不同组合，不用单张生成图锁定全曲。所有失败候选保留，风格相似度为人工视觉预评审，不是模型客观测量。\n',encoding='utf-8')
print('12 R2 jobs ready')
