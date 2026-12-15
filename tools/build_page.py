# Builds index.html from tools/page.html: inlines assets/card.svg, sets the site URL from site.txt.
# Run: python3 tools/build_page.py
site=open('site.txt').read().strip()
if not site.endswith('/'): site+='/'
svg=open('assets/card.svg').read()
svg=svg.replace('<svg xmlns=','<svg class="art" aria-hidden="true" xmlns=',1)
html=open('tools/page.html').read().replace('__CARD_SVG__',svg).replace('__SITE__',site)
open('index.html','w').write(html)
print('index.html',len(html),'site',site)
