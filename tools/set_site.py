# Sets the public address of the card site and rebuilds everything that contains it.
# usage: python3 tools/set_site.py https://YOUR-NAME.github.io/holiday-card/
import sys,os,subprocess
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(root)
if len(sys.argv)<2 or not sys.argv[1].startswith('https://'): sys.exit('usage: python3 tools/set_site.py https://YOUR-NAME.github.io/holiday-card/')
site=sys.argv[1].strip(); site+='' if site.endswith('/') else '/'
open('site.txt','w').write(site+'\n')
subprocess.run([sys.executable,'tools/build_page.py'],check=True)
open('email-snippet.html','w').write(open('tools/email.template.html').read().replace('__SITE__',site))
print('email-snippet.html written for',site)
