# Makes the preview image and the fallback PNGs: the card lying on dark grey stone.
# Run: python3 tools/compose.py   ->  assets/og.png, assets/card-en.png, card-de.png (+ -inside)
import subprocess,os,io
from PIL import Image
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
def shot(w,h,query,out,colors=None):
    tmp=root+'/shots/_c.png'
    subprocess.run([C,"--headless=new","--disable-gpu","--hide-scrollbars","--allow-file-access-from-files",
        "--run-all-compositor-stages-before-draw","--virtual-time-budget=8000",f"--window-size={w},{h}",
        "--screenshot="+tmp,f"file://{root}/tools/compose.html?w={w}&h={h}&{query}"],capture_output=True)
    im=Image.open(tmp).convert('RGB').crop((0,0,w,h))
    if colors: im=im.quantize(colors=colors,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG)
    im.save(root+'/'+out,optimize=True)
    print(out,os.path.getsize(root+'/'+out)//1024,'KB',im.size)
shot(1200,630,"layout=og&l=en","assets/og.png",colors=64)
for l in ("en","de"):
    shot(1080,1350,f"layout=cover&l={l}",f"assets/card-{l}.png",colors=200)
    shot(1080,1350,f"layout=inside&l={l}",f"assets/card-{l}-inside.png",colors=200)
