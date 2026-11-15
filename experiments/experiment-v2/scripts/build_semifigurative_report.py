"""Build the offline review from actual image receipts and visual observations."""
from pathlib import Path
import json,html,collections
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text('utf-8-sig'))
def save(p,d):(R/p).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def esc(s):return html.escape(str(s),quote=True)
def tm(s):return f'{int(s)//60:02d}:{s%60:06.3f}'
criteria={'A':'意象与固定外观','B':'章节成形与状态','C':'参考风格匹配（A）/方向风格（B、C）','D':'主体分离与粒子化潜力','E':'歌词语义对应','F':'具象度上限（L3直接1分）'}
jobs=read('03_导演/imagegen_jobs_R1_半具象.json')+read('03_导演/imagegen_jobs_R2_半具象.json')
obs={x['id']:x for x in read('logs/半具象_预评审观察.json')}
styles=read('03_导演/styles.json');chapters=read('02_编剧/chapters.json');motifs=read('02_编剧/motif_bank.json');timeline=read('01_时间骨架/timeline.json')
records=[];grouped=collections.defaultdict(list)
for j in jobs:
    assert j['id'] in obs,j['id']
    receipt=read(str(Path(j['output']).with_suffix('.json')))
    assert receipt['image_prompt']==j['image_prompt'] and (R/j['output']).exists()
    ob=obs[j['id']];total=sum(ob['scores'].values());passed=min(ob['scores'].values())>=3 and total>=22
    rec={**receipt,**ob,'total':total,'通过':'yes' if passed else 'no','reviewer':'Codex主代理逐张观察的预评审，非用户批准','review_method':'对实际生成原图进行视觉检查；可粒子化为静态结构判断，未做Unity转换或性能测试'}
    records.append(rec);grouped[(j['方向'],j['round'])].append(rec)
for (style,rnd),rows in grouped.items():
    folder=next(s['folder'] for s in styles if s['id']==style)
    save(f'04_生图/{folder}/R{rnd}/review.json',{'criteria':criteria,'pass_rule':'每项>=3且总分>=22','images':rows})
def rank(r):return (r['通过']=='yes',r['total'],r['scores']['C'],r['scores']['B'],r['scores']['F'],r['round'],-r['variant'])
recommendations=[]
for ch in chapters:
    tops=[]
    for s in styles:
        rows=[r for r in records if r['chapter_id']==ch['id'] and r['方向']==s['id']]
        best=max(rows,key=rank);tops.append(best)
    best=max(tops,key=lambda r:(r['通过']=='yes',r['total'],r['scores']['C'],r['scores']['B'],r['scores']['F'],r['方向']=='A',r['方向']=='B'))
    recommendations.append({'chapter_id':ch['id'],'directions':{r['方向']:r['id'] for r in tops},'recommended_id':best['id'],'reason':best['reason'],'selection_rule':'先通过，再总分；同分优先风格、状态、具象上限；全章再同分主方向A优先。人工未批准。'})
save('04_生图/recommendations.json',recommendations)
save('04_生图/全部预评审.json',{'criteria':criteria,'images':records,'recommendations':recommendations})
byid={r['id']:r for r in records}
def image_button(r,klass=''):
    return f'<button class="image-button {klass}" data-id="{r["id"]}" aria-label="放大 {r["id"]}，{r["total"]}分，预评审{r["通过"]}"><img src="{esc(r["output"])}" alt="{r["chapter_id"]} {r["方向"]}方向第{r["round"]}轮候选{r["variant"]}" width="{r["width"]}" height="{r["height"]}" decoding="async"></button>'
