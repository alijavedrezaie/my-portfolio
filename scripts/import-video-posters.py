"""Download public poster images for the imported Adobe and YouTube videos."""
import json,re,subprocess,html
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'portfolio-data.json';data=json.loads(path.read_text())
def fetch(url,output):
 subprocess.run(['curl','-sSL','--fail','--retry','2','--max-time','45',url,'-o',str(output)],check=True,capture_output=True)
for group in data['categories']['videos']:
 posters=[]
 for i,url in enumerate(group['videos'],1):
  dest=ROOT/'assets/portfolio'/f'{group["id"]}-{i}-poster.jpg'
  if 'www-ccv.adobe.io' in url:
   snapshot=Path('/tmp')/f'ar-{group["id"]}-player.html';fetch(url,snapshot)
   source=snapshot.read_text();match=re.search(r'data-poster="([^"]+)"',source)
   if not match:raise RuntimeError('Poster not available for '+group['id'])
   poster=html.unescape(match[1])
  else:
   ident=urlparse(url).path.split('/')[-1]
   poster=f'https://i.ytimg.com/vi/{ident}/hqdefault.jpg'
  fetch(poster,dest)
  posters.append({'src':str(dest.relative_to(ROOT)),'video':url})
 group['posters']=posters
 print(group['id'],len(posters),'posters saved')
path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
