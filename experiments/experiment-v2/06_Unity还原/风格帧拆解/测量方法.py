"""仅分析风格帧和生成研究标注；不读取或修改 Unity 工程。"""
from pathlib import Path
import json, hashlib, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates

OUT = Path(__file__).resolve().parent
SRC = OUT.parent.parent / '05_风格帧定稿'
FONT = 'C:/Windows/Fonts/msyh.ttc'
def font(n): return ImageFont.truetype(FONT, n)
COLORS = ['#F6B5E8','#F8D879','#76E7FC','#C4A7FF','#A9ED91','#6FA3FF','#FF8B76']
NAMES = ['柔光雾 / 两处光ROI','光纤丝带（代表区）','星尘（代表区）','离焦光斑（代表区）','花形 / 残弧','斜雨（可见证据）','黑隙（测量剖面）']
NEGATIVE = {
 'C1': [[.48,.01],[.72,.01],[.70,.13],[.58,.19]],
 'C2': [[.21,.08],[.42,.10],[.64,.42],[.85,.72],[.81,.87],[.60,.58],[.44,.43]],
 'C3': [[.39,.56],[.49,.51],[.56,.43],[.52,.51],[.43,.57]],
 'C4': [[.26,.06],[.86,.06],[.70,.29],[.58,.42],[.46,.58],[.30,.58],[.36,.39]]
}
CONFIG = {
 'C1': {'file':'C1_旧光短暂聚拢.png','rois':[[.12,.18,.40,.43],[.35,.35,.60,.57]],
        'fiber':[[.35,.69],[.50,.60],[.66,.64],[.84,.48],[.98,.27],[.99,.51],[.78,.68],[.60,.73],[.49,.65]],
        'dust':[.18,.26,.43,.46], 'bokeh':[.67,.78,.95,.98], 'flower':[.73,.08,.86,.23], 'rain':None},
 'C2': {'file':'C2_雨把光分开.png','rois':[[.01,.56,.50,.96],[.60,.03,.99,.44]],
        'fiber':[[.10,.50],[.24,.45],[.32,.47],[.42,.61],[.56,.60],[.65,.72],[.68,.88],[.58,.75],[.49,.65],[.39,.68],[.25,.54]],
        'dust':[.36,.53,.55,.71], 'bokeh':[.02,.76,.35,.99], 'flower':[.03,.30,.17,.51], 'rain':[.30,.24,.68,.64]},
 'C3': {'file':'C3_又近了一点.png','rois':[[.03,.25,.46,.53],[.53,.47,.96,.78]],
        'fiber':[[.01,.05],[.19,.16],[.34,.37],[.47,.49],[.54,.38],[.58,.22],[.57,.41],[.51,.51],[.47,.55],[.32,.44],[.12,.18]],
        'dust':[.53,.51,.76,.68], 'bokeh':[.02,.74,.29,.96], 'flower':[.77,.16,.87,.29], 'rain':None},
 'C4': {'file':'C4_只剩经过的光.png','rois':[[.01,.61,.43,.97],[.63,.30,.99,.72]],
        'fiber':[[.27,.71],[.41,.75],[.52,.73],[.59,.66],[.65,.57],[.60,.72],[.50,.82],[.37,.82]],
        'dust':[.12,.55,.32,.72], 'bokeh':[.53,.83,.79,.99], 'flower':[.07,.30,.23,.59], 'rain':None}
}
def rect_px(r,w,h): return tuple(int(v * (w if i%2==0 else h)) for i,v in enumerate(r))
def line_luma(im):
 s = np.asarray(im.convert('RGB'), dtype=np.float32)/255
 lin = np.where(s<=.04045, s/12.92, ((s+.055)/1.055)**2.4)
 return s, lin @ np.array([.2126,.7152,.0722])
def centers(y,rois):
 sm = gaussian_filter(y, 12)
 h,w=y.shape; result=[]
 for r in rois:
  x0,y0,x1,y1=rect_px(r,w,h)
  tile=sm[y0:y1,x0:x1]; weights=np.maximum(tile-.01,0)
  yy,xx=np.mgrid[y0:y1,x0:x1]; mass=weights.sum()
  p=[float((xx*weights).sum()/mass/w),float((yy*weights).sum()/mass/h)]
  peak=np.unravel_index(np.argmax(tile),tile.shape)
  result.append({'center_uv':p,'roi_uv':r,'peak_uv':[(peak[1]+x0)/w,(peak[0]+y0)/h]})
 return result
