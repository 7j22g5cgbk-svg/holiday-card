# Generates assets/card.svg: Art Deco gold-foil pattern on green paper (no text).
# Run: python3 tools/make_card.py
import math
W,H=800,1120
LEFT,TOP,RIGHT,BOT=46,46,754,1074          # pattern area
CW=(RIGHT-LEFT)/4                           # cell width (4 cells across)
A=30; P=(1074-46)/5                                 # ribbon wave amplitude / period
R=86                                        # fan radius
GOLD='url(#gold)'
body=[]

ARCH=46                                      # arc height of each ribbon segment
L=P/2; RAD=(L*L/4+ARCH*ARCH)/(2*ARCH)
def arc(i,y):
    """Ribbon offset: pointed ogee made of circular arcs with sharp cusps."""
    u=(y-TOP)%P; seg=int(u//L); t=u-seg*L
    sign=(1 if seg==0 else -1)*(1 if i%2==0 else -1)
    return sign*(math.sqrt(max(RAD*RAD-(t-L/2)**2,0))-(RAD-ARCH))

# ribbons: 5 pointed-arch bands, neighbours in antiphase
for i in range(5):
    X=LEFT+i*CW
    for off in (-10.8,-7.2,-3.6,0,3.6,7.2,10.8):
        pts=' '.join(f'{X+off+arc(i,y):.1f},{y}' for y in range(TOP-8,BOT+12,3))
        body.append(f'<polyline points="{pts}"/>')

# fans + diamonds, half-drop between neighbouring cells
fans=[]
for i in range(4):
    cx=LEFT+CW*(i+.5)
    base=TOP+(.75*P if i%2==0 else .25*P)
    for k in range(-1,5):
        yb=base+k*P+40
        if yb-R>BOT or yb+14<TOP: continue
        for f in (.24,.32,.40,.48,.98,1.06):
            r=R*f
            fans.append(f'<path d="M{cx-r:.1f} {yb:.1f}A{r:.1f} {r:.1f} 0 0 1 {cx+r:.1f} {yb:.1f}"/>')
        for n in range(1,36):
            a=math.pi*n/36
            fans.append(f'<line x1="{cx-math.cos(a)*R*(.5 if n%2 else .62):.1f}" y1="{yb-math.sin(a)*R*(.5 if n%2 else .62):.1f}" x2="{cx-math.cos(a)*R*.96:.1f}" y2="{yb-math.sin(a)*R*.96:.1f}"/>')
        for f in (.3,.42,.54,.66):
            r=R*f
            fans.append(f'<path d="M{cx-r:.1f} {yb:.1f}A{r:.1f} {r:.1f} 0 0 0 {cx+r:.1f} {yb:.1f}"/>')
        yp=yb-40+P/2
        fans.append(f'<polygon class="fill" points="{cx:.1f},{yp-8:.1f} {cx+5:.1f},{yp:.1f} {cx:.1f},{yp+8:.1f} {cx-5:.1f},{yp:.1f}"/>')
        for f in (.2,.3):
            r=R*f
            fans.append(f'<path d="M{cx-r:.1f} {yp+16:.1f}A{r:.1f} {r:.1f} 0 0 1 {cx+r:.1f} {yp+16:.1f}"/>')
        fans.append(f'<path class="thick" d="M{cx-R*.62:.1f} {yb:.1f}A{R*.62:.1f} {R*.62:.1f} 0 0 1 {cx+R*.62:.1f} {yb:.1f}"/>')
        d=11
        fans.append(f'<polygon class="fill" points="{cx:.1f},{yb-d*1.5:.1f} {cx+d:.1f},{yb:.1f} {cx:.1f},{yb+d*1.5:.1f} {cx-d:.1f},{yb:.1f}"/>')

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<defs>
<linearGradient id="gold" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="{H}">
<stop offset="0" stop-color="#C9A85C"/><stop offset=".28" stop-color="#EBD38E"/><stop offset=".5" stop-color="#D4B466"/><stop offset=".74" stop-color="#F2DFA3"/><stop offset="1" stop-color="#C4A257"/>
</linearGradient>
<radialGradient id="glow" cx="50%" cy="46%" r="65%"><stop offset="0" stop-color="#2E6650" stop-opacity=".55"/><stop offset="1" stop-color="#1E4636" stop-opacity="0"/></radialGradient>
<filter id="deckle" x="-3%" y="-3%" width="106%" height="106%">
<feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="3" seed="7" result="n"/>
<feDisplacementMap in="SourceGraphic" in2="n" scale="10" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="grain" x="0" y="0" width="100%" height="100%">
<feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="3"/>
<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .09 -.02"/>
</filter>
<clipPath id="oval"><ellipse cx="400" cy="560" rx="181" ry="231"/></clipPath>
<clipPath id="area"><rect x="{LEFT}" y="{TOP}" width="{RIGHT-LEFT}" height="{BOT-TOP}"/></clipPath>
</defs>
<rect x="14" y="14" width="{W-28}" height="{H-28}" fill="#1E4636" filter="url(#deckle)"/>
<rect x="22" y="22" width="{W-44}" height="{H-44}" fill="url(#glow)"/>
<rect x="22" y="22" width="{W-44}" height="{H-44}" filter="url(#grain)"/>
<g clip-path="url(#area)" fill="none" stroke="{GOLD}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
{chr(10).join(body)}
<g stroke-width="1.5">{chr(10).join(fans)}</g>
</g>
<style>.fill{{fill:{GOLD};stroke:none}}.thick{{stroke-width:4.5}}</style>
<ellipse cx="400" cy="560" rx="181" ry="231" fill="#1E4636"/>
<g clip-path="url(#oval)"><rect x="200" y="320" width="400" height="480" filter="url(#grain)"/></g>
<ellipse cx="400" cy="560" rx="172" ry="222" fill="none" stroke="{GOLD}" stroke-width="4"/>
<ellipse cx="400" cy="560" rx="163" ry="213" fill="none" stroke="{GOLD}" stroke-width="1.8"/>
<rect x="{LEFT-6}" y="{TOP-6}" width="{RIGHT-LEFT+12}" height="{BOT-TOP+12}" fill="none" stroke="{GOLD}" stroke-width="4"/>
</svg>'''
open('assets/card.svg','w').write(svg)

# inside page: same paper + border, one small fan ornament top and bottom
defs=svg[svg.index('<defs>'):svg.index('</defs>')+7]
orn=[]
def fan(cx,yb,R2,flip):
    g=[]
    sg=-1 if flip else 1
    for f in (.4,.65,1):
        r=R2*f
        g.append(f'<path d="M{cx-r:.1f} {yb}A{r:.1f} {r:.1f} 0 0 {0 if flip else 1} {cx+r:.1f} {yb}"/>')
    for n in range(1,12):
        a=math.pi*n/12
        g.append(f'<line x1="{cx-math.cos(a)*R2*.4:.1f}" y1="{yb-sg*math.sin(a)*R2*.4:.1f}" x2="{cx-math.cos(a)*R2:.1f}" y2="{yb-sg*math.sin(a)*R2:.1f}"/>')
    g.append(f'<polygon class="fill" points="{cx},{yb-11} {cx+7},{yb} {cx},{yb+11} {cx-7},{yb}"/>')
    return ''.join(g)
orn.append(fan(400,200,95,False)); orn.append(fan(400,920,95,True))
inside=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{defs}
<rect x="14" y="14" width="{W-28}" height="{H-28}" fill="#1E4636" filter="url(#deckle)"/>
<rect x="22" y="22" width="{W-44}" height="{H-44}" fill="url(#glow)"/>
<rect x="22" y="22" width="{W-44}" height="{H-44}" filter="url(#grain)"/>
<style>.fill{{fill:{GOLD};stroke:none}}</style>
<g fill="none" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round">{''.join(orn)}</g>
<rect x="{LEFT-6}" y="{TOP-6}" width="{RIGHT-LEFT+12}" height="{BOT-TOP+12}" fill="none" stroke="{GOLD}" stroke-width="4"/>
</svg>'''
open('assets/card-inside.svg','w').write(inside)
