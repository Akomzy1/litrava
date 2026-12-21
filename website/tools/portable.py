from pathlib import Path
from base64 import b64encode
import re
p=Path(__file__).resolve().parents[1]
def data(n):
 f=p/n
 return 'data:'+{'.woff':'font/woff','.svg':'image/svg+xml','.webp':'image/webp','.mp4':'video/mp4'}[f.suffix]+';base64,'+b64encode(f.read_bytes()).decode()
s=(p/'index.html').read_text(encoding='utf-8')
s=re.sub('<link rel="preload".*?>','',s)
s=re.sub('<link rel="stylesheet" href="(.+?)">',lambda m:'<style>\n'+(p/m[1]).read_text(encoding='utf-8')+'\n</style>',s)
scripts=re.findall('<script defer src="(.+?)"></script>',s)
s=re.sub('<script defer src="(.+?)"></script>','',s)
s=re.sub(r'(?:assets|brand)/[\w-]+\.(?:webp|woff|svg|mp4)',lambda m:data(m[0]),s)
s=s.replace('</body>','\n'.join('<script>\n'+(p/src).read_text(encoding='utf-8')+'\n</script>' for src in scripts)+'</body>')
s+='\n<!--\n'+'\n'.join(i.read_text(encoding='utf-8') for i in [p/'vendor/LICENSE.txt',*p.glob('assets/*license.txt')]).replace('--','—')+'\n-->'
(p/'LitravaEnergies_Preview.html').write_text(s, encoding='utf-8',newline='\n')
