"""Render imported work as static, accessible pages using the existing site shell."""
from pathlib import Path
import json,re,html
ROOT=Path(__file__).resolve().parents[1]
def esc(value):return html.escape(str(value),quote=True)
data=json.loads((ROOT/'portfolio-data.json').read_text())
labels={'graphic-design-1':'Brand Exploration (College Project)','graphic-design-2':'Logo Recreation (College Project)','graphic-design-3':'Social Media Designs','ui-ux-1':'High-Fidelity / Figma Prototype','ui-ux-2':'Low-Fidelity Wireframes','photography-1':'Portraits','photography-2':'Photo Meet-Up Event','photography-3':'Photo Essay — Academic Project'}
for category,groups in data['categories'].items():
 for group in groups:group['displayTitle']=labels.get(group['id'],group['title'])
web={'id':'web-projects-1','displayTitle':'Just Green','title':'Just Green','images':data['categories']['ui-ux'][0]['images'],'videos':[],'source':'https://alijavedrezaie.myportfolio.com/uxui-graphic-design','live':'https://reza0041.github.io/mtm6201-final/'}
data['categories']['web-projects']=[web]
work=(ROOT/'work.html').read_text()
head=work[:work.index('<main id="main">')]
foot=work[work.index('<footer'):work.index('</footer>')+len('</footer>')]
# The current-page marker belongs to Work on all of these pages.
sections=[('videos','Video'),('photography','Photo'),('graphic-design','Graphic Design'),('ui-ux','UI/UX Design'),('web-projects','Website Development')]
def page_name(group):return 'project-'+group['id']+'.html'
def card(group,category):
 title=group['displayTitle'];href=page_name(group)
 if group['images']:
  image=group['images'][0];cover=f'<img src="{esc(image.get("thumb",image["src"]))}" alt="{esc(title)}" loading="lazy" decoding="async">'
 elif group.get('posters'):
  cover=f'<img src="{esc(group["posters"][0]["src"])}" alt="{esc(title)} — video thumbnail" loading="lazy" decoding="async"><span class="video-cover-play" aria-hidden="true">▷</span>'
 else:cover='<span class="video-cover"><span class="video-play" aria-hidden="true">▷</span><span>Watch '+str(len(group['videos']))+(' videos' if len(group['videos'])!=1 else ' video')+'</span></span>'
 count=str(len(group['images']))+(' image' if len(group['images'])==1 else ' images') if group['images'] else str(len(group['videos']))+(' videos' if len(group['videos'])!=1 else ' video')
 return f'<article class="project"><a class="project-media" href="{href}" aria-label="View {esc(title)}">{cover}</a><div class="work-card-body"><h3 class="work-card-title"><a href="{href}">{esc(title)}</a></h3><a class="work-card-link" href="{href}"><span>{count if category!="web-projects" else "View website & design"}</span><span aria-hidden="true">↗</span></a></div></article>'
main='<main id="main"><section class="container page-hero"><h1>My work</h1></section><section class="cream work-collections"><div class="container"><nav class="work-category-nav" aria-label="Work categories">'+''.join(f'<a href="#{key}">{name}</a>' for key,name in sections)+'</nav>'
for key,name in sections:
 groups=data['categories'][key]
 if key != sections[0][0]: main+='<div class="work-film-divider" aria-hidden="true"></div>'
 main+=f'<section class="work-collection" id="{key}" aria-labelledby="{key}-heading"><div class="collection-heading"><h2 id="{key}-heading">{name}</h2></div><div class="work-grid work-page-grid">'+''.join(card(g,key) for g in groups)+'</div></section>'
main+='</div></section></main>'
(ROOT/'work.html').write_text(head+main+foot+'</body></html>')
for category,name in sections:
 for group in data['categories'][category]:
  title=group['displayTitle'];pagehead=head.replace('<title>Work — Ali Rezaie</title>',f'<title>{esc(title)} — Ali Rezaie</title>')
  # Avoid carrying the old Work page description into every project.
  pagehead=re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*',lambda m:m[1]+esc(title+' — '+name+' by Ali Rezaie.'),pagehead)
  pagehead=pagehead.replace('content="Work — Ali Rezaie"',f'content="{esc(title)} — Ali Rezaie"')
  content=f'<main id="main"><section class="container page-hero project-page-hero"><a class="text-link" href="work.html#{category}">← Back to {name}</a><h1>{esc(title)}</h1>'
  if group.get('live'):content+=f'<a class="button" href="{esc(group["live"])}" target="_blank" rel="noopener">Visit live website ↗</a>'
  content+='</section><section class="cream project-gallery-section"><div class="container">'
  if group['images']:
   content+=f'<div class="imported-gallery {"design-gallery" if category in ["ui-ux","web-projects","graphic-design"] else "photo-gallery"}">'
   for i,image in enumerate(group['images'],1):
    alt=title+' — image '+str(i)
    dimensions=f' width="{image["width"]}" height="{image["height"]}"' if image.get('width') else ''
    content+=f'<a class="gallery-image" data-gallery-image href="{esc(image["src"])}" aria-label="Enlarge {esc(alt)}"><img src="{esc(image["src"])}" alt="{esc(alt)}"{dimensions} loading="lazy" decoding="async"></a>'
   content+='</div>'
  if group['videos']:
   content+='<div class="video-gallery">'
   for i,url in enumerate(group['videos'],1):
    poster=group.get('posters',[])[i-1]['src'] if len(group.get('posters',[]))>=i else ''
    poster_img=f'<img class="video-poster" src="{esc(poster)}" alt="" loading="lazy">' if poster else ''
    label=title+(f' — video {i}' if len(group['videos'])>1 else '')
    content+=f'<article class="imported-video"><div class="video-slot" data-video-src="{esc(url)}" data-video-title="{esc(label)}"><button class="load-video" type="button">{poster_img}<span class="video-play" aria-hidden="true">▷</span><span>Play {esc(label)}</span></button></div><a class="video-fallback text-link" href="{esc(url)}" target="_blank" rel="noopener">Open video in a new tab ↗</a></article>'
   content+='</div>'
  content+=f'<div class="gallery-bottom"><a class="text-link" href="work.html#{category}">← Back to {name}</a></div></div></section></main>'
  lightbox='<dialog class="gallery-viewer" aria-label="Image viewer"><div class="gallery-viewer-bar"><span id="gallery-position" aria-live="polite"></span><button type="button" data-gallery-close>Close ×</button></div><img data-gallery-full alt=""><div class="gallery-viewer-nav"><button type="button" data-gallery-prev aria-label="Previous image">← Previous</button><button type="button" data-gallery-next aria-label="Next image">Next →</button></div></dialog>' if group['images'] else ''
  (ROOT/page_name(group)).write_text(re.sub(r'(<script src="app\.js(?:\?[^"]*)?" defer></script>)', r'\1<script src="gallery.js?v=20261207-1" defer></script>', pagehead)+content+foot+lightbox+'</body></html>')
print('Rendered Work and',sum(len(v) for v in data['categories'].values()),'project/collection pages.')
