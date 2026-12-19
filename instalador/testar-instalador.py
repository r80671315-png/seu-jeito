"""Teste em pasta limpa simulada, no PC do Rafael, sem tocar a viva.

1. Instala silencioso em A:\\SeuJeito-build\\teste-instalado (sem atalho
   na área de trabalho, para não mexer na tela dele).
2. Sobe o servidor headless com o Python EMBUTIDO, porta separada e
   dados de teste separados; tela responde e diz "Seu Jeito".
3. Cria 4 fotos de teste e gera o modelo 10s (ffmpeg embutido).
4. Encerra o servidor de teste pela própria rota /api/sair.
5. Desinstala silencioso e confirma: programa some, dados de teste
   (projeto + chave fictícia) sobrevivem.
Nunca usa force-kill. Imprime PASSO a PASSO com OK/FALHA.
"""
import json
import os
import shutil
import subprocess
import time
import urllib.request

B = r"A:\SeuJeito-build"
INSTALADOR = os.path.join(B, "Seu-Jeito-Instalador.exe")
DEST = os.path.join(B, "teste-instalado")
DADOS = os.path.join(B, "teste-dados")
PORTA = 18765
URL = "http://127.0.0.1:%d" % PORTA
resultados = []


def ok(nome, cond, detalhe=""):
    resultados.append(cond)
    print("%s %s %s" % ("OK  " if cond else "FALHA", nome, detalhe))
    return cond


