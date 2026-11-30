import sys
out = sys.argv[1]
W,H = 1300,740
y0,p = 170,44
rows_r = [("RST","GND"),("SVP","NC"),("IO26","SVN"),("IO18","IO35"),("IO19","IO33"),("IO23","IO34"),("IO5","TMS"),("3.3V","NC"),("TCK","SD2"),("SD3","CMD")]
rows_l = [("GND","TXD"),("IO27","RXD"),("IO25","IO22"),("IO32","IO21"),("TDI","IO17"),("IO4","IO16"),("IO0","GND"),("IO2","VCC"),("SD1","TDO"),("CLK","SDD")]
XI,XO = 385,425
# (esp label, row, inner?, cc pin, cc name, colour, lane)
wires = [
 ("GND",0,False,1,"GND","#222222",500),
 ("IO26",2,True,3,"GDO0  (TX data)","#d9822b",524),
 ("IO18",3,True,5,"SCK","#c9a400",548),
 ("IO19",4,True,7,"MISO","#2e9e4f",572),
 ("IO33",4,False,8,"GDO2  (RX data)","#8a4fd3",596),
 ("IO23",5,True,6,"MOSI","#1f77d0",572),
 ("IO5",6,True,4,"CSN","#7a7a7a",548),
 ("3.3V",7,True,2,"VCC  (3.3V only)","#d62728",524),
]
col = {(w[1],w[2]):w[5] for w in wires}
s=[]
a=s.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="DejaVu Sans, Arial, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
a('<text x="60" y="48" font-size="26" font-weight="bold" fill="#111">CC1101 → D1 Mini ESP32 wiring</text>')
# ESP board
a('<rect x="60" y="90" width="400" height="580" rx="18" fill="#1d5fa8" stroke="#123c6b" stroke-width="3"/>')
a('<text x="260" y="128" font-size="17" fill="#ffffff" text-anchor="middle" letter-spacing="2">LIVE MINI KIT ESP32</text>')
a('<rect x="225" y="640" width="70" height="42" rx="6" fill="#c8c8c8" stroke="#777" stroke-width="2"/>')
a('<text x="260" y="705" font-size="14" fill="#444" text-anchor="middle">USB-C</text>')
for i,(o,inn) in enumerate(rows_l):
    y=y0+p*i
    for x in (95,135):
        a(f'<circle cx="{x}" cy="{y}" r="9" fill="#0f3a69" stroke="#9db8d6" stroke-width="2"/>')
    a(f'<text x="156" y="{y+5}" font-size="14" fill="#9fc0e3" font-family="DejaVu Sans Mono, monospace">{o}</text>')
    a(f'<text x="204" y="{y+5}" font-size="14" fill="#9fc0e3" font-family="DejaVu Sans Mono, monospace">{inn}</text>')
for i,(inn,o) in enumerate(rows_r):
    y=y0+p*i
    for x,lab,isin,tx in ((XI,inn,True,268),(XO,o,False,320)):
        c=col.get((i,isin))
        if c:
            a(f'<rect x="{tx-4}" y="{y-13}" width="{len(lab)*9+9}" height="24" rx="5" fill="#ffffff"/>')
            a(f'<text x="{tx}" y="{y+5}" font-size="15" font-weight="bold" fill="{c}" font-family="DejaVu Sans Mono, monospace">{lab}</text>')
            a(f'<circle cx="{x}" cy="{y}" r="10" fill="{c}" stroke="#ffffff" stroke-width="3"/>')
        else:
            a(f'<text x="{tx}" y="{y+5}" font-size="14" fill="#9fc0e3" font-family="DejaVu Sans Mono, monospace">{lab}</text>')
            a(f'<circle cx="{x}" cy="{y}" r="9" fill="#0f3a69" stroke="#9db8d6" stroke-width="2"/>')
