"""Keep downloaded originals outside the build and create efficient JPEG web copies."""
from pathlib import Path
import json,subprocess,concurrent.futures,re
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'portfolio-data.json').read_text())
originals=ROOT/'migration-originals';originals.mkdir(exist_ok=True)
def optimize(asset):
 old=ROOT/asset['file']; original=ROOT/asset['original'] if asset.get('original') else originals/old.name
 if not original.exists():old.rename(original)
 web=ROOT/'assets/portfolio'/(original.stem+'.jpg')
 thumb=web.with_name(web.stem+'-thumb.jpg')
 info=subprocess.run(['sips','-g','pixelWidth',str(original)],capture_output=True,text=True,check=True)
 width=int(re.search(r'pixelWidth: (\d+)',info.stdout)[1])
 resize=['--resampleWidth','1920'] if width>1920 else []
 for args in [ ['sips','-s','format','jpeg','-s','formatOptions','80',*resize,str(original),'--out',str(web)], ['sips','-s','format','jpeg','-s','formatOptions','76','-Z','1000',str(original),'--out',str(thumb)] ]:
  result=subprocess.run(args,capture_output=True,text=True)
  if result.returncode:raise RuntimeError(result.stderr)
 result=subprocess.run(['sips','-g','pixelWidth','-g','pixelHeight',str(web)],capture_output=True,text=True,check=True)
 width=int(re.search(r'pixelWidth: (\d+)',result.stdout)[1]);height=int(re.search(r'pixelHeight: (\d+)',result.stdout)[1])
 return asset['file'],{'src':str(web.relative_to(ROOT)),'thumb':str(thumb.relative_to(ROOT)),'width':width,'height':height},str(original.relative_to(ROOT))
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(optimize,manifest['assets']))
mapping={old:details for old,details,_ in results}
for groups in manifest['categories'].values():
 for group in groups:
  for image in group['images']:image.update(mapping[image['src']])
for asset,(_,details,original) in zip(manifest['assets'],results):asset.update({'file':details['src'],'original':original,'thumbnail':details['thumb']})
manifest['image_count']=len(results)
(ROOT/'portfolio-data.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print('Optimized',len(results),'images; downloaded originals preserved in migration-originals/.')
