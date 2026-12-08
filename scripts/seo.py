"""Generate crawlable watch pages and truthful video/search metadata."""
import json,re,secrets,shutil
from html import escape as h
from pathlib import Path
from xml.etree.ElementTree import Element,SubElement,ElementTree,register_namespace
from datetime import datetime
BASE='https://livosax.com'

def build(root,videos):
 out=root/'dist'
 page=(root/'index.html').read_text()
 for v in videos:
  old=f'''<h3><a href="https://www.youtube.com/watch?v={v['id']}" data-video="{v['id']}" data-title="{h(v['name'],quote=True)}">'''
  page=page.replace(old,f'''<h3><a href="/videos/{v['slug']}/">''')
 website={'@context':'https://schema.org','@graph':[{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':'livOsax','description':'Olivia’s alto saxophone performances.','inLanguage':'en-AU'}, {'@type':'ItemList','name':'Olivia’s alto saxophone performances','itemListElement':[{'@type':'ListItem','position':i+1,'url':BASE+'/videos/'+v['slug']+'/','name':v['name']} for i,v in enumerate(videos)]}]}
 page=page.replace('</head>','<script type="application/ld+json">'+json.dumps(website,ensure_ascii=False).replace('<','\\u003c')+'</script></head>')
 (root/'index.html').write_text(page);(out/'index.html').write_text(page)
 header=re.search(r'<header class="site-header.*?</header>',page,re.S).group().replace('href="./"','href="/"').replace('href="#','href="/#')
 footer=re.search(r'<footer.*?</footer>',page,re.S).group().replace('href="./"','href="/"')
 header=header.replace('src="assets/','src="/assets/');footer=footer.replace('src="assets/','src="/assets/')
 sm='http://www.sitemaps.org/schemas/sitemap/0.9';vn='http://www.google.com/schemas/sitemap-video/1.1'
 register_namespace('',sm);register_namespace('video',vn)
 sitemap=Element('{'+sm+'}urlset');SubElement(SubElement(sitemap,'{'+sm+'}url'),'{'+sm+'}loc').text=BASE+'/'
 for v in videos:
  url=BASE+'/videos/'+v['slug']+'/'
  title=v['name']+' | Alto Saxophone Performance | livOsax'
  thumb='https://i.ytimg.com/vi/'+v['id']+'/maxresdefault.jpg'
  embed='https://www.youtube-nocookie.com/embed/'+v['id']
  pub=datetime.fromisoformat(v['published']).strftime('%d %B %Y')
  match=re.search(r'#(\d+)',v['name'])
  exercise=match.group(1) if match else None
  book=v['book']
  if v.get('repertoire_list'):
   details=f'<div><dt>Repertoire list</dt><dd>{h(v["repertoire_list"])}</dd></div>'
  elif v.get('composer'):
   details=f'<div><dt>Composer</dt><dd>{h(v["composer"])}</dd></div>'
  elif exercise:
   details=f'<div><dt>Exercise</dt><dd>#{exercise}</dd></div>'
  else:
   details=f'<div><dt>Original artist</dt><dd>{h(v["artist"])}</dd></div>'
  answer=f'{h(v["name"])}, exercise {exercise} in {h(book)}.' if exercise else h(v['summary'])
  practice='You can listen to this performance alongside your own copy of the book. It is a student performance, rather than a lesson or a substitute for your teacher’s guidance.'
  if book == 'Other':
   practice='You can listen to this student performance while practising your own arrangement. It is not a lesson or a substitute for your teacher’s guidance.'
  schema={'@context':'https://schema.org','@graph':[{'@type':'WebPage','@id':url,'url':url,'name':title,'description':v['summary'],'inLanguage':'en-AU','mainEntity':{'@id':url+'#video'}},{'@type':'VideoObject','@id':url+'#video','name':v['title'],'description':v['summary'],'thumbnailUrl':[thumb],'uploadDate':v['published'],'duration':f"PT{v['seconds']}S",'embedUrl':embed,'url':url,'inLanguage':'en','isFamilyFriendly':True,'publisher':{'@type':'Organization','name':'livOsax','url':BASE+'/','sameAs':['https://www.youtube.com/@livosax']}},{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'livOsax','item':BASE+'/'},{'@type':'ListItem','position':2,'name':v['name'],'item':url}]}]}
  related=''.join(f'<a href="/videos/{other["slug"]}/">{h(other["name"])}</a>' for other in videos if other['id']!=v['id'])
  html=f'''<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{h(title)}</title><meta name="description" content="{h(v['summary'],quote=True)}"><meta name="robots" content="index,follow,max-image-preview:large,max-video-preview:-1"><link rel="canonical" href="{url}"><meta property="og:type" content="video.other"><meta property="og:title" content="{h(title,quote=True)}"><meta property="og:description" content="{h(v['summary'],quote=True)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{thumb}"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/assets/livOsax-icon.svg"><link rel="stylesheet" href="/style.css"><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace('<',chr(92)+'u003c')}</script></head><body><a class="skip" href="#main">Skip to content</a>{header}<main id="main" class="wrap watch-page"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">livOsax</a><span aria-hidden="true">/</span><span>{h(v['name'])}</span></nav><p class="eyebrow">ALTO SAXOPHONE · {h(book).upper()}</p><h1>{h(v['name'])}</h1><p class="watch-summary">{h(v['summary'])}</p><div class="watch-player"><iframe src="{embed}?rel=0" title="{h(v['title'],quote=True)}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div><div class="watch-meta"><span>Published <time datetime="{v['published']}">{pub}</time> · {v['duration']}</span><a href="https://www.youtube.com/watch?v={v['id']}" target="_blank" rel="noopener">Watch on YouTube ↗</a></div><section class="piece-notes"><h2>About this performance</h2><p>{h(v['summary'])} This is an independent student performance, not an official recording or endorsement by the artist or publisher.</p><dl><div><dt>Performer</dt><dd>Olivia · livOsax</dd></div><div><dt>Instrument</dt><dd>E-flat alto saxophone</dd></div><div><dt>Book</dt><dd><a href="{h(v['book_url'],quote=True)}" target="_blank" rel="noopener">{h(book)}</a></dd></div>{details}</dl><h2>Listening along</h2><h3>What piece is Olivia playing?</h3><p>{answer}</p><h3>Can I use this video while practising?</h3><p>{practice}</p><h3>Where can I hear more?</h3><p>Browse <a href="/#videos">Olivia’s performances</a> or visit <a href="https://www.youtube.com/@livosax">livOsax on YouTube</a>.</p></section><section class="related"><h2>More from Olivia</h2><div>{related}</div></section></main>{footer}</body></html>'''
  if book == 'Other':
   html=html.replace(f'<div><dt>Book</dt><dd><a href="{h(v["book_url"],quote=True)}" target="_blank" rel="noopener">{h(book)}</a></dd></div>', '<div><dt>Collection</dt><dd>Other</dd></div>')
  folder=out/'videos'/v['slug'];folder.mkdir(parents=True,exist_ok=True);(folder/'index.html').write_text(html)
  node=SubElement(sitemap,'{'+sm+'}url');SubElement(node,'{'+sm+'}loc').text=url
  video=SubElement(node,'{'+vn+'}video')
  for tag,value in [('thumbnail_loc',thumb),('title',v['title']),('description',v['summary']),('player_loc',embed),('duration',str(v['seconds'])),('publication_date',v['published']),('family_friendly','yes')]:SubElement(video,'{'+vn+'}'+tag).text=value
 ElementTree(sitemap).write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True);shutil.copy2(out/'sitemap.xml',root/'sitemap.xml')
 keyfile=root/'indexnow-key.txt'
 if not keyfile.exists():keyfile.write_text(secrets.token_hex(16))
 key=keyfile.read_text().strip();(out/(key+'.txt')).write_text(key)
 notfound='<!doctype html><html lang="en-AU"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Page not found | livOsax</title><link rel="stylesheet" href="/style.css"><main class="wrap watch-page"><h1>That page isn’t here.</h1><p><a class="text-link" href="/">Return to Olivia’s performances</a></p></main></html>'
 (out/'404.html').write_text(notfound)
 for f in root.glob('google*.html'):shutil.copy2(f,out/f.name)
 if (root/'BingSiteAuth.xml').exists():shutil.copy2(root/'BingSiteAuth.xml',out/'BingSiteAuth.xml')
 print(f'Generated {len(videos)} watch pages, video sitemap, schema and IndexNow verification file.')
