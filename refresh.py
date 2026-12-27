import json,re,urllib.request,html.parser,pathlib,sys
URL='https://www.jeancoutu.com/localisateur-succursale/succursales-par-province/'
class Parser(html.parser.HTMLParser):
 def __init__(self):super().__init__();self.href=None;self.parts=[];self.rows=[]
 def handle_starttag(self,tag,attrs):
  if tag=='a':
   self.href=dict(attrs).get('href','');self.parts=[]
  elif tag=='br' and self.href is not None:self.parts.append('\n')
 def handle_data(self,data):
  if self.href is not None:self.parts.append(data)
 def handle_endtag(self,tag):
  if tag!='a' or self.href is None:return
  href=self.href;lines=[re.sub(r'\s+',' ',x).strip() for x in ''.join(self.parts).split('\n') if x.strip()]
  if re.search(r'/localisateur-succursale/[^/]+/\d+/?$',href) and len(lines)>=3:
   idx=next((i for i,x in enumerate(lines) if re.search(r'\((QC|NB|ON|NS|NL|PE|AB|BC|MB|SK|YT|NT|NU)\)\s*[A-Z]\d[A-Z]\s*\d[A-Z]\d',x,re.I)),None)
   if idx is not None and idx>=2:
    m=re.match(r'(.+?)\s*\((QC|NB|ON|NS|NL|PE|AB|BC|MB|SK|YT|NT|NU)\)\s*([A-Z]\d[A-Z]\s*\d[A-Z]\d)',lines[idx],re.I)
    if m:self.rows.append(dict(business='Jean Coutu',city=m[1].strip(),province=m[2].upper(),address=', '.join(lines[1:idx]),postal_code=re.sub(r'\s','',m[3]).upper(),phone=next((x for x in lines[idx+1:] if re.fullmatch(r'\d{3}[ .-]\d{3}[ .-]\d{4}',x)),''),source_url=urllib.request.urljoin(URL,href)))
  self.href=None;self.parts=[]
req=urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0 (compatible; SaveRouteDirectoryRefresh/1.0)'})
try:
 with urllib.request.urlopen(req,timeout=35) as r:raw=r.read(4_000_000).decode('utf-8','replace')
except Exception as e:sys.exit('Fetch failed; old JSON retained: '+str(e))
p=Parser();p.feed(raw);unique={r['source_url']:r for r in p.rows};rows=list(unique.values())
# Never overwrite the previous good file with an empty or unusually small extraction.
if len(rows)<100:sys.exit(f'Only {len(rows)} valid stores; old JSON retained')
path=pathlib.Path('jeancoutu-businesses.json');tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');tmp.replace(path)
print('Saved',len(rows),'stores')
