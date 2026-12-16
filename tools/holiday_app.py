# Holiday Cards: local helper for sending the cards. Python 3 standard library only.
# Run:  python3 tools/holiday_app.py        (opens nothing itself; the Dock app opens the browser)
# Check: python3 tools/holiday_app.py --test
# Listens on 127.0.0.1 only. Reads/writes recipients.csv and messages.json in the repo folder (both git-ignored).
import csv, io, json, os, re, subprocess, sys, shutil, time, urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = ROOT + '/recipients.csv'
MSG = ROOT + '/messages.json'
PORT = 8765
COLS = ['name', 'language', 'tone', 'channel', 'sent']
# Files that must never be tracked by Git.
PRIVATE = ['recipients.csv', 'links.csv', 'messages.json', '*.numbers', '*.bak-*']

DEFAULT_MSG = {
 'en': {'friend': {'subject': 'Happy Holidays', 'body': 'Dear {name}, wishing you a calm, bright holiday season. I made you a little card:'},
        'client': {'subject': "Season's Greetings", 'body': 'Dear {name}, thank you for your trust this year. Wishing you a peaceful holiday season. A card for you:'}},
 'de': {'friend': {'subject': 'Schöne Feiertage', 'body': 'Hallo {name}, ich wünsche dir ruhige, helle Feiertage. Hier ist eine kleine Karte für dich:'},
        'client': {'subject': 'Frohe Festtage', 'body': 'Guten Tag {name}, herzlichen Dank für Ihr Vertrauen in diesem Jahr. Ich wünsche Ihnen erholsame Festtage. Ihre Karte:'}},
}

def norm_lang(v):
    v = (v or '').strip().lower().rstrip('.')
    return 'de' if v in ('d', 'de', 'deu', 'deutsch', 'german', 'ger') else 'en'

def norm_tone(v):
    v = (v or '').strip().lower()
    return 'client' if v in ('client', 'kunde', 'kundin', 'formal', 'sie') else 'friend'

def norm_channel(v):
    v = (v or '').strip().lower()
    return {'wa': 'whatsapp', 'mail': 'email', 'e-mail': 'email'}.get(v, v)

def parse_csv(text):
    """Numbers/Excel exports: BOM, ; or tab instead of comma, a title line, empty extra columns."""
    text = text.lstrip('﻿')
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines: return []
    delim = max([',', ';', '\t'], key=lambda d: max(l.count(d) for l in lines[:10]))
    rows = [r for r in csv.reader(io.StringIO('\n'.join(lines)), delimiter=delim)]
    # header = first row with 2+ filled cells that contains a "name" cell; rows above it are title lines
    hi = next((i for i, r in enumerate(rows) if sum(1 for c in r if c.strip()) >= 2 and any(c.strip().lower() == 'name' for c in r)), 0)
    head = [c.strip().lower() for c in rows[hi]]
    out = []
    for r in rows[hi + 1:]:
        d = {h: (r[i].strip() if i < len(r) else '') for i, h in enumerate(head) if h}
        if not any(d.values()): continue
        out.append({'name': d.get('name', ''), 'language': norm_lang(d.get('language')), 'tone': norm_tone(d.get('tone')),
                    'channel': norm_channel(d.get('channel')), 'sent': d.get('sent', '')})
    return out

def load_people():
    if not os.path.exists(CSV): return []
    return parse_csv(open(CSV, encoding='utf-8-sig').read())

def save_people(people):
    if os.path.exists(CSV):  # dated backup before every save (matches .gitignore *.bak-*)
        shutil.copy2(CSV, ROOT + '/recipients.bak-' + datetime.now().strftime('%Y-%m-%d-%H%M%S') + '.csv')
    clean = [{c: str(p.get(c, '')).strip() for c in COLS} for p in people]
    tmp = CSV + '.tmp'
    with open(tmp, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(clean)
    os.chmod(tmp, 0o600); os.replace(tmp, CSV)

def load_msgs():
    if os.path.exists(MSG):
        try:
            m = json.load(open(MSG, encoding='utf-8'))
            return {l: {t: {**DEFAULT_MSG[l][t], **m.get(l, {}).get(t, {})} for t in DEFAULT_MSG[l]} for l in DEFAULT_MSG}
        except Exception: pass
    return DEFAULT_MSG

def save_msgs(m):
    if os.path.exists(MSG):
        shutil.copy2(MSG, ROOT + '/messages.bak-' + datetime.now().strftime('%Y-%m-%d-%H%M%S') + '.json')
    with open(MSG, 'w', encoding='utf-8') as f: json.dump(m, f, ensure_ascii=False, indent=1)

def git(*a):
    try: return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True, timeout=10).stdout
    except Exception: return None