def gap_profile(y,cs):
 h,w=y.shape; a=np.array(cs[0]['center_uv']); b=np.array(cs[1]['center_uv'])
 t=np.linspace(0,1,2001); xy=a[:,None]+(b-a)[:,None]*t
 v=map_coordinates(gaussian_filter(y,2),[xy[1]*h,xy[0]*w],order=1,mode='nearest')
 mask=(v<.015)&(t>.15)&(t<.85)
 # Continuous dark interval closest to middle of the inter-light section.
 edges=np.diff(np.r_[False,mask,False].astype(int)); starts=np.where(edges==1)[0]; ends=np.where(edges==-1)[0]-1
 runs=[(int(s),int(e)) for s,e in zip(starts,ends) if e-s>=3]
 if not runs: return {'threshold_linear_y':.015,'width_screen_w':0.0,'center_uv':None,'ends_uv':None}
 s,e=min(runs,key=lambda se:abs(t[(se[0]+se[1])//2]-.5))
 pa,pb=xy[:,s],xy[:,e]; dp=(pb-pa)*[w,h]
 return {'threshold_linear_y':.015,'width_screen_w':float(np.linalg.norm(dp)/w),'center_uv':((pa+pb)/2).tolist(),'ends_uv':[pa.tolist(),pb.tolist()], 'normal_deg_screen':float(math.degrees(math.atan2((b[1]-a[1])*h,(b[0]-a[0])*w)))}
def detail_tiles(s,y):
 lum=s@np.array([.2126,.7152,.0722]); hp=lum-gaussian_filter(lum,2)
 h,w=y.shape; grid=[]
 for row in range(8):
  for col in range(12):
   x0,x1=round(w*col/12),round(w*(col+1)/12); y0,y1=round(h*row/8),round(h*(row+1)/8)
   yy=y[y0:y1,x0:x1]; hh=hp[y0:y1,x0:x1]; ll=lum[y0:y1,x0:x1]
   visible=yy>.01
   if visible.mean()<.10: label='dark'; score=None
   else:
    score=float(np.sqrt(np.mean(hh[visible]**2))/(float(np.mean(ll[visible]))+.03))
    label='detail' if score>=.10 else ('mixed' if score>=.045 else 'soft')
   grid.append({'col':col,'row':row,'score':score,'class':label,'bounds_uv':[col/12,row/8,(col+1)/12,(row+1)/8]})
 return grid
def tag(draw,xy,text,color):
 x,y=xy; box=draw.textbbox((x,y),text,font=font(21)); draw.rectangle((box[0]-5,box[1]-3,box[2]+5,box[3]+4),fill='#091119'); draw.text((x,y),text,font=font(21),fill=color)
def annotate(im,k,c,m):
 w,h=im.size; canvas=Image.new('RGB',(w,h+248),'#101820'); canvas.paste(im,(0,0)); d=ImageDraw.Draw(canvas)
 for i,r in enumerate(c['rois']):
  d.rounded_rectangle(rect_px(r,w,h),radius=13,outline=COLORS[0],width=3); tag(d,(int(r[0]*w)+8,int(r[1]*h)+7),f'1{chr(65+i)}',COLORS[0])
 pts=[(round(x*w),round(z*h)) for x,z in c['fiber']]; d.line(pts+[pts[0]],fill=COLORS[1],width=3); tag(d,pts[0],'2',COLORS[1])
 for idx,key in [(2,'dust'),(3,'bokeh'),(4,'flower'),(5,'rain')]:
  r=c[key]
  if r:
   d.rectangle(rect_px(r,w,h),outline=COLORS[idx],width=3); tag(d,(int(r[0]*w)+6,int(r[1]*h)+6),str(idx+1),COLORS[idx])
 centers_uv=[v['center_uv'] for v in m['lights']]
 a,b=[tuple(int(v*(w if j==0 else h)) for j,v in enumerate(p)) for p in centers_uv]
 d.line([a,b],fill=COLORS[6],width=2)
 for name,p in zip('AB',[a,b]):
  x,z=p; d.ellipse((x-9,z-9,x+9,z+9),outline='white',width=2);d.line((x-17,z,x+17,z),fill='white',width=2);d.line((x,z-17,x,z+17),fill='white',width=2);tag(d,(x+14,z-24),name,'white')
 g=m['gap']
 npoly=[(round(p[0]*w),round(p[1]*h)) for p in NEGATIVE[k]]
 d.line(npoly+[npoly[0]],fill=COLORS[6],width=2)
 if g['ends_uv']:
  ps=[(round(p[0]*w),round(p[1]*h)) for p in g['ends_uv']]; d.line(ps,fill=COLORS[6],width=8); tag(d,ps[0],'7',COLORS[6])
 else: tag(d,(round(w*.48),round(h*.30)),'7：无连续中央黑隙',COLORS[6])
 d.text((28,h+15),f'{k} 分层标注｜框线是人工定位，A/B 为 ROI 内脚本亮度重心',font=font(27),fill='white')
 for idx,(name,col) in enumerate(zip(NAMES,COLORS)):
  x=28+(idx%3)*545; z=h+65+(idx//3)*46
  if idx==5 and c['rain'] is None: name='斜雨：本图无明确独立雨层'
  d.rectangle((x,z+5,x+18,z+23),fill=col); d.text((x+28,z),f'{idx+1}  {name}',font=font(21),fill=col)
 canvas.save(OUT/f'{k}_分层标注.png')
def diagnostic(im,k,m,y,tiles):
 w,h=im.size; pw=800; ph=450
 out=Image.new('RGB',(1680,1170),'#101820');d=ImageDraw.Draw(out)
 d.text((30,20),f'{k} 像素测量｜亮度为 sRGB 转线性后的相对 Y，非场景 HDR',font=font(27),fill='white')
 # Reproducible scalar maps, not generative image edits.
 n=np.clip(np.log1p(y*70)/np.log(71),0,1)
 heat=np.stack([np.clip(n*1.6,0,1),np.clip(n*.9,0,1),np.clip(.13+n*.7,0,1)],axis=-1)
 dark=np.where((y<.01)[:,:,None],np.array([255,139,118]),np.array([13,23,34])).astype(np.uint8)
 out.paste(Image.fromarray((heat*255).astype(np.uint8)).resize((pw,ph)),(30,100))
 out.paste(Image.fromarray(dark).resize((pw,ph)),(850,100))
 d.text((30,65),'相对亮度分布（对数显示）',font=font(22),fill='white')
 d.text((850,65),f'暗部掩膜：Y < 0.01 = {m["black_pct"]["0.01"]:.2f}%',font=font(22),fill='white')
 small=im.resize((pw,ph));sd=ImageDraw.Draw(small)
 tc={'dark':'#68717D','soft':'#C4A7FF','mixed':'#F8D879','detail':'#76E7FC'}
 for q in tiles: sd.rectangle(rect_px(q['bounds_uv'],pw,ph),outline=tc[q['class']],width=3)
 out.paste(small,(30,615));d.text((30,575),'细节代理：青=高频多，黄=混合，紫=柔，灰=暗',font=font(21),fill='white')
 d.text((850,575),'发光区 8 色（Y≥0.02；百分比为发光区内）',font=font(22),fill='white')
 for i,p in enumerate(m['lit_palette']):
  z=620+i*47; d.rectangle((850,z,941,z+34),fill=p['hex']);d.text((958,z),f'{p["hex"]}   {p["pct_lit"]:.2f}%',font=font(22),fill='white')
 d.text((30,1100),'注意：细节强弱不能证明真实景深；黑色比例依赖阈值，光的身份依赖人工 ROI。',font=font(23),fill='#BAC8D8')
 out.save(OUT/f'{k}_测量图.png')

results={}
for k,c in CONFIG.items():
 path=SRC/c['file']; im=Image.open(path).convert('RGB');w,h=im.size;s,y=line_luma(im)
 quant=im.quantize(colors=8,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);pal=quant.getpalette();counts=quant.getcolors()
 palette=[{'hex':'#'+''.join(f'{ch:02X}' for ch in pal[i*3:i*3+3]),'pct':n/(w*h)*100} for n,i in sorted(counts,reverse=True)]
 lit_pixels=np.asarray(im)[y>=.02]; lq=Image.fromarray(lit_pixels.reshape((-1,1,3))).quantize(colors=8,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);lp=lq.getpalette()
 lit_palette=[{'hex':'#'+''.join(f'{ch:02X}' for ch in lp[i*3:i*3+3]),'pct_lit':n/len(lit_pixels)*100,'pct_full':n/(w*h)*100} for n,i in sorted(lq.getcolors(),reverse=True)]
 cs=centers(y,c['rois']); a,b=[np.array(p['center_uv']) for p in cs]
 tiles=detail_tiles(s,y)
 bins=[0,.01,.05,.20,.50,1.00001];hist=np.histogram(y,bins=bins)[0]/(w*h)*100
 m={'file':c['file'],'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'size':[w,h], 'palette':palette, 'lit_palette':lit_palette,
    'luminance':{'mean':float(y.mean()),'percentiles':{str(p):float(np.percentile(y,p)) for p in [5,25,50,75,90,95,99]},'histogram_bins':bins,'histogram_pct':hist.tolist()},
    'black_pct':{str(v):float((y<v).mean()*100) for v in [.005,.01,.02]},'lights':cs,
    'light_distance_uv':float(np.linalg.norm(b-a)), 'light_distance_screen_w':float(np.linalg.norm((b-a)*[w,h])/w),
    'gap':gap_profile(y,cs), 'detail_tiles':tiles,
    'detail_tile_area_pct':{name:sum(q['class']==name for q in tiles)/96*100 for name in ['dark','soft','mixed','detail']}, 'manual_regions':c}
 results[k]=m; annotate(im,k,c,m);diagnostic(im,k,m,y,tiles)
(OUT/'测量结果.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
for k,m in results.items():
 print(k,json.dumps({key:m[key] for key in ['black_pct','lights','light_distance_uv','light_distance_screen_w','gap','detail_tile_area_pct']},ensure_ascii=False))