def http(caminho, dados=None, timeout=30):
    req = urllib.request.Request(
        URL + caminho,
        data=json.dumps(dados).encode() if dados is not None else None,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


# limpa restos de teste anterior (só as pastas de teste)
for p in (DEST, DADOS):
    if os.path.isdir(p):
        shutil.rmtree(p, ignore_errors=True)

print("instalador:", os.path.getsize(INSTALADOR) // 1048576, "MB")
r = subprocess.run([INSTALADOR, "/VERYSILENT", "/SUPPRESSMSGBOXES",
                    "/NORESTART", "/CURRENTUSER", "/TASKS=",
                    "/DIR=" + DEST], timeout=600)
ok("instalação silenciosa", r.returncode == 0, "código %d" % r.returncode)
for esperado in ("SeuJeito.exe", r"app\painel.py", r"app\painel.html",
                 r"python\python.exe", r"python\pythonw.exe",
                 r"ferramentas\ffmpeg.exe", r"ferramentas\ffprobe.exe",
                 r"LICENCAS\ffmpeg-LICENSE.txt", r"LICENCAS\ffmpeg-LEIA-ME.txt",
                 "LEIA-ME.txt", "AVISO-WINDOWS.txt", "unins000.exe"):
    ok("instalou " + esperado, os.path.isfile(os.path.join(DEST, esperado)))
# licenças completas: ffmpeg GPL + oferta de fonte, Python, Pillow, NumPy
lic = os.listdir(os.path.join(DEST, "LICENCAS")) \
    if os.path.isdir(os.path.join(DEST, "LICENCAS")) else []
print("LICENCAS:", sorted(lic))
for trecho in ("ffmpeg", "python", "pillow", "numpy"):
    ok("licença de " + trecho, any(trecho in a.lower() for a in lic))
leia = open(os.path.join(DEST, "LEIA-ME.txt"), encoding="utf-8",
            errors="ignore").read() if os.path.isfile(
                os.path.join(DEST, "LEIA-ME.txt")) else ""
ok("LEIA-ME explica o SmartScreen passo a passo",
   "O Windows protegeu seu PC" in leia and "Mais informações" in leia
   and "Executar assim mesmo" in leia and "assinatura" in leia)
ok("LEIA-ME explica navegador/fontes sem bloquear",
   "PRIMEIRA ABERTURA" in leia and "NÃO bloqueia" in leia)
menu = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows",
                    "Start Menu", "Programs", "Seu Jeito", "Seu Jeito.lnk")
ok("atalho no menu Iniciar", os.path.isfile(menu))

# dados de teste do "usuário" criados antes de abrir (devem sobreviver)
os.makedirs(os.path.join(DADOS, "projetos"), exist_ok=True)
os.makedirs(os.path.join(DADOS, "fotos"), exist_ok=True)
with open(os.path.join(DADOS, "projetos", "meu-projeto-teste.json"), "w") as f:
    f.write('{"teste": true}')
with open(os.path.join(DADOS, "chaves.json"), "w") as f:
    json.dump({"gemini": "chave-ficticia-de-teste"}, f)

env = dict(os.environ)
env["PATH"] = os.path.join(DEST, "ferramentas") + ";" + env["PATH"]
env["SEUJEITO_DADOS"] = DADOS
env["SEUJEITO_PORTA"] = str(PORTA)
py = os.path.join(DEST, "python", "python.exe")
r = subprocess.run([py, "-c",
                    "import sys,shutil,PIL,numpy;"
                    "print(sys.executable);print(shutil.which('ffmpeg'));"
                    "print('Pillow',PIL.__version__,'NumPy',numpy.__version__)"],
                   capture_output=True, text=True, env=env, timeout=120)
print(r.stdout.strip())
ok("Python embutido + Pillow/NumPy + ffmpeg embutido no PATH",
   DEST in r.stdout and "Pillow" in r.stdout)

# 4 fotos de teste com o Pillow embutido
subprocess.run([py, "-c",
                "from PIL import Image;"
                "[Image.new('RGB',(900,1200),c).save(r'%s\\fotos\\teste%%d.jpg'%%i)"
                " for i,c in enumerate([(200,80,80),(80,160,80),(80,80,200),(200,170,60)],1)]"
                % DADOS], check=True, env=env, timeout=120)

log = open(os.path.join(B, "teste-servidor.log"), "w")
proc = subprocess.Popen([py, os.path.join(DEST, "app", "painel.py")],
                        cwd=os.path.join(DEST, "app"), env=env,
                        stdout=log, stderr=log,
                        creationflags=0x08000000)  # CREATE_NO_WINDOW
try:
    tela = ""
    for _ in range(60):
        try:
            tela = http("/", timeout=5)
            break
        except Exception:
            time.sleep(0.5)
    ok("tela responde (headless)", "Seu Jeito" in tela,
       "%d caracteres" % len(tela))
    if "Seu Jeito" not in tela:
        log.flush()
        print(open(os.path.join(B, "teste-servidor.log"),
                   encoding="utf-8", errors="ignore").read()[-1500:])
        raise SystemExit("servidor de teste nao subiu; desinstalar a mao")
    chaves = json.loads(http("/api/chaves"))
    print("estado das chaves:", chaves)
    resp = json.loads(http("/api/modelo-produto10s",
                           {"fotos": ["teste1.jpg", "teste2.jpg",
                                      "teste3.jpg", "teste4.jpg"],
                            "nome_base": "teste-instalador"}, timeout=300))
    print("modelo 10s:", resp)
    clipes = resp.get("clipes") or []
    ok("modelo 10s gerou os clipes", len(clipes) == 4)
    for c in clipes:
        arq = os.path.join(DADOS, "clipes", c["nome"])
        ok("clipe existe " + c["nome"], os.path.isfile(arq) and os.path.getsize(arq) > 10000)
    if clipes:
        arq = os.path.join(DADOS, "clipes", clipes[0]["nome"])
        r = subprocess.run([os.path.join(DEST, "ferramentas", "ffprobe.exe"),
                            "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", arq],
                           capture_output=True, text=True, timeout=60)
        print("duração do 1º clipe (ffprobe embutido):", r.stdout.strip(), "s")
        ok("duração ~2,8s por clipe", 2.0 < float(r.stdout.strip() or 0) < 3.6)
finally:
    try:
        http("/api/sair", timeout=5)
    except Exception:
        pass
    try:
        proc.wait(timeout=20)
        ok("servidor de teste encerrou sozinho (/api/sair)", True)
    except Exception:
        ok("servidor de teste encerrou sozinho (/api/sair)", False,
           "NÃO forcei fechamento; conferir manualmente")

unins = os.path.join(DEST, "unins000.exe")
r = subprocess.run([unins, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"],
                   timeout=600)
ok("desinstalação silenciosa", r.returncode == 0, "código %d" % r.returncode)
time.sleep(2)
ok("programa removido", not os.path.isfile(os.path.join(DEST, "SeuJeito.exe")))
ok("atalho do menu Iniciar removido", not os.path.isfile(menu))
ok("projeto do usuário sobreviveu",
   os.path.isfile(os.path.join(DADOS, "projetos", "meu-projeto-teste.json")))
ok("chave do usuário sobreviveu",
   os.path.isfile(os.path.join(DADOS, "chaves.json")))
ok("clipes gerados sobreviveram",
   os.path.isdir(os.path.join(DADOS, "clipes")) and
   len(os.listdir(os.path.join(DADOS, "clipes"))) >= 4)
print("RESULTADO:", "TUDO OK" if all(resultados) else "HOUVE FALHA — ver acima")
