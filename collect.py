"""RSS headlines only; no paid API, no scraping of X."""
import concurrent.futures as cf, datetime as dt, email.utils, hashlib, json, pathlib, re, unicodedata, urllib.parse, urllib.request, xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parent
SITE=ROOT/'site'
PEOPLE=['Raul Moura','Marcelo Vessoni','Luis Fabiani','Samir Carvalho','Bruno Cassucci','Marco Bello Jr.','Yago Ruda','Gabriel Oliveira','Vitor Chicarolli','Guilherme Lesnok']
PORTALS=['corinthians.com.br','ge.globo.com','meutimao.com.br','uol.com.br','espn.com.br','gazetaesportiva.com','lance.com.br','band.com.br']
QUERIES=['Corinthians','Corinthians contratação negociação mercado','Corinthians dívida diretoria transfer ban','Corinthians feminino base']+['Corinthians site:'+p for p in PORTALS]+['Corinthians "'+p+'"' for p in PEOPLE]

def norm(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
def category(title):
 t=norm(title)
 for cat,pat in [('Feminino e base',r'feminino|brabas|sub-\d+|copinha|categorias de base'),('Finanças',r'divid|financeir|balanco|orcamento|patrocin|transfer ban|salari'),('Política',r'president|diretoria|conselho|eleicao|impeachment'),('Mercado',r'contrata|reforco|mercado|negocia|sonda|renova|transferencia|proposta|venda|rescisao'),('Bastidores',r'bastidor|treino|ct joaquim|lesao|departamento')]:
  if re.search(pat,t): return cat
 return 'Futebol'

def parse(raw):
 root=ET.fromstring(raw); out=[]
 for item in root.findall('./channel/item'):
  title=(item.findtext('title') or '').strip(); link=(item.findtext('link') or '').strip(); source=(item.findtext('source') or 'Google Notícias').strip()
  if not title or urllib.parse.urlsplit(link).scheme!='https': continue
  suffix=' - '+source
  if title.endswith(suffix): title=title[:-len(suffix)]
  if 'corinthians' not in norm(title) and not any(x in norm(title) for x in ['timao','brabas','corintian']): continue
  try: stamp=email.utils.parsedate_to_datetime(item.findtext('pubDate')).astimezone(dt.timezone.utc).isoformat()
  except (TypeError,ValueError,AttributeError): stamp=None
  out.append(dict(id=hashlib.sha256(link.encode()).hexdigest()[:24],title=title,source=source,url=link,published=stamp,category=category(title),kind='Manchete indexada',origin='rss',description='',author=''))
 return out

def collect(query):
 params=urllib.parse.urlencode(dict(q=query+' when:7d',hl='pt-BR',gl='BR',ceid='BR:pt-419'))
 req=urllib.request.Request('https://news.google.com/rss/search?'+params,headers={'User-Agent':'Radar1910/1.0 RSS reader'})
 with urllib.request.urlopen(req,timeout=18) as r: return parse(r.read(5_000_000))

def merge(rows):
 result=[]; seen=set(); seen_titles=set()
 for row in sorted(rows,key=lambda r:r['published'] or '',reverse=True):
  title=norm(row['title']+' '+row['source'])
  if row['id'] in seen or title in seen_titles: continue
  seen.add(row['id']); seen_titles.add(title); result.append(row)
 return result[:400]

def main():
 rows=[]; failures=0
 with cf.ThreadPoolExecutor(max_workers=5) as ex:
  for f in cf.as_completed([ex.submit(collect,q) for q in QUERIES]):
   try: rows.extend(f.result())
   except Exception as e: failures+=1; print('Consulta indisponível:',type(e).__name__)
 stamp=dt.datetime.now(dt.timezone.utc).isoformat()
 # Never replace a previously deployed successful snapshot on complete failure.
 if failures==len(QUERIES) or not rows: raise SystemExit('Nenhuma manchete obtida. Publicação anterior preservada.')
 data=dict(articles=merge(rows),people=[dict(name=p) for p in PEOPLE],status=dict(last_success=stamp,successful_queries=len(QUERIES)-failures,total_queries=len(QUERIES),sources={'rss':{'status':'Parcial' if failures else 'Disponível','detail':f'{len(QUERIES)-failures}/{len(QUERIES)} consultas concluídas'}},configured={}))
 (SITE/'feed.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
 print(f"{len(data['articles'])} manchetes; {failures} consultas falharam.")
if __name__=='__main__': main()
