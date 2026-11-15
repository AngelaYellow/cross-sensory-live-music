"""Apply the finish review's six concrete UI corrections once."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[1]
p=R/'scripts/review_template.html';s=p.read_text('utf-8')
old='<header class="top"><p class="eyebrow">EXPERIMENT V2 · 2026.11.15</p><h1>'
assert old in s
s=s.replace(old,'<header class="top"><h1>')
s=s.replace('<h2 id="viewer-title"></h2>','<h2 id="viewer-title"><span id="viewer-id"></span><span id="viewer-status"></span></h2>')
s=s.replace('关闭 ×','关闭').replace('← 上一张','上一张').replace('下一张 →','下一张')
s=s.replace("el('viewer-title').textContent=r.id+' · '+r.total+'/30 · '+(r['通过']==='yes'?'预评审通过':'预评审未通过');","el('viewer-id').textContent=r.id+' · '+r.total+'/30';el('viewer-status').textContent=r['通过']==='yes'?'预评审通过':'预评审未通过';")
s=re.sub(r'<section class="audio-section".*?</section>','''<section class="audio-section" aria-label="速度听感核对"><div class="audio-links"><strong>速度听感核对</strong><a href="01_时间骨架/本地音频/速度核对_68BPM.mp3">68 BPM 音频</a><a href="01_时间骨架/本地音频/速度核对_136BPM.mp3">136 BPM 音频</a></div><details><summary>展开播放器与速度说明</summary><p>两条都是原曲原速，只叠加不同密度的滴声；68 与 136 是同一节拍相位的两种层级解释，听感速度留待你确认。</p><div class="audios">@@AUDIOS@@</div></details></section>''',s,flags=re.S)
css='''
/* Finish review: compact lead-in, cohesive controls, unbroken status. */
::selection{background:#dfc18c;color:#16181a}
*{scrollbar-width:thin;scrollbar-color:#717878 #202325}
::-webkit-scrollbar{width:10px;height:10px}
::-webkit-scrollbar-track{background:#202325}
::-webkit-scrollbar-thumb{background:#717878;border:2px solid #202325}
.top{padding-bottom:18px}
.overview{padding-top:8px}
.overview>details{padding:8px 0}
.nav{padding-top:10px}
.audio-section{margin-top:14px}
.audio-links{display:flex;gap:12px 24px;align-items:center;flex-wrap:wrap;font-size:14px}
.audio-section>details{font-size:13px;margin-top:10px}
.audio-section>details p{color:var(--muted)}
.recommend{border-left:0;border-bottom:1px solid var(--line);padding:8px 14px}
.chapter-time{font-size:13px;color:var(--muted);font-variant-numeric:tabular-nums;margin-top:8px}
#viewer-title{display:flex;gap:4px 12px;flex-wrap:wrap;align-items:center}
#viewer-status{font-size:12px;white-space:nowrap;color:var(--muted)}
@media(min-width:721px){main{padding-top:30px}h1{font-size:42px}.intro{font-size:16px;margin:12px 0}.chapter{padding-top:32px}}
'''
s=s.replace('</style>',css+'</style>')
p.write_text(s,encoding='utf-8')
p=R/'scripts/build_report.py';s=p.read_text('utf-8')
old='<p class="eyebrow">{tm(ch["start"])} — {tm(ch["end"])} · {esc(" / ".join(ch["曲式段"]))}</p><h2>{esc(ch["名称"])}</h2>'
new='<h2>{esc(ch["名称"])}</h2><p class="chapter-time">{tm(ch["start"])} — {tm(ch["end"])} · {esc(" / ".join(ch["曲式段"]))}</p>'
assert old in s
s=s.replace(old,new).replace('{winner["id"]} ↗','查看 {winner["id"]}')
p.write_text(s,encoding='utf-8')
print('Applied 6 finish-review UI corrections')