def privacy_problems():
    """Red warning list: contact files tracked by Git, or not ignored."""
    probs = []
    tracked = git('ls-files')
    if tracked is None: return ['Could not run Git to check privacy.']
    for f in tracked.splitlines():
        if re.search(r'(recipients|links)[^/]*\.csv$|\.numbers$|\.bak-|messages\.json$', f) and f != 'recipients.example.csv':
            probs.append(f'Git tracks a contact file: {f}')
    for f in ('recipients.csv', 'links.csv'):
        if os.path.exists(ROOT + '/' + f) and subprocess.run(['git', '-C', ROOT, 'check-ignore', '-q', f]).returncode != 0:
            probs.append(f'{f} is not in .gitignore')
    return probs

def site_status():
    try: site = open(ROOT + '/site.txt').read().strip()
    except OSError: return {'site': '', 'warn': 'site.txt is missing. Links cannot be built.'}
    if not site: return {'site': '', 'warn': 'site.txt is empty. Links cannot be built.'}
    try: urllib.request.urlopen(urllib.request.Request(site, method='HEAD'), timeout=5)
    except Exception as e: return {'site': site, 'warn': f'The live site cannot be reached ({type(e).__name__}). Check your internet or GitHub Pages.'}
    return {'site': site, 'warn': ''}

def open_url(kind, subject, text):
    q = urllib.parse.quote
    if kind == 'whatsapp': app, url = 'WhatsApp', 'whatsapp://send?text=' + q(text, safe='')
    else: app, url = 'Mail', 'mailto:?subject=' + q(subject, safe='') + '&body=' + q(text, safe='')
    if os.environ.get('HC_DRYRUN'): return url  # tests: show the address, open nothing
    subprocess.run(['open', '-a', app, url])
    return url

def state():
    s = site_status()
    return {'people': load_people(), 'messages': load_msgs(), 'site': s['site'], 'siteWarn': s['warn'],
            'privacy': privacy_problems(), 'csvExists': os.path.exists(CSV)}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def ok_host(self):  # blocks other sites talking to us (DNS rebinding / cross-site posts)
        host = self.headers.get('Host', '')
        origin = self.headers.get('Origin', '')
        return host in (f'127.0.0.1:{PORT}', f'localhost:{PORT}') and origin in ('', f'http://{host}')
    def send(self, code, body, ctype='application/json'):
        b = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code); self.send_header('Content-Type', ctype + '; charset=utf-8')
        self.send_header('Content-Length', str(len(b))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if not self.ok_host(): return self.send(403, {'error': 'forbidden'})
        p = self.path.split('?')[0]
        if p == '/': return self.send(200, open(ROOT + '/tools/app.html', 'rb').read(), 'text/html')
        if p == '/api/state': return self.send(200, state())
        if p.startswith('/assets/SourceSans3-') and p.endswith('.ttf') and '..' not in p:
            return self.send(200, open(ROOT + p, 'rb').read(), 'font/ttf')
        self.send(404, {'error': 'not found'})
    def do_POST(self):
        if not self.ok_host(): return self.send(403, {'error': 'forbidden'})
        data = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))) or b'{}')
        if self.path == '/api/people': save_people(data['people']); return self.send(200, {'ok': 1})
        if self.path == '/api/messages': save_msgs(data['messages']); return self.send(200, {'ok': 1})
        if self.path == '/api/open':  # opens WhatsApp or Apple Mail with text pre-filled; never sends
            url = open_url(data['kind'], data.get('subject', ''), data['text']); return self.send(200, {'url': url})
        if self.path == '/api/quit':
            self.send(200, {'ok': 1}); os._exit(0)
        self.send(404, {'error': 'not found'})

def test():
    p = parse_csv('﻿My list 2026;;;\nname;language;tone;channel;;;\nJan;d;friend;WhatsApp;;;\n"Zoë O\'Neil-Röhm";DE;Client;email;;;\n;;;;;;\nChloé;Deutsch;;;;;\n')
    assert [x['name'] for x in p] == ['Jan', "Zoë O'Neil-Röhm", 'Chloé'], p
    assert [x['language'] for x in p] == ['de', 'de', 'de'] and p[1]['tone'] == 'client' and p[0]['channel'] == 'whatsapp'
    assert parse_csv('name,language\nAnna,en\n')[0]['language'] == 'en'
    print('ok')

if __name__ == '__main__':
    if '--test' in sys.argv: test(); sys.exit()
    ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