a('<text x="260" y="88" font-size="0"> </text>')
a('<text x="60" y="76" font-size="15" fill="#444">ESP32 seen from the label side (bottom), USB-C pointing down</text>')
# CC1101 symbol
CX=700; ty0=120; tp=60
a(f'<rect x="{CX}" y="{ty0-45}" width="250" height="{tp*7+90}" rx="12" fill="#eef3f9" stroke="#123c6b" stroke-width="3"/>')
a(f'<text x="{CX+125}" y="{ty0+tp*7+75}" font-size="18" font-weight="bold" fill="#123c6b" text-anchor="middle">CC1101 module</text>')
for k,(lab,row,isin,pin,name,c,lane) in enumerate(wires):
    sy=y0+p*row; ty=ty0+tp*k
    if isin:
        d=f'M{XI},{sy} L{XI+22},{sy-22} L{lane},{sy-22} L{lane},{ty} L{CX},{ty}'
    else:
        d=f'M{XO},{sy} L{lane},{sy} L{lane},{ty} L{CX},{ty}'
    a(f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="9" stroke-linejoin="round"/>')
    a(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
    a(f'<circle cx="{CX}" cy="{ty}" r="15" fill="{c}" stroke="#fff" stroke-width="3"/>')
    a(f'<text x="{CX}" y="{ty+6}" font-size="16" font-weight="bold" fill="#fff" text-anchor="middle">{pin}</text>')
    a(f'<text x="{CX+26}" y="{ty+6}" font-size="16" fill="#111">{name}</text>')
    a(f'<text x="{CX-22}" y="{ty-9}" font-size="13" fill="{c}" font-weight="bold" text-anchor="end">{lab}</text>')
# redraw used ESP pins on top of wires
for (lab,row,isin,pin,name,c,lane) in wires:
    x=XI if isin else XO
    a(f'<circle cx="{x}" cy="{y0+p*row}" r="10" fill="{c}" stroke="#ffffff" stroke-width="3"/>')
# physical header inset
MX,MY=1010,150
a(f'<text x="{MX+110}" y="{MY-28}" font-size="15" fill="#444" text-anchor="middle">Module header, component side up</text>')
a(f'<rect x="{MX+92}" y="{MY-12}" width="36" height="60" fill="#d4a93a" stroke="#8a6a12" stroke-width="2"/>')
a(f'<text x="{MX+140}" y="{MY+18}" font-size="13" fill="#444">antenna</text>')
a(f'<rect x="{MX}" y="{MY+48}" width="220" height="330" rx="6" fill="#1d5fa8" stroke="#123c6b" stroke-width="3"/>')
a(f'<rect x="{MX+80}" y="{MY+150}" width="60" height="60" fill="#222"/>')
a(f'<text x="{MX+110}" y="{MY+235}" font-size="13" fill="#cfe0f3" text-anchor="middle">CC1101 chip</text>')
pc={w[3]:w[5] for w in wires}
for n in range(1,9):
    cx=MX+38+((n-1)//2)*48; cy=MY+340 if n%2 else MY+292
    if n==1:
        a(f'<rect x="{cx-17}" y="{cy-17}" width="34" height="34" fill="{pc[n]}" stroke="#fff" stroke-width="3"/>')
    else:
        a(f'<circle cx="{cx}" cy="{cy}" r="17" fill="{pc[n]}" stroke="#fff" stroke-width="3"/>')
    a(f'<text x="{cx}" y="{cy+6}" font-size="16" font-weight="bold" fill="#fff" text-anchor="middle">{n}</text>')
a(f'<text x="{MX+110}" y="{MY+402}" font-size="13" fill="#444" text-anchor="middle">Pin 1 is the square pad. Colours match the wires.</text>')
# warning
a('<rect x="560" y="640" width="690" height="62" rx="10" fill="#fff3f2" stroke="#d62728" stroke-width="2"/>')
a('<text x="578" y="666" font-size="16" font-weight="bold" fill="#b01c1c">Power the CC1101 from the pin labelled 3.3V.</text>')
a('<text x="578" y="689" font-size="15" fill="#b01c1c">The ESP32 pin labelled VCC is 5V and will damage the module.</text>')
a('</svg>')
open(out,'w').write('\n'.join(s))
