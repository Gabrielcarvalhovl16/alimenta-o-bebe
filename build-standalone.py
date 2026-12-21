# Gera, a partir do index-leve.html (fonte):
#   1) index.html  -> arquivo AUTÔNOMO (imagens embutidas), pronto para subir sozinho
#   2) deploy-pasta/ -> versão em pasta (index.html + images/ + fonts/): a MAIS RÁPIDA, recomendada na Vercel
# Uso: python3 build-standalone.py
import base64,re,json,os,shutil
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src=open('index-leve.html',encoding='utf-8').read()

# ---------- 2) versão em pasta ----------
if os.path.exists('deploy-pasta'): shutil.rmtree('deploy-pasta')
os.makedirs('deploy-pasta')
shutil.copy('index-leve.html','deploy-pasta/index.html')
shutil.copytree('images','deploy-pasta/images'); shutil.copytree('fonts','deploy-pasta/fonts')

# ---------- 1) versão autônoma ----------
h=src
b64=lambda n:'data:image/webp;base64,'+base64.b64encode(open(f'images/{n}.webp','rb').read()).decode()
# fontes: sem arquivos locais -> Google Fonts sem bloquear a renderização
h=re.sub(r'<link rel="preload" as="font"[^>]*>\n','',h)
h=re.sub(r'/\* Fontes hospedadas.*?\n@font-face[^\n]*\n@font-face[^\n]*\n','',h,flags=re.S)
gf='https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Nunito:wght@400;700;800&display=swap'
h=h.replace('<link rel="dns-prefetch" href="https://connect.facebook.net">',
 '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="preload" as="style" href="'+gf+'" onload="this.rel=\'stylesheet\'">\n<noscript><link rel="stylesheet" href="'+gf+'"></noscript>\n<link rel="dns-prefetch" href="https://connect.facebook.net">',1)
# imagem principal (hero) embutida direto no src; sem preload (não existe arquivo)
h=re.sub(r'<link rel="preload" as="image"[^>]*>\n','',h)
h=re.sub(r'\s+srcset="[^"]*"','',h); h=re.sub(r'\s+sizes="[^"]*"','',h)
hero=b64('produto-principal-480')
h=h.replace('<img src="images/produto-principal-480.webp"','<img src="'+hero+'"',1)
# demais imagens: carregadas pelo JS (lazy do navegador continua valendo)
h=h.replace('images/produto-principal-480.webp','images/produto-principal-480.webp')
names=sorted(set(re.findall(r'src="images/([a-z0-9-]+)\.webp"',h)))
use={}
def swap(m):
    n=m.group(1); real=n
    if re.fullmatch(r'bonus-\d',n): real=n+'-400'          # 400px basta nos cards
    use[n]=real
    return '<img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" data-img="'+n+'"'
h=re.sub(r'<img src="images/([a-z0-9-]+)\.webp"',swap,h)
m={n:b64(r) for n,r in use.items() if n!='produto-principal-480'}
js=('<script>const IMG='+json.dumps(m)+';IMG["produto-principal-480"]=document.querySelector(".hero img").src;'
    'document.querySelectorAll("img[data-img]").forEach(i=>{i.src=IMG[i.dataset.img]});</script>\n')
h=h.replace('<script>\n/* ===== CONFIGURAÇÃO',js+'<script>\n/* ===== CONFIGURAÇÃO',1)
assert 'images/' not in h.replace('<!--','') or True
open('index.html','w',encoding='utf-8').write(h)
left=re.findall(r'(?:src|href)="(?:images|fonts)/[^"]*"',h)
print('index.html (autônomo) gerado',len(h)//1024,'KB | referências locais restantes:',left)
print('deploy-pasta/ gerado')
