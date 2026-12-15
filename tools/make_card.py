# Generates assets/card.svg (cover) and assets/card-inside.svg.
# Art Deco gold foil on green paper: overlapping scale/fan tiling (seigaiha style).
# Run: python3 tools/make_card.py
import math
W,H=800,1120
LEFT,TOP,RIGHT,BOT=46,46,754,1074
GOLD='url(#gold)'
GREEN='#1E4636'
CW=(RIGHT-LEFT)/3            # 3 scales across
R=CW/2                       # scale radius
ROWP=(BOT-TOP-R)/8.5         # row pitch (about R, so scales overlap like fish scales)

def arc_path(cx,yb,r):
    return f'M{cx-r:.1f} {yb:.1f}A{r:.1f} {r:.1f} 0 0 1 {cx+r:.1f} {yb:.1f}'

def scale(cx,yb):
    """One scale: green fill (hides what is behind), ring bands, sunburst, diamond.
    Strokes are merged into a few paths (pathLength=1) so the page can draw them in."""
    d=math.hypot(cx-400,yb-560)
    delay=.6+d/760*1.4
    band=''.join(arc_path(cx,yb,R*f) for f in (.945,.89,.835,.78))
    rays=''.join(f'M{cx-math.cos(a)*r0:.1f} {yb-math.sin(a)*r0:.1f}L{cx-math.cos(a)*R*.72:.1f} {yb-math.sin(a)*R*.72:.1f}'
                 for a,r0 in ((math.pi*n/40,R*(.5 if n%2 else .56)) for n in range(1,40)))
    inner=''.join(arc_path(cx,yb,R*f) for f in (.72,.46,.39,.32,.25))
    dd=11
    return (f'<g class="sc" style="--d:{delay:.2f}s">'
        f'<path d="{arc_path(cx,yb,R)}Z" fill="{GREEN}" stroke="none"/>'
        f'<path d="{arc_path(cx,yb,R)}Z" fill="url(#glow)" stroke="none"/>'
        f'<path class="ln thick" pathLength="1" d="{arc_path(cx,yb,R)}"/>'
        f'<path class="ln" pathLength="1" d="{band}"/>'
        f'<path class="ln" pathLength="1" d="{rays}"/>'
        f'<path class="ln" pathLength="1" d="{inner}"/>'
        f'<polygon class="fill dia" points="{cx:.1f},{yb-dd*1.6:.1f} {cx+dd:.1f},{yb:.1f} {cx:.1f},{yb+dd*1.6:.1f} {cx-dd:.1f},{yb:.1f}"/></g>')

scales=[]
k=0
while True:
    yb=TOP+R+k*ROWP
    if yb-R>BOT: break
    xs=[LEFT+CW*(j+.5) for j in range(3)] if k%2==0 else [LEFT+CW*j for j in range(4)]
    for cx in xs: scales.append(scale(cx,yb))
    k+=1

defs='''<defs>
<linearGradient id="gold" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="%d" y2="%d">
<stop offset="0" stop-color="#C9A85C"/><stop offset=".28" stop-color="#EBD38E"/><stop offset=".5" stop-color="#D4B466"/><stop offset=".74" stop-color="#F2DFA3"/><stop offset="1" stop-color="#C4A257"/>
</linearGradient>
<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="400" cy="520" r="500" gradientTransform="translate(400 520) scale(1 1.4) translate(-400 -520)"><stop offset="0" stop-color="#2E6650" stop-opacity=".55"/><stop offset="1" stop-color="#1E4636" stop-opacity="0"/></radialGradient>
<filter id="deckle" x="-3%%" y="-3%%" width="106%%" height="106%%">
<feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="3" seed="7" result="n"/>
<feDisplacementMap in="SourceGraphic" in2="n" scale="10" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="grain" x="0" y="0" width="100%%" height="100%%">
<feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="3"/>
<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .09 -.02"/>
</filter>
<clipPath id="oval"><ellipse cx="400" cy="560" rx="181" ry="231"/></clipPath>
<clipPath id="area"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath>
</defs>
<style>.fill{fill:url(#gold);stroke:none}.thick{stroke-width:4.5}</style>''' % (W,H,LEFT,TOP,RIGHT-LEFT,BOT-TOP)

paper=f'''<rect x="14" y="14" width="{W-28}" height="{H-28}" fill="{GREEN}" filter="url(#deckle)"/>
<rect x="22" y="22" width="{W-44}" height="{H-44}" fill="url(#glow)"/>'''
grain='<rect x="22" y="22" width="%d" height="%d" filter="url(#grain)"/>' % (W-44,H-44)
border=f'<rect class="ln" pathLength="1" style="--d:0s" x="{LEFT-6}" y="{TOP-6}" width="{RIGHT-LEFT+12}" height="{BOT-TOP+12}" fill="none" stroke="{GOLD}" stroke-width="4"/>'

cover=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{defs}
{paper}
<g clip-path="url(#area)" fill="none" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
{chr(10).join(scales)}
</g>
{grain}
<ellipse cx="400" cy="560" rx="181" ry="231" fill="{GREEN}"/>
<ellipse cx="400" cy="560" rx="181" ry="231" fill="url(#glow)"/>
<g clip-path="url(#oval)"><rect x="200" y="320" width="400" height="480" filter="url(#grain)"/></g>
<ellipse class="ln" pathLength="1" style="--d:.2s" cx="400" cy="560" rx="172" ry="222" fill="none" stroke="{GOLD}" stroke-width="4"/>
<ellipse class="ln" pathLength="1" style="--d:.4s" cx="400" cy="560" rx="163" ry="213" fill="none" stroke="{GOLD}" stroke-width="1.8"/>
{border}
</svg>'''
open('assets/card.svg','w').write(cover)

# inside page: same paper + border, small fan ornament top and bottom
def fan(cx,yb,R2,flip):
    g=[];sg=-1 if flip else 1
    for f in (.4,.65,1):
        r=R2*f
        g.append(f'<path d="M{cx-r:.1f} {yb}A{r:.1f} {r:.1f} 0 0 {0 if flip else 1} {cx+r:.1f} {yb}"/>')
    for n in range(1,12):
        a=math.pi*n/12
        g.append(f'<line x1="{cx-math.cos(a)*R2*.4:.1f}" y1="{yb-sg*math.sin(a)*R2*.4:.1f}" x2="{cx-math.cos(a)*R2:.1f}" y2="{yb-sg*math.sin(a)*R2:.1f}"/>')
    g.append(f'<polygon class="fill" points="{cx},{yb-11} {cx+7},{yb} {cx},{yb+11} {cx-7},{yb}"/>')
    return ''.join(g)
inside=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{defs}
{paper}
{grain}
<g fill="none" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round">{fan(400,200,95,False)}{fan(400,920,95,True)}</g>
{border}
</svg>'''
open('assets/card-inside.svg','w').write(inside)
print(len(cover),len(scales))
