"""Render editable templates into plain HTML; optionally package only public files."""
from pathlib import Path
from html import escape
from datetime import date
import json,re,shutil,sys

ROOT=Path(__file__).resolve().parents[1]
BASE='https://www.clearwheezin.ca/'
def e(value): return escape(str(value),quote=True)
def registration(c):
 status=c['registrationStatus']
 if status=='open':
  from urllib.parse import urlparse
  url=c.get('registrationURL',''); parsed=urlparse(url)
  if parsed.scheme!='https' or not parsed.netloc or parsed.username or parsed.password:
   raise ValueError('Open registration requires an explicit valid HTTPS registrationURL.')
  return f'<a class="button primary" href="{e(url)}">Register</a>'
 if status not in ('coming-soon','closed'):raise ValueError('Unknown registrationStatus')
 return '<span class="button primary registration-status">'+e(c['registrationOpeningMessage'] if status=='coming-soon' else 'Registration Closed')+'</span>'
def render(c,sponsors):
 start=date.fromisoformat(c['startDate']);end=date.fromisoformat(c['endDate'])
 label=f'{start:%B} {start.day} to {end.day}, {start.year}' if start.month==end.month else f'{start:%B} {start.day} to {end:%B} {end.day}, {end.year}'
 reg=registration(c)
 desc=f"Join Clearwheezin at the {c['location']} on {label}, for a 5 km race, 10 km race, or 24-hour endurance challenge. A community fundraiser supporting the Clearwater Ski Hill."
 races='<section class="section"><div class="section-header"><div class="eyebrow">Choose your questionable decision</div><h2>One brutal 5 km loop. Three levels of questionable decision making.</h2></div><div class="grid race-grid">'
 for race in c['races']:
  races+=f'<article class="card race-card"><h3>{e(race["name"])}</h3><p><strong>{e(race["distance"])}</strong></p><p>{e(race["format"])}</p><p>{e(race["description"])}</p><p>Saturday, {e(label.split(" to")[0])} · {e(c["startTime"])}</p>{reg}</article>'
 races+='</div></section>'
 schedule='<section class="section schedule-list">'
 for day in c['schedule']:
  schedule+=f'<h2 class="date-band">{e(day["label"])}</h2>'
  for time,title,detail in day['items']:
   schedule+=f'<article class="schedule-item"><div class="time">{e(time)}</div><div><h3>{e(title)}</h3><p>{e(detail)}</p></div></article>'
 schedule+='</section>'
 groups={}
 for sponsor in sponsors:
  years=sponsor.get('years',[sponsor.get('year')])
  for year in years:
   if year:groups.setdefault(int(year),[]).append(sponsor)
 sponsorhtml=''
 for year in sorted(groups,reverse=True):
  sponsorhtml+=f'<section class="section"><h2>{year} Sponsors</h2><div class="grid sponsor-grid">'
  for s in groups[year]:
   title=e(s['name']);logo=s.get('logo');website=s.get('website')
   inner=f'<h3>{title}</h3>'
   if logo and (ROOT/logo).is_file():inner=f'<img class="sponsor-logo" src="{e(logo)}" alt="{title}" loading="lazy">'+inner
   if website:
    from urllib.parse import urlparse
    if urlparse(website).scheme!='https' or not urlparse(website).netloc:raise ValueError('Sponsor websites must be HTTPS URLs')
    inner=f'<a href="{e(website)}">{inner}</a>'
   for field in ('category','description'):
    if s.get(field):inner+=f'<p>{e(s[field])}</p>'
   sponsorhtml+='<article class="card">'+inner+'</article>'
  sponsorhtml+='</div></section>'
 values={'YEAR':str(c['year']),'DATES':e(label),'WEEKEND':e(c['weekendLabel']),'START_TIME':e(c['startTime']),'FINAL_TIME':e(c['finalLapTime']),'RACES':races,'SCHEDULE':schedule,'SPONSORS':sponsorhtml,'REGISTRATION':reg,'REGISTRATION_HREF':e(c['registrationURL']) if c['registrationStatus']=='open' else 'index.html#registration','DESCRIPTION':e(desc)}
 rendered={}
 for path in (ROOT/'templates').glob('*.html'):
  text=path.read_text(encoding='utf-8')
  for key,value in values.items():text=text.replace('{{'+key+'}}',value)
  if path.name=='index.html':
   text=re.sub(r'<title>.*?</title>',f'<title>Clearwheezin {c["year"]} | {e(label)} | Clearwater, BC</title>',text)
  title=re.search(r'<title>(.*?)</title>',text).group(1)
  description=re.search(r'<meta name="description" content="([^"]*)"',text).group(1)
  meta=f'<link rel="canonical" href="{BASE+path.name}">\n  <meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:description" content="{description}"><meta property="og:url" content="{BASE+path.name}"><meta property="og:image" content="{BASE}assets/hero.jpg"><meta name="twitter:card" content="summary_large_image">'
  text=text.replace('{{META}}',meta)
  if '{{' in text:raise ValueError(f'Unresolved placeholder in {path.name}')
  rendered[path.name]=text
 return rendered
def build():
 c=json.loads((ROOT/'event-config.json').read_text());s=json.loads((ROOT/'sponsors-data.json').read_text())['sponsors']
 pages=render(c,s) # Validate all pages before replacing any output.
 for name,text in pages.items():(ROOT/name).write_text(text,encoding='utf-8')
 (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE+name}</loc></url>' for name in sorted(pages))+'</urlset>',encoding='utf-8')
 (ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
 if '--package' in sys.argv:
  out=ROOT/'_site';out.mkdir(exist_ok=True)
  # Clean only the explicitly resolved generated package folder.
  assert out.resolve()==ROOT.resolve()/'_site'
  for p in out.iterdir():
   if p.is_dir():shutil.rmtree(p)
   else:p.unlink()
  for name in [*pages,'styles.css','gallery.js','CNAME','sitemap.xml','robots.txt']:
   shutil.copy2(ROOT/name,out/name)
  for name in ['assets','archive','gallery-manifests']:shutil.copytree(ROOT/name,out/name,dirs_exist_ok=True)
 print(f'Built {len(pages)} pages'+(' and _site public package' if '--package' in sys.argv else ''))
if __name__=='__main__':build()
