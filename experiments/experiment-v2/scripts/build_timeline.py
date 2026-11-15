"""Match public lyric sequence to local vocal ASR; export lyric-free timeline.

Confidence is a disclosed heuristic, not a calibrated probability.
"""
from pathlib import Path
import os,json,re,difflib,csv,subprocess
import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from opencc import OpenCC
R=Path(__file__).resolve().parents[1]
P=R/'01_输入/本地私有'; O=R/'01_时间骨架';O.mkdir(exist_ok=True)
def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
cc=OpenCC('t2s')
def norm(s):
    return re.sub(r'[^\u4e00-\u9fffA-Za-z]','',cc.convert(s)).lower()

def main():
    lines=json.loads((P/'public_lyrics.json').read_text('utf-8'))['lines']
    asr=json.loads((P/'asr_words.json').read_text('utf-8'))
    achars=[];atimes=[];aprobs=[]
    for seg in asr['segments']:
        for w in seg['words']:
            s=norm(w['word'])
            for i,c in enumerate(s):
                achars.append(c);atimes.append((w['start']+(w['end']-w['start'])*i/max(len(s),1),w['start']+(w['end']-w['start'])*(i+1)/max(len(s),1)));aprobs.append(w['probability'])
    expected=''.join(norm(l['text']) for l in lines);actual=''.join(achars)
    mapping={}
    for block in difflib.SequenceMatcher(None,expected,actual,autojunk=False).get_matching_blocks():
        for i in range(block.size):mapping[block.a+i]=block.b+i
    rough=[]
    for li,l in enumerate(lines):
        # Local time windows prevent the repeated chorus from matching another verse.
        s=norm(l['text'])
        upper=lines[li+1]['public_start'] if li+1<len(lines) else 269.747
        candidates=[i for i,t in enumerate(atimes) if l['public_start']-1.2<=t[0]<upper+.65]
        local=''.join(achars[i] for i in candidates)
        idx=[]
        for block in difflib.SequenceMatcher(None,s,local,autojunk=False).get_matching_blocks():
            idx.extend(candidates[block.b+j] for j in range(block.size))
        coverage=len(idx)/max(len(s),1)
        rough.append({'idx':idx,'coverage':coverage})
    offsets=[atimes[q['idx'][0]][0]-l['public_start'] for l,q in zip(lines,rough) if q['coverage']>.7 and q['idx']]
    offset=float(np.median(offsets)) if offsets else 0.
    vocals,sr=sf.read(P/'vocals.wav',dtype='float32',always_2d=True);v=vocals.mean(axis=1)
    hop=int(sr*.02);n=len(v)//hop
    rms=np.sqrt(np.mean(v[:n*hop].reshape(n,hop)**2,axis=1));db=20*np.log10(np.maximum(rms,1e-8));vt=np.arange(n)*.02+.01
    # Conservative energy gate; leakage and quiet singing mean this is a proxy.
    threshold=max(-46.,float(np.percentile(db,15)+10))
    active=db>threshold
    duration=json.loads((R/'01_输入/source_manifest.json').read_text('utf-8'))['duration']
    units=[];private=[]
    for i,(l,q) in enumerate(zip(lines,rough)):
        pred=l['public_start']+offset;idx=q['idx']
        idx=[x for x in idx if abs(atimes[x][0]-pred)<9]
        good=bool(idx) and q['coverage']>=.5
        next_pred=lines[i+1]['public_start']+offset if i+1<len(lines) else duration-.8
        if good:
            start=atimes[idx[0]][0];end=atimes[idx[-1]][1]
            prob=float(np.mean([aprobs[x] for x in idx]))
            confidence=min(.95,.35+.45*q['coverage']+.15*prob)
            method='公开句序列与人声Whisper字符锚点匹配'
            if abs(start-pred)>2.0:confidence=min(confidence,.6)
        else:
            # Public timing corrected by robust local anchor offset; inspect energy nearby.
            z=np.where((vt>pred-.7)&(vt<pred+.7)&active)[0]
            start=float(vt[z[0]]) if len(z) else pred
            end=min(next_pred-.15,start+max(1.2,len(norm(l['text']))*.30))
            confidence=.35;method='公开LRC+本地锚点中位偏移+人声能量（低置信度回退）'
        start=max(0.,start);end=min(duration,max(start+.15,end))
        if end>next_pred+.6:end=next_pred-.05;confidence=min(confidence,.55)
        units.append({'id':l['id'],'start':round(start,3),'end':round(max(start+.1,end),3),'confidence':round(confidence,3),'confidence_kind':'启发式匹配质量，非校准概率','alignment_method':method,'match_coverage':round(q['coverage'],3),'public_prior_start':l['public_start']})
        private.append({**units[-1],'text':l['text']})
    # Remove accidental overlap without splitting the text unit.
    for i in range(len(units)-1):
        if units[i]['end']>units[i+1]['start']:
            units[i]['end']=max(units[i]['start']+.1,units[i+1]['start']-.02)
            units[i]['confidence']=min(units[i]['confidence'],.55)
    # Structural boundaries keep full lyric units. Inst section begins at v1's strong 141.827 boundary.
    chorus1=units[17]['start'];chorus2=units[34]['start'];inst=141.827
    if units[24]['end']>inst:inst=units[24]['end']+.1
    bounds=[0.,chorus1,inst,chorus2,duration]
    verse=units[0]['start'];pre1=units[8]['start'];pre2=units[25]['start'];reprise=units[42]['start'];outro=min(duration,units[-1]['end']+.15)
    form=[('F1','前奏',0.,verse),('F2','主歌',verse,pre1),('F3','预副歌1',pre1,chorus1),('F4','副歌1',chorus1,inst),('F5','间奏/吉他solo候选',inst,pre2),('F6','预副歌2',pre2,chorus2),('F7','副歌2',chorus2,reprise),('F8','压缩副歌重述',reprise,outro),('F9','尾奏',outro,duration)]
    forms=[{'id':i,'label':label,'start':round(a,3),'end':round(b,3),'status':'歌词结构+v1边界的工作标签，待人耳确认'} for i,label,a,b in form if b>a]
    def vstats(a,b):
        m=(vt>=a)&(vt<b)
        return {'rms_dbfs_median':round(float(np.median(db[m])),2),'energy_active_ratio':round(float(np.mean(active[m])),3),'gate_dbfs':round(threshold,2),'caveat':'分离轨能量门限活动比例；伴奏泄漏或气声可能造成误差'} if m.any() else None
    paraphrases=['童年花影','记忆漂浮','童年摇摆','旧时延续','旋律唱名一','旋律唱名二','回望天空','花瓣试落','共同旧日','落瓣记忆','旧日空间','视线缺席','消逝雨天','愿重历雨','失去与勇气','再次询问','等待或离开','风中牵手','雨幕遮挡','盼望靠近','等待天晴','长久相伴','风把距离拉远','愿多相伴','最后分别','共同旧日','落瓣记忆','旧日空间','视线缺席','消逝雨天','愿重历雨','失去与勇气','再次询问','等待或离开','风中牵手','雨幕遮挡','盼望靠近','等待天晴','长久相伴','距离拉远','愿多相伴','最后分别','风中牵手重述','雨幕重述','靠近重述','晴天愿望重述','长久相伴重述','距离重述','相伴重述','分别余音']
    firsts={0,8,17,25,34,42};keys={17,18,19,21,22,24,34,35,36,38,39,41,42,43,46,47,49}
    for i,u in enumerate(units):
        ci=min(3,next((j for j in range(4) if bounds[j]<=u['start']<bounds[j+1]),3))
        u.update({'chapter_id':f'C{ci+1}','form_id':next((f['id'] for f in forms if f['start']<=u['start']<f['end']),forms[-1]['id']),'成形程度':'成形' if i in firsts|keys else '半成形','意象转述':paraphrases[i],'人声活动':vstats(u['start'],u['end'])})
    gaps=[];cursor=0.
    for u in units:
        if u['start']-cursor>.2:gaps.append({'start':round(cursor,3),'end':u['start'],'成形程度':'流散','type':'句间/器乐窗口','note':'歌词单元间空档；实际是否有尾音以人声活动比例核对','人声活动':vstats(cursor,u['start'])})
        cursor=max(cursor,u['end'])
    if duration-cursor>.2:gaps.append({'start':cursor,'end':duration,'成形程度':'流散','type':'尾声窗口','人声活动':vstats(cursor,duration)})
    d=dict(np.load(R.parent/'qingtian-mir-v1/02_MIR/features_full.npz'));t=d['frame_times']
    chapters=json.loads((R/'02_编剧/chapters.json').read_text('utf-8'))
    for i,ch in enumerate(chapters):
        a,b=bounds[i:i+2];m=(t>=a)&(t<b)
        energy=float(np.median(d['dbfs'][m]));centroid=float(np.median(d['centroid'][m]));vs=vstats(a,b)
        ch.update({'start':a,'end':b,'曲式段':[f['label'] for f in forms if f['start']<b and f['end']>a],'timing_status':'本地人声匹配+曲式工作边界；未人工确认', 'MIR强度':{'能量百分位':round(float(np.mean(d['dbfs']<=energy)*100),1),'RMS中位dBFS':round(energy,2),'明亮度':f'频谱质心中位数 {centroid:.0f} Hz','频谱质心Hz':round(centroid,1),'打击成分':round(float(np.median(d['percussive_ratio'][m])),4),'人声强度':f'分离人声RMS中位数 {vs["rms_dbfs_median"]} dBFS；能量活动比例 {vs["energy_active_ratio"]:.0%}','人声统计':vs},'歌词句编号':[u['id'] for u in units if u['chapter_id']==ch['id']]})
    save(R/'02_编剧/chapters.json',chapters)
    # Full-track click variants share phase and preserve playback speed.
    audio=O/'本地音频';audio.mkdir(exist_ok=True)
    yy,srate=sf.read(P/'source_44100.wav',dtype='float32',always_2d=True);mono=yy.mean(axis=1)
    beats=json.loads((R.parent/'qingtian-mir-v1/02_MIR/beats_and_onsets.json').read_text('utf-8'))
    fast=min(beats['tempo_candidates'],key=lambda b:abs(b['tempo_bpm']-136))
    bt=np.array(fast['beat_frames'])*512/22050
    click_records=[]
    for bpm,times in [(136,bt),(68,bt[::2])]:
        click=np.zeros_like(mono);ct=np.arange(int(.045*srate))/srate;pulse=.18*np.sin(2*np.pi*1150*ct)*np.exp(-ct*90)
        for sec in times:
            k=int(sec*srate);n2=min(len(pulse),len(click)-k)
            if k>=0 and n2>0:click[k:k+n2]+=pulse[:n2]
        mix=mono*.72+click;peak=float(np.max(abs(mix)))
        if peak>.98:mix*=.98/peak
        wav=audio/f'速度核对_{bpm}BPM.wav';mp3=wav.with_suffix('.mp3');sf.write(wav,mix,srate,subtype='PCM_16')
        subprocess.run(['ffmpeg','-y','-v','error','-i',str(wav),'-codec:a','libmp3lame','-q:a','4',str(mp3)],check=True)
        click_records.append({'label_bpm':bpm,'measured_bpm':fast['tempo_bpm']*(.5 if bpm==68 else 1),'audio':mp3.relative_to(R).as_posix(),'click_count':len(times),'phase':'136候选原节拍帧；68取同一序列隔一拍','playback_speed_changed':False})
    timeline={'version':'1.0','duration':duration,'source_sha256':json.loads((R/'01_输入/source_manifest.json').read_text('utf-8'))['sha256'],'method':'v1声学特征复用+htdemucs人声分离+faster-whisper small中文转录+公开歌词字符序列匹配','structure_model':'fallback; All-In-One导入失败，未运行SongFormer','lyric_public_to_local_offset_median':round(offset,3),'confidence_note':'启发式分值，低于0.65优先人工核对；不代表校准概率或人耳确认','chapters':[{'id':c['id'],'start':c['start'],'end':c['end']} for c in chapters],'form_sections':forms,'bridge':{'detected':False,'note':'未识别独立桥段，不为补齐类别虚构；末段暂标压缩副歌重述'},'lyric_units':units,'dispersal_events':gaps,'tempo_candidates':click_records,'manual_review':[{'id':u['id'],'start':u['start'],'end':u['end'],'reason':u['alignment_method'],'confidence':u['confidence']} for u in units if u['confidence']<.65]}
    timeline['method']='v1声学特征复用+htdemucs人声分离+faster-whisper small CPU int8中文转录+公开歌词字符序列匹配'
    timeline['asr_limit']='tiny初稿漏段；small权重最终成功缓存，音频读取兼容问题改用本地16kHz数组解决；关闭静音跳过，唱名、气声和重复歌词仍须人工核对'
    timeline['version']='1.1'
    private=[{**u,'text':l['text']} for u,l in zip(units,lines)]
    for u in units:
        ratio=u['人声活动']['energy_active_ratio']
        u['人声活动']['是否演唱估计']='主要活动' if ratio>=.5 else '间歇或弱活动'
    save(O/'timeline.json',timeline);save(P/'aligned_lyrics_private.json',private)
    with (O/'歌词句核对.tsv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,delimiter='\t');writer.writerow(['编号','起点秒','终点秒','章节','曲式','成形程度','置信度','短转述','人声RMS_dBFS'])
        for u in units:writer.writerow([u['id'],u['start'],u['end'],u['chapter_id'],u['form_id'],u['成形程度'],u['confidence'],u['意象转述'],u['人声活动']['rms_dbfs_median']])
    np.savez_compressed(O/'vocal_energy.npz',time=vt,rms_dbfs=db,active=active)
    # Compact listening/feature sheet, without lyric text.
    os.environ['MPLCONFIGDIR']=str(R/'.cache/matplotlib')
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    plt.rcParams['font.sans-serif']=['Microsoft YaHei'];plt.rcParams['axes.unicode_minus']=False
    fig,axs=plt.subplots(3,1,figsize=(15,6),sharex=True)
    axs[0].plot(t,d['dbfs'],lw=.5,color='#52798e');axs[0].set_ylabel('混音 dBFS')
    axs[1].plot(vt,db,lw=.4,color='#be9145');axs[1].axhline(threshold,color='#a55',ls='--',lw=.7);axs[1].set_ylabel('人声 dBFS')
    for u in units:axs[2].broken_barh([(u['start'],u['end']-u['start'])],(0,1),facecolors='#52798e' if u['confidence']>=.65 else '#bd7145')
    axs[2].set_yticks([]);axs[2].set_ylabel('歌词事件');axs[2].set_xlabel('本地音频时间（秒）；橙色为低置信度')
    for ax in axs:
        for i,b in enumerate(bounds[:-1]):ax.axvline(b,color='#444',ls=':',lw=.8)
        ax.set_xlim(0,duration)
    for i,ch in enumerate(chapters):axs[0].text((bounds[i]+bounds[i+1])/2,-5,ch['id'],ha='center')
    fig.tight_layout();fig.savefig(O/'时间骨架核对.png',dpi=130);plt.close(fig)
    print(json.dumps({'lyrics':len(units),'low_confidence':[u['id'] for u in units if u['confidence']<.65],'chapter_bounds':bounds,'local_offset':offset},ensure_ascii=False))

if __name__=='__main__':main()
