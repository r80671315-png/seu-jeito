"""Monta o pacote do Seu Jeito (ajuste os caminhos de build no seu PC).

Pré-requisitos já baixados em A:\\SeuJeito-build\\downloads:
python-embed.zip (python.org), ffmpeg-essentials.zip (gyan.dev),
rodas/*.whl (Pillow/NumPy do PyPI) e a cópia do código em pacote\\app.
Não toca a instalação viva. Imprime tamanhos e a varredura de segredos.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import zipfile

B = r"A:\SeuJeito-build"
DL = os.path.join(B, "downloads")
PAC = os.path.join(B, "pacote")
APP = os.path.join(PAC, "app")
PY = os.path.join(PAC, "python")
FER = os.path.join(PAC, "ferramentas")
LIC = os.path.join(PAC, "LICENCAS")


def tamanho(pasta):
    total = 0
    for raiz, _, arqs in os.walk(pasta):
        for a in arqs:
            total += os.path.getsize(os.path.join(raiz, a))
    return total


# --- Python embutido + rodas -------------------------------------------
if os.path.isdir(PY):
    shutil.rmtree(PY)
os.makedirs(PY)
with zipfile.ZipFile(os.path.join(DL, "python-embed.zip")) as z:
    z.extractall(PY)
site = os.path.join(PY, "Lib", "site-packages")
os.makedirs(site)
for roda in sorted(glob.glob(os.path.join(DL, "rodas", "*.whl"))):
    print("roda:", os.path.basename(roda))
    with zipfile.ZipFile(roda) as z:
        z.extractall(site)
# liga site-packages no interpretador embutido
pth = glob.glob(os.path.join(PY, "python*._pth"))[0]
with open(pth, encoding="utf-8") as f:
    linhas = [l.rstrip("\n") for l in f]
linhas = [l for l in linhas if l.strip() not in ("#import site", "import site")]
# ..\\app: o Python embutido nao poe a pasta do script no caminho;
# sem isto, "import acabamento" falha ao abrir o painel.py
linhas += ["Lib\\site-packages", "..\\app", "import site"]
with open(pth, "w", encoding="utf-8") as f:
    f.write("\n".join(linhas) + "\n")
print("python embutido:", tamanho(PY) // 1048576, "MB")

# --- ffmpeg/ffprobe (build GPL do gyan.dev; licenças junto) -------------
if os.path.isdir(FER):
    shutil.rmtree(FER)
os.makedirs(FER)
os.makedirs(LIC, exist_ok=True)
with zipfile.ZipFile(os.path.join(DL, "ffmpeg-essentials.zip")) as z:
    for nome in z.namelist():
        base = os.path.basename(nome)
        if base in ("ffmpeg.exe", "ffprobe.exe"):
            with z.open(nome) as src, open(os.path.join(FER, base), "wb") as dst:
                shutil.copyfileobj(src, dst)
            print("ferramenta:", base, os.path.getsize(os.path.join(FER, base)) // 1048576, "MB")
        elif base.upper().startswith("LICENSE"):
            with z.open(nome) as src, open(os.path.join(LIC, "ffmpeg-LICENSE.txt"), "wb") as dst:
                shutil.copyfileobj(src, dst)
            print("licença do ffmpeg copiada do próprio pacote:", nome)

r = subprocess.run([os.path.join(FER, "ffmpeg.exe"), "-version"],
                   capture_output=True, text=True)
versao = (r.stdout or "").splitlines()[:2]
print("\n".join(versao))
tem_x264 = "libx264" in (r.stdout or "")
print("libx264 presente:", tem_x264)

with open(os.path.join(LIC, "ffmpeg-LEIA-ME.txt"), "w", encoding="utf-8") as f:
    f.write(
        "ffmpeg e ffprobe embutidos no Seu Jeito\n"
        "======================================\n\n"
        "Versão incluída:\n" + "\n".join(versao) + "\n\n"
        "De onde veio: build oficial indicada pela página de downloads do\n"
        "FFmpeg (ffmpeg.org/download.html -> Windows builds by gyan.dev),\n"
        "arquivo ffmpeg-release-essentials.zip de https://www.gyan.dev/ffmpeg/builds/\n\n"
        "Licença: este build é GPL (foi compilado com --enable-gpl e inclui\n"
        "libx264/libx265, que a exportação do Seu Jeito usa). O texto\n"
        "completo da licença está em ffmpeg-LICENSE.txt, nesta pasta.\n"
        "O Seu Jeito apenas chama ffmpeg/ffprobe como programas separados;\n"
        "o código do Seu Jeito continua sob a licença MIT dele.\n\n"
        "Código-fonte correspondente (oferta escrita):\n"
        "- FFmpeg: https://ffmpeg.org/releases/ e https://git.ffmpeg.org/ffmpeg.git\n"
        "  (a versão exata está na primeira linha acima)\n"
        "- x264: https://code.videolan.org/videolan/x264\n"
        "- x265: https://bitbucket.org/multicoreware/x265_git\n"
        "- Demais bibliotecas do build: listadas na linha 'configuration:'\n"
        "  de `ffmpeg -version`; cada uma mantém a própria licença.\n"
        "Se algum link sair do ar, peça o código-fonte a quem te passou\n"
        "este instalador: a oferta vale por 3 anos a partir da distribuição.\n"
    )

# --- licenças do Python/Pillow/NumPy (dos próprios pacotes) -------------
for padrao, destino in [
    (os.path.join(PY, "LICENSE.txt"), "python-LICENSE.txt"),
]:
    if os.path.isfile(padrao):
        shutil.copy2(padrao, os.path.join(LIC, destino))
for dist in glob.glob(os.path.join(site, "*.dist-info")):
    nome = os.path.basename(dist).split("-")[0]
    for cand in glob.glob(os.path.join(dist, "licenses", "*")) + \
            glob.glob(os.path.join(dist, "LICENSE*")) + \
            glob.glob(os.path.join(dist, "COPYING*")):
        if os.path.isfile(cand):
            shutil.copy2(cand, os.path.join(LIC, "%s-%s" % (nome, os.path.basename(cand))))
print("licenças:", sorted(os.listdir(LIC)))

# --- varredura de segredos no código do pacote --------------------------
print("--- varredura de segredos (app) ---")
suspeitos = []
padroes = [
    (r"(?i)(api[_-]?key|secret|token|senha|password)\s*[:=]\s*['\"][^'\"]{8,}['\"]", "chave/segredo atribuído"),
    (r"sk-[A-Za-z0-9]{20,}", "formato sk-"),
    (r"AIza[0-9A-Za-z\-_]{20,}", "formato chave Google"),
    (r"C:\\\\Users\\\\(?!Public)[A-Za-z]", "caminho pessoal C:\\Users"),
    (r"(?i)chaves\.json", "referência a chaves.json (esperado: só o nome, sem conteúdo)"),
]
for raiz, _, arqs in os.walk(APP):
    for a in arqs:
        p = os.path.join(raiz, a)
        try:
            texto = open(p, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        for padrao, rotulo in padroes:
            for m in re.finditer(padrao, texto):
                linha = texto[:m.start()].count("\n") + 1
                trecho = m.group(0)
                # nunca imprime o valor: só arquivo, linha e tipo
                suspeitos.append("%s:%d %s (%d caracteres)" % (a, linha, rotulo, len(trecho)))
for s in suspeitos:
    print(" ", s)
proibidos = [a for a in os.listdir(APP)
             if a.lower() in ("chaves.json", "config.json", "creditos-base.json")]
print("arquivos pessoais no pacote:", proibidos or "nenhum")
print("pacote total:", tamanho(PAC) // 1048576, "MB")
