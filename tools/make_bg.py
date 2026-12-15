# Generates assets/bg-guilloche.svg (guilloche rosette + sunburst + grid). Run: python3 tools/make_bg.py
import math
W,H=1600,2133; cx,cy=800,600
o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">',
'''<defs>
<radialGradient id="bg" cx="50%" cy="28%" r="75%"><stop offset="0" stop-color="#257052"/><stop offset=".5" stop-color="#14442f"/><stop offset="1" stop-color="#0a2a1f"/></radialGradient>
<radialGradient id="fade" cx="50%" cy="30%" r="62%"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<mask id="m"><rect width="100%" height="100%" fill="url(#fade)"/></mask>
<pattern id="g" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M48 0H0V48" fill="none" stroke="#d9b862" stroke-width=".6" opacity=".16"/></pattern>
</defs>''',
f'<rect width="{W}" height="{H}" fill="url(#bg)"/>','<g mask="url(#m)">',
f'<rect width="{W}" height="{H}" fill="url(#g)"/>']
N=72;R=2600
for i in range(0,N,2):
    a0=2*math.pi*i/N;a1=2*math.pi*(i+1)/N
    o.append(f'<path d="M{cx} {cy}L{cx+R*math.cos(a0):.1f} {cy+R*math.sin(a0):.1f}L{cx+R*math.cos(a1):.1f} {cy+R*math.sin(a1):.1f}Z" fill="#3b8d68" opacity=".22"/>')
for i in range(360):
    a=2*math.pi*i/360
    o.append(f'<line x1="{cx+330*math.cos(a):.1f}" y1="{cy+330*math.sin(a):.1f}" x2="{cx+R*math.cos(a):.1f}" y2="{cy+R*math.sin(a):.1f}" stroke="#d9b862" stroke-width=".5" opacity=".16"/>')
o.append('</g>')
o.append(f'<g fill="none" stroke="#d8b45a" stroke-width=".7" opacity=".5" transform="translate({cx} {cy})">')
for i in range(90):
    a=2*math.pi*i/90
    o.append(f'<circle cx="{150*math.cos(a):.1f}" cy="{150*math.sin(a):.1f}" r="220"/>')
o.append('</g>')
o.append(f'<g fill="none" stroke="#e6c670" stroke-width=".8" opacity=".7" transform="translate({cx} {cy})">')
for j in range(14):
    r0=480+j*11; amp=5+j*1.1; k=36; ph=j*.22
    pts=' '.join(f'{(r0+amp*math.sin(k*2*math.pi*t/720+ph))*math.cos(2*math.pi*t/720):.1f},{(r0+amp*math.sin(k*2*math.pi*t/720+ph))*math.sin(2*math.pi*t/720):.1f}' for t in range(721))
    o.append(f'<polygon points="{pts}"/>')
o.append('</g>')
o.append(f'<g fill="none" stroke="#c8283f" stroke-width="1.4" opacity=".95" transform="translate({cx} {cy})">')
for j in range(9):
    r0=378+j*10; amp=7; k=36; ph=j*.3+1.2
    pts=' '.join(f'{(r0+amp*math.sin(k*2*math.pi*t/720+ph))*math.cos(2*math.pi*t/720):.1f},{(r0+amp*math.sin(k*2*math.pi*t/720+ph))*math.sin(2*math.pi*t/720):.1f}' for t in range(721))
    o.append(f'<polygon points="{pts}"/>')
o+=['</g>','</svg>']
open('assets/bg-guilloche.svg','w').write('\n'.join(o))
