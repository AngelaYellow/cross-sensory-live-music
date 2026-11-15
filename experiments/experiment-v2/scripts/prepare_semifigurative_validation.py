from pathlib import Path
import shutil
R=Path(__file__).resolve().parents[1]
H=R/'历史版本/花与手_用户否定'
for name in ['验收检查.json','图片清单.json']:
 p=R/'logs'/name
 if p.exists() and not (H/name).exists():shutil.copy2(p,H/name)
s=(R/'scripts/validate_artifacts.py').read_text('utf-8')
s=s.replace("glob('*.jpg')))==8","glob('*.jpg')))==9").replace("'reference_images':8","'reference_images':9")
s=s.replace("logs/ui/verification.json","logs/ui_半具象/verification.json").replace("v['images']==52","v['images']==56")
s=s.replace('固定外观已完整注入40次，但生成存在花心、瓣形、手指等偏差，见逐图评审','固定外观2.0已完整注入40次，但生成存在散光花化、花影重复、黑隙被填满、消解不足等偏差，见逐图评审')
s=s.replace("(R/'04_生图').rglob('*.png')","(R/'04_生图').rglob('S2_*.png')")
s=s.replace("assert len(reviews)==40","assert len(reviews)==40\nassert all(x['id'].startswith('S2_') and x['motif_version']=='2.0' for x in reviews)\nassert len([x for x in m['motifs'] if x['具象度']=='L2'])==1\nassert not any('L3' in x['具象度'] for x in m['motifs'])\nassert not any(ch['L3使用'] for ch in c)")
(R/'scripts/validate_semifigurative_artifacts.py').write_text(s,encoding='utf-8')
print('Current validation configured for S2 images only')
