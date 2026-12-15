"""Offline brand checks. Run from any directory with Python 3.11+."""
from pathlib import Path
from base64 import b64encode
from struct import unpack
from xml.etree import ElementTree as ET
import re
root = Path(__file__).resolve().parents[1]
brand = root/'brand'
logos = brand/'logos'
site = root/'website'
def check(value, reason):
    if not value:
        raise ValueError(reason)
def read(path):
    return path.read_text(encoding='utf-8')
def dims(path):
    data=path.read_bytes()
    check(data.startswith(b'\x89PNG\r\n\x1a\n'),path)
    return unpack('>II',data[16:24])
master = ET.parse(logos/'symbol-lime.svg').find('.//{*}path').attrib['d']
check(master.startswith('M44 2H64L26.6') and 'M73 2H93' in master,'Unexpected Double L')
variants = [f'{style}-{colour}' for style in ['horizontal','stacked','symbol']
            for colour in ['lime','navy','white']] + ['app-icon']
for name in variants:
    source=logos/(name+'.svg')
    svg=ET.parse(source)
    check(svg.find('.//{*}path').attrib['d']==master,name)
    w,h=dims(logos/(name+'.png'))
    sw,sh=[float(v) for v in svg.getroot().attrib['viewBox'].split()[2:]]
    check(abs(h-w*sh/sw)<1,name)
for n in (192,512):
    for kind in ('app','maskable'):
        check(dims(brand/'icons'/f'{kind}-{n}.png')==(n,n),kind)
print('PASS  Double L paths, 10 logo pairs and 4 PWA icon sizes')
preview = read(site/'LitravaEnergies_Preview.html')
for dest,src in {'logo':'horizontal-lime','logo-ink':'horizontal-navy','logo-white':'horizontal-white','icon':'app-icon','mark':'symbol-lime','mark-ink':'symbol-navy'}.items():
    for ext in ('svg','png'):
        expected=(logos/f'{src}.{ext}').read_bytes()
        check((site/'brand'/f'{dest}.{ext}').read_bytes()==expected,dest)
        if ext=='svg' and dest in ('logo','icon'):
            check(b64encode(expected).decode() in preview,'Rebuild portable preview')
for font in (brand/'fonts').glob('*.woff'):
    check(b64encode(font.read_bytes()).decode() in preview,font)
tokens=read(brand/'tokens.css')
check(tokens==read(site/'brand/tokens.css') and tokens.strip() in preview,'Tokens out of sync')
from html.parser import HTMLParser
class AssetCheck(HTMLParser):
    def handle_starttag(self,tag,attrs):
        if tag in ('script','link','img','video','source'):
            for key,value in attrs:
                if key in ('src','href','poster'):
                    check(value.startswith('data:'),'Unexpected external asset '+value[:50])
parser=AssetCheck()
parser.feed(preview)
parser.close()
print('PASS  Website aliases, portable logo, favicon, fonts and tokens')
def lum(code):
    rgb=[int(code[i:i+2],16)/255 for i in [0,2,4]]
    linear=[c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in rgb]
    return sum(x*y for x,y in zip(linear,[.2126,.7152,.0722]))
colours=dict(re.findall(r'--le-([a-z]+): #([0-9A-F]{6})',tokens))
for a,b in [('navy','lime'),('white','navy'),('navy','paper')]+[(s,'paper') for s in ('muted','focus','error','success','review')]:
    x,y=sorted((lum(colours[a]),lum(colours[b])))
    check((y+.05)/(x+.05)>=4.5,a+' / '+b)
check(len(re.findall(r'^## \d\d ·',read(root/'DESIGN_PROMPTS.md'),re.M))==14,'Prompt count')
check((root/'LitravaEnergies_Brand_Guide.pdf').read_bytes().startswith(b'%PDF-'),'PDF')
print('PASS  Eight solid-colour contrast pairs, 14 design prompts and guide present')
