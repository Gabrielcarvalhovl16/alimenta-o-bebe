# Gera o index.html autônomo (imagens embutidas) a partir do index-leve.html.
# Uso: python3 build-standalone.py
import base64,re,json,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
h=open('index-leve.html',encoding='utf-8').read()
names=sorted(set(re.findall(r'src="images/([a-z0-9-]+)\.webp"',h)))
names=[n for n in set(names+['produto-principal']) if n!='produto-principal-480' and os.path.exists(f'images/{n}.webp')]
m={n:'data:image/webp;base64,'+base64.b64encode(open(f'images/{n}.webp','rb').read()).decode() for n in names}
h=re.sub(r'<link rel="preload" as="image"[^>]*>\n','',h)
h=re.sub(r'\s+srcset="[^"]*"','',h); h=re.sub(r'\s+sizes="[^"]*"','',h)
h=h.replace('images/produto-principal-480.webp','images/produto-principal.webp')
h=re.sub(r'<img src="images/([a-z0-9-]+)\.webp"',lambda x:('<img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" data-img="'+x.group(1)+'"') if x.group(1) in m else x.group(0),h)
js='<script>const IMG='+json.dumps(m)+';document.querySelectorAll("img[data-img]").forEach(i=>{i.src=IMG[i.dataset.img]});</script>\n'
h=h.replace('<script>\n/* ===== CONFIGURAÇÃO',js+'<script>\n/* ===== CONFIGURAÇÃO',1)
open('index.html','w',encoding='utf-8').write(h); print('index.html gerado',len(h)//1024,'KB')
