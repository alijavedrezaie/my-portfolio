"""Import the user's public Adobe Portfolio snapshots and preserve source provenance."""
import json, re, subprocess, concurrent.futures
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
BASE='https://alijavedrezaie.myportfolio.com'
SOURCES={'graphic-design-1':'graphic-design','uxui-graphic-design':'ui-ux','video':'videos','ottawa-photography-collection':'photography'}
class Module(HTMLParser):
 def __init__(self):super().__init__();self.images=[];self.videos=[];self.words=[];self.skip=0
 def handle_starttag(self,t,attrs):
  d=dict(attrs)
  if t in ['script','style']:self.skip+=1
  if t=='img' and not self.skip:
   url=d.get('data-src') or d.get('src','')
   if url.startswith('https://cdn.myportfolio.com/'):
    self.images.append({'url':url,'alt':d.get('alt','')})
  if t=='iframe' and d.get('src'):self.videos.append(d['src'])
 def handle_endtag(self,t):
  if t in ['script','style']:self.skip=max(0,self.skip-1)
 def handle_data(self,d):
  if not self.skip:
   text=d.replace('\u200b','').replace('\xa0',' ').strip()
   if text:self.words.append(text)
def clean(s):return re.sub(r'\s+',' ',s).strip()
def slug(s):return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:90]
manifest={'source':BASE+'/work','categories':{},'assets':[]}
seen={};jobs=[]
for source,category in SOURCES.items():
 snapshot=ROOT/'migration-sources'/(source+'.html')
 html=(snapshot if snapshot.exists() else Path('/tmp/ar-'+source+'.html')).read_text()
 start=html.index('<div id="project-modules">')
 end=html.find('You may also like',start)
 region=html[start:end if end!=-1 else len(html)]
 # Related-project covers are outside the project modules and must not be imported.
 region=re.split(r'<div[^>]*class="[^"]*(?:project-more|more-projects|project-related)',region)[0]
 starts=list(re.finditer(r'<div\s+class="[^"]*\bproject-module\b[^\"]*"',region))
 groups=[];pending=[]
 for i,m in enumerate(starts):
  chunk=region[m.start():starts[i+1].start() if i+1<len(starts) else len(region)]
  p=Module();p.feed(chunk)
  # Filter out recommendations whose covers happen to follow the last module.
  p.images=[im for im in p.images if '_rwc_' not in im['url']]
  if p.images or p.videos:
   title=clean(' — '.join(pending)) or {'photography':'Photography','graphic-design':'Graphic design','ui-ux':'UI/UX design','videos':'Video'}[category]
   if groups and not pending:group=groups[-1]
   else:
    group={'id':category+'-'+str(len(groups)+1),'title':title,'images':[],'videos':[],'source':BASE+'/'+source};groups.append(group)
   pending=[]
   for image in p.images:
    url=image['url'];ident=urlparse(url).path.split('/')[-1].split('_rw_')[0].split('.')[0]
    if ident not in seen:
     ext=Path(urlparse(url).path).suffix.lower()
     dest='assets/portfolio/'+ident+ext
     seen[ident]=dest;jobs.append((url,dest))
     manifest['assets'].append({'file':dest,'source':url})
    dest=seen[ident]
    if dest not in [im['src'] for im in group['images']]:group['images'].append({'src':dest,'alt':image['alt'] or title})
   group['videos'].extend(url for url in p.videos if url not in group['videos'])
  elif 'project-module-text' in chunk[:300]:
   words=[w for w in p.words if w not in ['You may also like','Back to Top','↑','Powered by','Adobe Portfolio']]
   if words:pending=[clean(' '.join(words))]
 manifest['categories'][category]=groups
(ROOT/'assets/portfolio').mkdir(exist_ok=True)
(ROOT/'portfolio-data.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({key:[{'title':g['title'],'images':len(g['images']),'videos':len(g['videos'])} for g in groups] for key,groups in manifest['categories'].items()},indent=2))
if '--download' in __import__('sys').argv:
 def download(job):
  url,dest=job;path=ROOT/dest
  if path.exists() and path.stat().st_size>0:return None
  result=subprocess.run(['curl','-sSL','--fail','--retry','2','--max-time','90',url,'-o',str(path)],capture_output=True,text=True)
  return {'file':dest,'error':result.stderr} if result.returncode else None
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:failures=[r for r in pool.map(download,jobs) if r]
 print('Downloaded assets:',len(jobs)-len(failures),'Failures:',json.dumps(failures))
 if failures:raise SystemExit(1)
