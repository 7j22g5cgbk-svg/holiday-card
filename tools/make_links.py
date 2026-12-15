# Turns recipients.csv into one personal link per person.
# Copy recipients.example.csv to recipients.csv, edit it, then run:  python3 tools/make_links.py
# Output: links.csv (name, channel, link) and a printed list. Both stay on this computer (git ignores them).
# Check: python3 tools/make_links.py --test
import csv,sys,os
from urllib.parse import quote
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
site=open(root+'/site.txt').read().strip()
site+= '' if site.endswith('/') else '/'
LANG={'en','de'};TONE={'friend','client'}

def link(name,lang,tone):
    q=[]
    if name: q.append('n='+quote(name,safe=''))
    if lang in LANG: q.append('l='+lang)
    if tone in TONE: q.append('t='+tone)
    return site+('?'+'&'.join(q) if q else '')

if '--test' in sys.argv:
    assert link('Zoë O\'Neil','de','client')==site+"?n=Zo%C3%AB%20O%27Neil&l=de&t=client"
    assert link('','','')==site
    assert link('A&B=C','fr','x')==site+"?n=A%26B%3DC"      # unknown language/tone are dropped
    print('ok');sys.exit()

src=root+'/recipients.csv'
if not os.path.exists(src): sys.exit('recipients.csv not found. Copy recipients.example.csv to recipients.csv first.')
rows=[]
for r in csv.DictReader(open(src,encoding='utf-8-sig')):
    n,l,t=(r.get('name') or '').strip(),(r.get('language') or '').strip().lower(),(r.get('tone') or '').strip().lower()
    if l and l not in LANG: print(f'note: "{n}": language "{l}" unknown, using en')
    if t and t not in TONE: print(f'note: "{n}": tone "{t}" unknown, using the neutral text')
    rows.append((n or '(no name)',(r.get('channel') or '').strip(),link(n,l,t)))
with open(root+'/links.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['name','channel','link']);w.writerows(rows)
for n,c,u in rows: print(f'{n} [{c}]\n  {u}')
print(f'\n{len(rows)} links written to links.csv')
