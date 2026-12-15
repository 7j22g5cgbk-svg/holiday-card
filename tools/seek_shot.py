# Screenshot the card at a given moment of its animation (test helper).
# usage: python3 tools/seek_shot.py <seconds> <out.png> [open_ms_into_hinge]
import sys,subprocess,os
t=float(sys.argv[1]);out=sys.argv[2];hinge=float(sys.argv[3]) if len(sys.argv)>3 else None
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html=open(root+'/index.html').read()
js='''<script>addEventListener("load",function(){setTimeout(function(){
 var c=document.getElementById("card");
 %s
 document.getAnimations().forEach(function(a){a.pause();a.currentTime=%s});
},400)})</script>''' % (('c.classList.add("open");' if hinge is not None else ''), (str(hinge*1000) if hinge is not None else str(t*1000)))
open(root+'/tmp-seek.html','w').write(html.replace('</body>',js+'</body>'))
open(root+'/tmp-seekf.html','w').write('<body style="margin:0;background:#888"><iframe src="tmp-seek.html?n=Anna" style="width:390px;height:844px;border:0"></iframe>')
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
subprocess.run([C,"--headless=new","--disable-gpu","--hide-scrollbars","--allow-file-access-from-files","--timeout=2500","--window-size=500,900","--screenshot="+out,"file://"+root+"/tmp-seekf.html"],capture_output=True)
os.remove(root+'/tmp-seek.html');os.remove(root+'/tmp-seekf.html')