intro='旧光聚拢，被雨隔开，又近了一点，最后只剩经过的光。天气流场与两处散光贯穿四章，小花只是局部短暂成形的记忆。'
nav=''.join(f'<a href="#{c["id"]}">{c["id"]} {esc(c["名称"])}</a>' for c in chapters)
motif_html=''.join(f'<article><h3>{esc(m["名称"])}</h3><p>{esc(m["承载的意"])}</p><p class="muted">依据：{esc(m["歌词依据"])}</p><p>{esc(m["选择理由"])}</p><details><summary>固定外观与可变状态</summary><p>{esc(m["固定外观"])}</p><p>{esc(" → ".join(m["可变状态"]))}</p></details></article>' for m in motifs['motifs'])
style_html=''.join(f'<p><strong>{s["id"]} · {esc(s["name"])}</strong>　{esc(s["description"])}</p>' for s in styles)
table=''.join(f'<tr><th>{c["id"]}</th><td>{tm(c["start"])}–{tm(c["end"])}</td><td>{esc(" / ".join(c["曲式段"]))}</td><td>{esc(c["叙事作用"])}</td></tr>' for c in chapters)
audios=''.join(f'<div class="audio-item"><label for="a{t["label_bpm"]}">{t["label_bpm"]} BPM · {"主脉冲" if t["label_bpm"]==68 else "细分脉冲"}</label><audio id="a{t["label_bpm"]}" controls preload="metadata" src="{esc(t["audio"])}"></audio><a href="{esc(t["audio"])}">打开核对音频</a></div>' for t in sorted(timeline['tempo_candidates'],key=lambda t:t['label_bpm']))
chapter_html=''
for ch,rec in zip(chapters,recommendations):
    winner=byid[rec['recommended_id']]
    cols=''
    for s in styles:
        top=byid[rec['directions'][s['id']]]
        rows=[r for r in records if r['chapter_id']==ch['id'] and r['方向']==s['id']]
        thumbs=''.join(f'<div class="candidate">{image_button(r)}<div class="candidate-label"><span>R{r["round"]} · {r["variant"]:02d}</span><span class="{"pass" if r["通过"]=="yes" else "fail"}">{r["total"]}/30 · {"通过" if r["通过"]=="yes" else "未通过"}</span></div></div>' for r in rows)
        cols+=f'<article class="direction"><header><h3><span>{s["id"]}</span> {esc(s["name"])}</h3><span class="muted">{len(rows)} 张候选</span></header>{image_button(top,"featured")}<div class="best-label">方向推荐 · {top["id"]} <strong>{top["total"]}/30</strong></div><p class="direction-reason">{esc(top["reason"])}</p><div class="thumbs">{thumbs}</div></article>'
    states='；'.join(m['状态'] for m in ch['出场意象'])
    chapter_html+=f'<section class="chapter" id="{ch["id"]}"><div class="chapter-heading"><div class="chapter-num">{ch["id"]}</div><div><h2>{esc(ch["名称"])}</h2><p class="chapter-time">{tm(ch["start"])} — {tm(ch["end"])} · {esc(" / ".join(ch["曲式段"]))}</p><p>{esc(ch["歌词转述"])}</p></div></div><p class="state-line"><strong>本章画面</strong> {esc(states)}</p><details class="chapter-details"><summary>转变、保持与声学依据</summary><p>转变：{esc(ch["与上一章的转变"])}；保持：{esc(ch["本章保持"])}</p><p>能量百分位 {ch["MIR强度"]["能量百分位"]} · {esc(ch["MIR强度"]["明亮度"])} · 打击成分 {ch["MIR强度"]["打击成分"]} · {esc(ch["MIR强度"]["人声强度"])}</p><p>小花在C1/C3短暂成形，在C2/C4退成半成形短弧；天气和散光是主体。逐句时间标注用于后续动态，不代表整章一直保持此帧。</p></details><div class="recommend"><span>本章推荐</span><button data-id="{winner["id"]}">查看 {winner["id"]}</button><strong>{winner["total"]}/30</strong><p>{esc(rec["reason"])}</p></div><div class="direction-grid">{cols}</div></section>'
low=''.join(f'<tr><th>{u["id"]}</th><td>{tm(u["start"])}–{tm(u["end"])}</td><td>{u["confidence"]:.2f}</td><td>{esc(u["reason"])}</td></tr>' for u in timeline['manual_review'])
data={'images':records,'criteria':criteria}
template=(R/'scripts/review_template_半具象.html').read_text('utf-8')
values={'INTRO':intro,'NAV':nav,'MOTIFS':motif_html,'STYLES':style_html,'TABLE':table,'AUDIOS':audios,'CHAPTERS':chapter_html,'LOW':low,'LOWCOUNT':str(len(timeline['manual_review'])),'PASSCOUNT':str(sum(r['通过']=='yes' for r in records)),'DATA':json.dumps(data,ensure_ascii=False).replace('</','<\\/')}
for key,value in values.items():template=template.replace('@@'+key+'@@',value)
assert '@@' not in template
(R/'评审页.html').write_text(template,encoding='utf-8')
print(json.dumps({'images':len(records),'pass':sum(r['通过']=='yes' for r in records),'recommended':[r['recommended_id'] for r in recommendations]},ensure_ascii=False))
