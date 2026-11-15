"""Adapt the existing offline gallery; preserve its tested layout and interactions."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'scripts/build_report.py').read_text('utf-8')
s=s.replace('imagegen_jobs_R1.json','imagegen_jobs_R1_半具象.json').replace('imagegen_jobs_R2.json','imagegen_jobs_R2_半具象.json').replace('logs/pre_review_observations.json','logs/半具象_预评审观察.json')
s=s.replace("'C':'所属方向风格'","'C':'参考风格匹配（A）/方向风格（B、C）'").replace("'F':'参考图的具象程度'","'F':'具象度上限（L3直接1分）'")
s=s.replace("return (r['total'],r['通过']=='yes',r['scores']['B'],r['scores']['D'],r['round'],-r['variant'])","return (r['通过']=='yes',r['total'],r['scores']['C'],r['scores']['B'],r['scores']['F'],r['round'],-r['variant'])")
s=s.replace("(r['total'],r['通过']=='yes',r['scores']['B'],r['scores']['D'],r['方向']=='A',r['方向']=='B')","(r['通过']=='yes',r['total'],r['scores']['C'],r['scores']['B'],r['scores']['F'],r['方向']=='A',r['方向']=='B')")
s=s.replace('各方向最高总分；同分优先状态、主体分离、较新轮次；全章同分主方向A优先，其次B；结果仍待人工决定','先通过，再总分；同分优先风格、状态、具象上限；全章再同分主方向A优先。人工未批准。')
s=s.replace('记忆里曾共同托住的明亮事物，经历风雨中的分离、隔着缝隙的再靠近，最后只留下未能握住的余温。声音变强时，画面表达拉扯与失去，并不自动转向欢庆。','旧光聚拢，被雨隔开，又近了一点，最后只剩经过的光。天气流场与两处散光贯穿四章，小花只是局部短暂成形的记忆。')
s=s.replace('候选是本章成形关键帧；章内其他演唱句为半成形，器乐与句间窗口为流散，具体见时间轴。','小花在C1/C3短暂成形，在C2/C4退成半成形短弧；天气和散光是主体。逐句时间标注用于后续动态，不代表整章一直保持此帧。')
s=s.replace('scripts/review_template.html','scripts/review_template_半具象.html')
(R/'scripts/build_semifigurative_report.py').write_text(s,encoding='utf-8')
t=(R/'scripts/review_template.html').read_text('utf-8')
t=t.replace('晴天 · 关键帧评审','晴天 · 半具象重做评审').replace('<small>关键帧评审</small>','<small>半具象重做 · 关键帧评审</small>')
t=t.replace('2 个贯穿意象','3 个贯穿意象').replace('整曲意象 · 为什么是花与手','整曲意象 · 天气、两处光与短暂花影').replace('同一组外观贯穿全曲，改变花瓣的聚散和双手的关系。花型、配色与组合是设计选择，歌词依据采用转述。','L1天气与L0–L1散光为主，只有一个L2小花意象。用疏密、间距、流向和成形程度改变状态；歌词依据采用转述。')
t=t.replace('关键帧展示成形主体；每个曲式段第一句及副歌关键句为成形，其余演唱句为半成形；前奏、间奏、尾声与句间窗口用流散事件记录，尾音是否仍在以人声活动值核对。','本轮章节关键帧的小花在C1/C3短暂成形，C2/C4以半成形残弧出现。时间轴保留逐句成形/半成形与句间流散工作标记，后续动态应按事件处理。')
t=t.replace('选最能表达各章状态的图；留意瓣数、两枚尖叶、五指、远手密度和轮廓粘连。部分候选偏离固定外观，评分中已记录。','先与本页四张参考对照柔焦、微粒、薄光和半具象，再判断聚拢/分开/再靠近/流散。留意散光花化、花影重复、过亮光团和黑隙消失。')
t=t.replace('03_导演/R2改写记录.md','03_导演/R2改写记录_半具象.md')
t=t.replace('src="04_生图/A_透明光膜/R2/C1/C1_A_R2_01.png" alt="第一章透明光膜方向推荐图"','src="04_生图/B2_柔焦光纤/R1/C1/S2_C1_B_R1_02.png" alt="第一章柔焦光纤候选图"')
t=t.replace('预评审规则：A–F 每项至少 3 分，合计至少 22 分；评分以实际图像为依据。D 项不等于已完成粒子资产制作。','预评审规则：A–F每项至少3分，合计至少22分。C项对A方向直接对照用户参考；F项出现L3主体直接1分。评分为Codex视觉判断，待人工决定；D项不等于已制作粒子资产。')
refs=[('02_透明花朵与发光能量线.jpg','虹彩薄光 / 星尘'),('03_虚化花朵与光纤丝带.jpg','局部对焦 / 光纤'),('05_触手管道与点阵粒子.jpg','点阵疏密 / 流向'),('09_蓝色虚化小花与彩色粒子光带.jpg','虚焦花影 / 流散')]
refhtml='<section class="reference-strip" aria-label="本轮主参考"><div><h2>先对照风格</h2><p>四张原始截图的画面区域。点击查看完整截图；借材质与景深，重新组织画面。</p><p><a href="评审页_旧版_花与手.html">上一轮 · 用户已否定风格，仅留对照</a></p></div><div class="reference-grid">'+''.join(f'<figure><a class="reference-window" href="01_输入/参考图/{f}" target="_blank" rel="noopener"><img src="01_输入/参考图/{f}" alt="用户参考：{label}"></a><figcaption>{label}</figcaption></figure>' for f,label in refs)+'</div></section>'
t=t.replace('<div class="overview">',refhtml+'<div class="overview">')
t=t.replace('</style>','\n.reference-strip{display:grid;grid-template-columns:260px 1fr;gap:30px;margin:24px 0;align-items:center}.reference-strip h2{font-size:23px}.reference-strip p{font-size:13px;color:var(--muted)}.reference-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}.reference-grid figure{margin:0}.reference-window{display:block;position:relative;aspect-ratio:1280/1153;overflow:hidden;background:#000}.reference-window img{width:100%;height:auto;position:absolute;left:0;top:-35.9%}.reference-grid figcaption{font-size:12px;color:var(--muted);margin-top:6px}@media(max-width:1000px){.reference-strip{grid-template-columns:1fr;gap:10px}}@media(max-width:480px){.reference-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}\n</style>')
(R/'scripts/review_template_半具象.html').write_text(t,encoding='utf-8')
v=(R/'scripts/verify_review.cjs').read_text('utf-8').replace("'logs','ui'","'logs','ui_半具象'")
(R/'scripts/verify_semifigurative_review.cjs').write_text(v,encoding='utf-8')
print('New report builder, template, offline verifier prepared')
