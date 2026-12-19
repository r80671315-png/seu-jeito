"""Melhorias 80 (2026-12-19): importar fotos por link, modelo de produto
10s, musicas seguras geradas no Painel e melhorar foto na importacao.

Roda so no PC do Rafael, com a biblioteca padrao + Pillow/ffmpeg que o
Painel ja usa. Nao burla verificacao/CAPTCHA de nenhum site: se o site
barrar, devolve mensagem clara e o caminho alternativo.
"""
import html as _html
import ipaddress
import json
import math
import os
import re
import secrets
import shutil
import socket
import subprocess
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

AUDIO_EXT = (".mp3", ".m4a", ".wav")
TOKENS = {}  # token -> {pasta, fotos, titulo, preco, url, quando}
UA = "PainelVideos/1.0 (importacao de foto pelo link colado pelo usuario)"


def _sem_janela(P):
    return P.SEM_JANELA if os.name == "nt" else 0


def slug(texto, padrao="produto"):
    t = unicodedata.normalize("NFKD", str(texto or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:48].strip("-")
    return t or padrao


# ---------------- musicas seguras (geradas aqui, sem terceiros) ----------------
FAIXAS = [
    # nome, rotulo, acordes (frequencias Hz), estilo
    ("segura-01-ambiente-calmo.mp3", "Ambiente calmo",
     [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63],
      [196.0, 246.94, 293.66], [164.81, 196.0, 246.94]], "pad"),
    ("segura-02-manha-leve.mp3", "Manhã leve",
     [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63],
      [174.61, 220.0, 349.23], [196.0, 246.94, 392.0]], "arpejo"),
    ("segura-03-tarde-tranquila.mp3", "Tarde tranquila",
     [[174.61, 220.0, 261.63], [146.83, 174.61, 220.0],
      [130.81, 164.81, 196.0], [146.83, 196.0, 246.94]], "pad"),
    ("segura-04-noite-serena.mp3", "Noite serena",
     [[146.83, 174.61, 220.0], [130.81, 164.81, 196.0],
      [116.54, 146.83, 174.61], [110.0, 164.81, 220.0]], "arpejo"),
    ("segura-05-brisa-suave.mp3", "Brisa suave",
     [[196.0, 246.94, 293.66], [164.81, 196.0, 261.63],
      [174.61, 220.0, 293.66], [196.0, 293.66, 392.0]], "pad"),
    # lote 95: mais variacoes por clima, geradas aqui (senoides, sem sample)
    ("segura-06-ninar-suave.mp3", "Ninar suave (bebê)",
     [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63],
      [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]], "ninar"),
    ("segura-07-respiro-da-manha.mp3", "Respiro da manhã",
     [[293.66, 369.99, 440.0], [246.94, 293.66, 369.99],
      [220.0, 277.18, 329.63], [246.94, 329.63, 392.0]], "sino"),
    ("segura-08-jardim-calmo.mp3", "Jardim calmo",
     [[196.0, 261.63, 329.63], [164.81, 220.0, 261.63],
      [146.83, 196.0, 246.94], [174.61, 233.08, 293.66]], "pad"),
    ("segura-09-alegria-leve.mp3", "Alegria leve",
     [[261.63, 329.63, 392.0], [293.66, 369.99, 440.0],
      [329.63, 415.30, 493.88], [392.0, 493.88, 587.33]], "dedilhado"),
    ("segura-10-passo-alegre.mp3", "Passo alegre",
     [[220.0, 277.18, 329.63], [246.94, 311.13, 369.99],
      [261.63, 329.63, 392.0], [293.66, 369.99, 440.0]], "pulso"),
    ("segura-11-sol-da-tarde.mp3", "Sol da tarde",
     [[329.63, 392.0, 493.88], [293.66, 369.99, 440.0],
      [261.63, 329.63, 415.30], [293.66, 392.0, 493.88]], "arpejo"),
    ("segura-12-confianca-serena.mp3", "Confiança serena",
     [[174.61, 220.0, 329.63], [146.83, 220.0, 293.66],
      [130.81, 196.0, 261.63], [164.81, 246.94, 329.63]], "pad"),
    ("segura-13-compra-com-calma.mp3", "Compra com calma",
     [[220.0, 261.63, 392.0], [196.0, 246.94, 349.23],
      [174.61, 220.0, 329.63], [196.0, 293.66, 392.0]], "sino"),
    ("segura-14-pet-feliz.mp3", "Pet feliz",
     [[293.66, 369.99, 440.0], [329.63, 415.30, 493.88],
      [349.23, 440.0, 523.25], [392.0, 493.88, 587.33]], "dedilhado"),
    ("segura-15-passeio-com-pet.mp3", "Passeio com o pet",
     [[246.94, 311.13, 369.99], [261.63, 329.63, 392.0],
      [293.66, 349.23, 440.0], [329.63, 392.0, 493.88]], "pulso"),
    ("segura-16-casa-aconchego.mp3", "Casa aconchego",
     [[196.0, 246.94, 329.63], [174.61, 220.0, 293.66],
      [164.81, 196.0, 261.63], [146.83, 220.0, 293.66]], "pad"),
    ("segura-17-oferta-sem-pressa.mp3", "Oferta sem pressa",
     [[261.63, 329.63, 440.0], [246.94, 311.13, 392.0],
      [220.0, 277.18, 369.99], [261.63, 349.23, 440.0]], "pulso"),
    ("segura-18-voo-suave.mp3", "Voo suave (drone)",
     [[329.63, 415.30, 523.25], [293.66, 369.99, 493.88],
      [261.63, 329.63, 440.0], [293.66, 415.30, 587.33]], "ninar"),
]
# clima de cada faixa (para buscar na Biblioteca -> Sons)
CLIMAS_FAIXAS = {
    "segura-01-ambiente-calmo.mp3": "calma", "segura-02-manha-leve.mp3": "calma",
    "segura-03-tarde-tranquila.mp3": "calma", "segura-04-noite-serena.mp3": "calma",
    "segura-05-brisa-suave.mp3": "calma", "segura-06-ninar-suave.mp3": "calma",
    "segura-07-respiro-da-manha.mp3": "calma", "segura-08-jardim-calmo.mp3": "calma",
    "segura-09-alegria-leve.mp3": "alegre", "segura-10-passo-alegre.mp3": "alegre",
    "segura-11-sol-da-tarde.mp3": "alegre",
    "segura-12-confianca-serena.mp3": "confiança",
    "segura-13-compra-com-calma.mp3": "confiança",
    "segura-14-pet-feliz.mp3": "pet", "segura-15-passeio-com-pet.mp3": "pet",
    "segura-16-casa-aconchego.mp3": "casa",
    "segura-17-oferta-sem-pressa.mp3": "oferta",
    "segura-18-voo-suave.mp3": "drone",
}
DUR_FAIXA = 32.0


def _sintetizar(acordes, estilo, destino_wav):
    """Gera a faixa com senoides (acordes calmos). Nenhum sample de terceiros:
    e matematica pura, entao nao ha direito de ninguem sobre o resultado."""
    import array
    import wave
    sr = 22050
    total = int(sr * DUR_FAIXA)
    buf = array.array("f", bytes(4 * total))
    por_acorde = DUR_FAIXA / len(acordes)
    for i, acorde in enumerate(acordes):
        ini = i * por_acorde
        # baixo suave na fundamental
        notas = [(acorde[0] / 2, 0.16, ini, por_acorde + 1.0)]
        if estilo == "pad":
            for f in acorde:
                notas.append((f, 0.10, ini, por_acorde + 1.0))
                notas.append((f * 2, 0.03, ini, por_acorde + 1.0))
        elif estilo == "ninar":  # balanco lento: pad + pingos espacados
            for f in acorde:
                notas.append((f, 0.08, ini, por_acorde + 1.0))
            for k, idx in enumerate([0, 2, 1, 2]):
                notas.append((acorde[idx] * 2, 0.10, ini + k * 2.0, 2.8))
        elif estilo == "sino":  # sininhos suaves que apagam devagar
            for f in acorde:
                notas.append((f, 0.04, ini, por_acorde + 1.0))
            for k, idx in enumerate([2, 1, 0, 1, 2, 0]):
                notas.append((acorde[idx] * 2, 0.12, ini + k * 1.3, 3.0))
        elif estilo == "dedilhado":  # dedilhado alegre, notas curtas
            for f in acorde:
                notas.append((f, 0.04, ini, por_acorde + 1.0))
            ordem = [0, 1, 2, 1, 2, 0, 1, 2, 1, 0, 2, 1, 0, 1, 2, 1]
            for k, idx in enumerate(ordem):
                notas.append((acorde[idx] * 2, 0.11, ini + k * 0.5, 1.4))
        elif estilo == "pulso":  # pulso macio no baixo + pad leve
            for f in acorde:
                notas.append((f, 0.07, ini, por_acorde + 1.0))
            for k in range(10):
                notas.append((acorde[0] / 2, 0.14, ini + k * 0.8, 0.55))
                if k % 2 == 0:
                    notas.append((acorde[2] * 2, 0.06, ini + k * 0.8, 1.2))
        else:  # arpejo: notas pingadas devagar, uma a cada 0,8 s
            ordem = [0, 1, 2, 1, 0, 2, 1, 2, 0, 1]
            for k, idx in enumerate(ordem):
                notas.append((acorde[idx] * 2, 0.13, ini + k * 0.8, 2.2))
                notas.append((acorde[idx], 0.05, ini, por_acorde + 1.0))
        for freq, ganho, t0, dur in notas:
            a = max(0, int(t0 * sr))
            b = min(total, int((t0 + dur) * sr))
            ataque = 1.2 if estilo in ("pad", "ninar") else 0.02
            for n in range(a, b):
                t = n / sr - t0
                env = min(1.0, t / ataque) * min(1.0, max(0.0, (dur - t) / 1.6))
                if estilo == "arpejo" and ganho > 0.1:
                    env = math.exp(-t * 1.8)
                elif estilo == "sino" and ganho > 0.1:
                    env = math.exp(-t * 1.1)
                elif estilo == "dedilhado" and ganho > 0.1:
                    env = math.exp(-t * 3.0)
                elif estilo == "ninar" and ganho > 0.09:
                    env = math.exp(-t * 0.9)
                elif estilo == "pulso" and dur < 1.0:
                    env = math.exp(-t * 5.0)
                trem = 1.0 + 0.12 * math.sin(2 * math.pi * 0.13 * (n / sr))
                buf[n] += ganho * env * trem * (
                    math.sin(2 * math.pi * freq * t)
                    + 0.25 * math.sin(4 * math.pi * freq * t))
    # fade geral de entrada/saida + teto suave
    fade = int(1.5 * sr)
    pcm = array.array("h", bytes(2 * total))
    for n in range(total):
        g = min(1.0, n / fade, (total - n) / fade)
        v = math.tanh(buf[n] * g * 1.4)
        pcm[n] = int(max(-1.0, min(1.0, v)) * 30000)
    with wave.open(destino_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def gerar_musicas_seguras(P):
    """Cria as faixas ambientes na pasta propria (so as que faltam)."""
    ff = shutil.which("ffmpeg")
    if not ff:
        raise ValueError("ffmpeg não encontrado neste PC")
    os.makedirs(P.SEGURAS, exist_ok=True)
    feitas = []
    for nome, _rotulo, acordes, estilo in FAIXAS:
        destino = os.path.join(P.SEGURAS, nome)
        if os.path.isfile(destino) and os.path.getsize(destino) > 10000:
            continue
        wav = destino + ".wav"
        _sintetizar(acordes, estilo, wav)
        r = subprocess.run(
            [ff, "-y", "-i", wav, "-af",
             "loudnorm=I=-21:TP=-2.5:LRA=7,aresample=44100",
             "-ac", "2", "-codec:a", "libmp3lame", "-b:a", "128k", destino],
            capture_output=True, stdin=subprocess.DEVNULL, timeout=300,
            creationflags=_sem_janela(P))
        try:
            os.remove(wav)
        except OSError:
            pass
        if r.returncode != 0 or not os.path.isfile(destino):
            raise ValueError("não consegui gerar a faixa " + nome)
        feitas.append(nome)
    return {"geradas": feitas, "faixas": listar_musicas_seguras(P)}


def _nomes_audio(pasta):
    try:
        return sorted(n for n in os.listdir(pasta)
                      if n.lower().endswith(AUDIO_EXT)
                      and os.path.isfile(os.path.join(pasta, n)))
    except OSError:
        return []


def listar_musicas(P):
    """Todos os audios escolhiveis: pasta de musicas + pasta das seguras."""
    return sorted(set(_nomes_audio(P.MUSICAS)) | set(_nomes_audio(P.SEGURAS)),
                  key=str.lower)


def listar_musicas_seguras(P):
    rotulos = {nome: rotulo for nome, rotulo, _a, _e in FAIXAS}
    presentes = _nomes_audio(P.SEGURAS)
    seguras = [{"nome": n, "rotulo": rotulos.get(n, os.path.splitext(n)[0]),
                "clima": CLIMAS_FAIXAS.get(n, "calma"),
                "origem": "gerada",
                "origem_texto": "gerada no Painel, sem direitos de terceiros"}
               for n in presentes]
    faltam = [{"nome": nome, "rotulo": rotulo,
               "clima": CLIMAS_FAIXAS.get(nome, "calma")}
              for nome, rotulo, _a, _e in FAIXAS if nome not in presentes]
    suas = [{"nome": n, "rotulo": os.path.splitext(n)[0], "origem": "sua",
             "origem_texto": "da sua pasta de músicas (origem sua)"}
            for n in _nomes_audio(P.MUSICAS)]
    return {"seguras": seguras, "suas": suas, "faltam": faltam,
            "total_esperadas": len(FAIXAS),
            "pasta_seguras": os.path.basename(P.SEGURAS)}


def achar_audio(P, nome):
    nome = os.path.basename(str(nome or ""))
    if not nome.lower().endswith(AUDIO_EXT):
        return ""
    for pasta in (P.MUSICAS, P.SEGURAS):
        caminho = os.path.join(pasta, nome)
        if os.path.isfile(caminho):
            return caminho
    return ""


# ---------------- importar fotos por link ----------------
class _Bloqueio(Exception):
    pass


def _url_publica(url):
    u = urllib.parse.urlparse(str(url or "").strip())
    if u.scheme not in ("http", "https") or not u.hostname:
        raise ValueError("cole um link completo, começando com https://")
    host = u.hostname.lower()
    if host in ("localhost",) or host.endswith(".local"):
        raise ValueError("esse link é do próprio computador, não de um anúncio")
    try:
        infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    except OSError:
        raise ValueError("não consegui achar esse site — confira o link e a internet")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_reserved or ip.is_link_local:
            raise ValueError("esse link aponta para rede interna, não para um anúncio")
    return u.geturl()


def _baixar(url, max_bytes, timeout=25):
    """Baixa a URL publica colada, identificando-se como Painel. Se o site
    barrar, levanta _Bloqueio — sem fingir navegador nem passar verificacao."""
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,image/*,*/*;q=0.8",
        "Accept-Language": "pt-BR,pt;q=0.9",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            final = r.geturl()
            tipo = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            dados = r.read(max_bytes + 1)
            status = r.status
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429):
            raise _Bloqueio("o site barrou a leitura automática (código %d)" % e.code)
        raise ValueError("o site respondeu com erro %d" % e.code)
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ValueError("não consegui abrir esse link — confira a internet e tente de novo")
    if len(dados) > max_bytes:
        raise ValueError("a página é grande demais para ler aqui")
    if re.search(r"/verify|captcha|challenge", final, re.I):
        raise _Bloqueio("o site pediu verificação de robô")
    return status, tipo, dados, final


def _limpar_tokens(P):
    agora = time.time()
    for token in [t for t, d in TOKENS.items() if agora - d["quando"] > 3600]:
        shutil.rmtree(TOKENS[token]["pasta"], ignore_errors=True)
        TOKENS.pop(token, None)


def recortar_setas_bordas(im):
    """Tira setinha de carrossel e barra uniforme das bordas, quando da
    para detectar com seguranca. Devolve (imagem, lista do que cortou)."""
    try:
        import numpy as np
    except Exception:
        return im, []
    rgb = im.convert("RGB")
    arr = np.asarray(rgb).astype(float)
    h, w = arr.shape[:2]
    if w < 200 or h < 200:
        return im, []
    lum = arr.mean(axis=2)
    esq = dir_ = cima = baixo = 0
    feitos = []
    # setinha: retangulo escuro encostado na borda, no meio da altura,
    # com o desenho claro da seta dentro
    for lado in ("esq", "dir"):
        faixa = lum[:, :max(4, int(w * 0.055))] if lado == "esq" \
            else lum[:, w - max(4, int(w * 0.055)):]
        meio = faixa[int(h * 0.32):int(h * 0.68)]
        escuro = (meio < 85).mean()
        claro = (meio > 195).mean()
        linhas = (meio < 85).mean(axis=1) > 0.55
        altura_bloco = linhas.mean()
        if escuro > 0.22 and 0.008 < claro < 0.25 and 0.08 < altura_bloco < 0.75:
            corte = int(w * 0.065)
            if lado == "esq":
                esq = max(esq, corte)
            else:
                dir_ = max(dir_, corte)
            feitos.append("setinha do carrossel (%s)" % ("esquerda" if lado == "esq" else "direita"))
    # barra uniforme (preta/branca) colada na borda
    def barra(linhas_arr):
        n = 0
        for linha in linhas_arr:
            if linha.std() < 9 and (linha.mean() < 28 or linha.mean() > 242):
                n += 1
            else:
                break
        return n
    limite_y, limite_x = int(h * 0.10), int(w * 0.10)
    cima = max(cima, min(barra(lum[:limite_y]), limite_y))
    baixo = max(baixo, min(barra(lum[::-1][:limite_y]), limite_y))
    esq = max(esq, min(barra(lum.T[:limite_x]), limite_x))
    dir_ = max(dir_, min(barra(lum.T[::-1][:limite_x]), limite_x))
    if cima or baixo:
        feitos.append("barra da borda (cima/baixo)")
    if (esq or dir_) and not any("setinha" in f for f in feitos):
        feitos.append("barra da borda (lados)")
    if not (esq or dir_ or cima or baixo):
        return im, []
    if w - esq - dir_ < w * 0.7 or h - cima - baixo < h * 0.7:
        return im, []  # cortaria demais: melhor nao mexer
    return rgb.crop((esq, cima, w - dir_, h - baixo)), feitos


def importar_link_baixar(P, d):
    """Salva as fotos escolhidas tratando com ffmpeg antes de usar.
    Original preservado em fotos/originais; tratada entra na pasta de fotos
    na ordem escolhida, pronta para o modelo 10s."""
    from PIL import Image
    token = str(d.get("token") or "")
    info = TOKENS.get(token)
    if not info:
        raise ValueError("essa prévia venceu — busque as fotos de novo pelo link")
    ids = [os.path.basename(str(i)) for i in (d.get("ids") or [])][:12]
    if not ids:
        raise ValueError("marque pelo menos uma foto para importar")
    por_id = {f["id"]: f for f in info.get("fotos", [])}
    base = slug(d.get("nome_base") or info.get("titulo"), "produto")
    recortar = bool(d.get("recortar", True))
    melhorar = bool(d.get("melhorar"))
    ampliar = bool(d.get("ampliar"))
    pasta_fotos = P.PASTAS["fotos"]
    pasta_orig = os.path.join(pasta_fotos, "originais")
    os.makedirs(pasta_orig, exist_ok=True)
    salvas, erros = [], []
    for i, nome_id in enumerate(ids, 1):
        meta = por_id.get(nome_id, {})
        raw_nome = meta.get("raw")
        origem = (os.path.join(info["pasta"], "originais", raw_nome)
                  if raw_nome else os.path.join(info["pasta"], nome_id))
        if not os.path.isfile(origem):
            erros.append({"foto": i, "erro": "prévia não encontrada"})
            continue
        try:
            nome_orig = P.nome_livre(pasta_orig, "%s-%d-original%s" %
                                     (base, i, os.path.splitext(origem)[1] or ".jpg"))
            caminho_orig = os.path.join(pasta_orig, nome_orig)
            shutil.copy2(origem, caminho_orig)
            tratada = tratar_foto_ffmpeg(
                P, caminho_orig,
                os.path.join(pasta_fotos, "%s-%d-tmp" % (base, i)),
                recortar=recortar)
            nome = P.nome_livre(pasta_fotos, "%s-%d%s" %
                                (base, i, os.path.splitext(tratada["nome"])[1]))
            destino = os.path.join(pasta_fotos, nome)
            os.replace(tratada["destino"], destino)
            item = {"nome": nome, "url": "/fotos/" + nome,
                    "original": "originais/" + nome_orig,
                    "tratamentos": tratada["tratamentos"],
                    "recortou": tratada["recortou"],
                    "w": tratada["w"], "h": tratada["h"]}
            if melhorar:
                with Image.open(destino) as im:
                    melhor = P._melhorar_pil(im.convert("RGB"), False, ampliar)
                nome_m = P.nome_livre(pasta_fotos, "%s-%d-melhorada.jpg" % (base, i))
                melhor.save(os.path.join(pasta_fotos, nome_m), quality=93)
                item.update({"melhorada": nome_m, "url_melhorada": "/fotos/" + nome_m})
            salvas.append(item)
        except Exception as e:
            erros.append({"foto": i, "erro": str(e)[-180:]})
    if not salvas:
        raise ValueError("não consegui salvar essas fotos")
    return {"fotos": salvas, "erros": erros, "titulo": info.get("titulo", ""),
            "preco": info.get("preco", ""), "link": info.get("url", "")}


# ---------------- lote 81: link direto + tratamento ffmpeg ----------------
def _caixa_recorte(im):
    """Mesma deteccao de recortar_setas_bordas, devolvendo a caixa."""
    try:
        import numpy as np
    except Exception:
        return None, []
    rgb = im.convert("RGB")
    arr = np.asarray(rgb).astype(float)
    h, w = arr.shape[:2]
    if w < 200 or h < 200:
        return None, []
    lum = arr.mean(axis=2)
    esq = dir_ = cima = baixo = 0
    feitos = []
    for lado in ("esq", "dir"):
        faixa = lum[:, :max(4, int(w * 0.055))] if lado == "esq" \
            else lum[:, w - max(4, int(w * 0.055)):]
        meio = faixa[int(h * 0.32):int(h * 0.68)]
        escuro = (meio < 85).mean(); claro = (meio > 195).mean()
        linhas = (meio < 85).mean(axis=1) > 0.55
        if escuro > 0.22 and 0.008 < claro < 0.25 and 0.08 < linhas.mean() < 0.75:
            corte = int(w * 0.065)
            if lado == "esq": esq = max(esq, corte)
            else: dir_ = max(dir_, corte)
            feitos.append("setinha do carrossel (%s)" % ("esquerda" if lado == "esq" else "direita"))
    def barra(a):
        n = 0
        for linha in a:
            if linha.std() < 9 and (linha.mean() < 28 or linha.mean() > 242): n += 1
            else: break
        return n
    ly, lx = int(h * 0.10), int(w * 0.10)
    cima = max(cima, min(barra(lum[:ly]), ly))
    baixo = max(baixo, min(barra(lum[::-1][:ly]), ly))
    esq = max(esq, min(barra(lum.T[:lx]), lx))
    dir_ = max(dir_, min(barra(lum.T[::-1][:lx]), lx))
    if cima or baixo: feitos.append("barra da borda (cima/baixo)")
    if (esq or dir_) and not any("setinha" in f for f in feitos):
        feitos.append("barra da borda (lados)")
    if not (esq or dir_ or cima or baixo): return None, []
    if w - esq - dir_ < w * 0.7 or h - cima - baixo < h * 0.7: return None, []
    return (esq, cima, w - dir_, h - baixo), feitos


def tratar_foto_ffmpeg(P, origem, destino_base, recortar=True, max_lado=2048):
    """Trata a foto com ffmpeg antes de usar: orientacao EXIF (autorotate),
    recorte de setinha/borda detectavel, teto de tamanho, formato normal
    (PNG se tiver transparencia, senao JPG) e sem metadados.
    destino_base sem extensao. Devolve dict com destino/nome/w/h/tratamentos."""
    from PIL import Image, ImageOps
    ff = shutil.which("ffmpeg")
    if not ff:
        raise ValueError("ffmpeg não encontrado neste PC")
    im = Image.open(origem); im.load()
    orient = (im.getexif() or {}).get(274, 1)
    im_t = ImageOps.exif_transpose(im)
    tem_alfa = im_t.mode in ("RGBA", "LA") or (im_t.mode == "P" and "transparency" in im_t.info)
    if tem_alfa:
        alfa = im_t.convert("RGBA").getchannel("A")
        tem_alfa = alfa.getextrema()[0] < 250
    caixa, cortes = _caixa_recorte(im_t) if recortar else (None, [])
    filtros = []
    trat = []
    if orient not in (None, 1):
        trat.append("orientação corrigida")
    if caixa:
        x0, y0, x1, y1 = caixa
        filtros.append("crop=%d:%d:%d:%d" % (x1 - x0, y1 - y0, x0, y0))
        trat.extend(cortes)
    w0, h0 = (caixa[2] - caixa[0], caixa[3] - caixa[1]) if caixa else im_t.size
    if max(w0, h0) > max_lado:
        filtros.append("scale='if(gt(iw,ih),%d,-2)':'if(gt(iw,ih),-2,%d)':flags=lanczos"
                       % (max_lado, max_lado))
        trat.append("tamanho limitado a %dpx" % max_lado)
    ext = ".png" if tem_alfa else ".jpg"
    destino = destino_base + ext
    cmd = [ff, "-y", "-i", origem, "-frames:v", "1", "-map_metadata", "-1"]
    if filtros:
        cmd += ["-vf", ",".join(filtros)]
    if ext == ".jpg":
        cmd += ["-q:v", "2"]
    cmd.append(destino)
    r = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL,
                       timeout=120, creationflags=_sem_janela(P))
    if r.returncode != 0 or not os.path.isfile(destino):
        raise ValueError("ffmpeg não conseguiu tratar essa foto")
    with Image.open(destino) as saida:
        w, h = saida.size
    trat.append("formato " + ("PNG (transparência)" if ext == ".png" else "JPG"))
    trat.append("metadados removidos")
    return {"destino": destino, "nome": os.path.basename(destino),
            "w": w, "h": h, "tratamentos": trat, "recortou": cortes}


def _ext_imagem(formato):
    return {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp",
            "GIF": ".gif", "BMP": ".bmp", "TIFF": ".tif"}.get(formato, ".img")



def _url_foto_grande(url):
    """Tira marcadores de miniatura do endereco (Shopee/CDN): a mesma foto,
    na versao grande. Nao inventa endereco novo, so remove o redimensionador."""
    u = str(url or "")
    u = re.sub(r"@[^/?#]*?(?=\.(?:jpg|jpeg|png|webp)(?:$|\?))", "", u, flags=re.I)
    u = re.sub(r"@[^/?#]*$", "", u)                       # @resize_w164_nl etc.
    u = re.sub(r"(_tn|_thumb|_small)(?=\.|$|\?)", "", u, flags=re.I)
    u = re.sub(r"_\d{2,4}x\d{2,4}(?=\.|$|\?)", "", u)
    u = re.sub(r"([?&])(w|h|width|height|resize|size)=[^&]*&?", r"\1", u)
    u = re.sub(r"[?&]$", "", u)
    return u


def _parece_logo_qr(url, im):
    baixa = str(url or "").lower()
    if re.search(r"logo|qrcode|qr-code|/qr[_./-]|favicon|sprite|avatar|badge", baixa):
        return True
    # QR: quadrado pequeno, quase so preto e branco
    if im.width == im.height and im.width <= 420:
        try:
            cinza = im.convert("L").resize((80, 80))
            px = list(cinza.getdata())
            pb = sum(1 for p in px if p < 40 or p > 215) / len(px)
            if pb > 0.92:
                return True
        except Exception:
            pass
    return False

def importar_links_diretos(P, d):
    """Links diretos de foto colados pelo Rafael (um por linha). Baixa cada
    URL publica, valida imagem, trata previa com ffmpeg e devolve para
    escolher. Erro num link nao trava os outros."""
    from PIL import Image
    import io
    bruto = d.get("links")
    if isinstance(bruto, list):
        linhas = [str(x).strip() for x in bruto]
    else:
        linhas = [x.strip() for x in re.split(r"[\r\n]+", str(bruto or ""))]
    linhas = [x for x in linhas if x][:12]
    if not linhas:
        raise ValueError("cole pelo menos um link direto de foto (um por linha)")
    _limpar_tokens(P)
    token = "%d" % int(time.time() * 1000)
    pasta = os.path.join(P.CONFERENCIA, "link-import", token)
    pasta_raw = os.path.join(pasta, "originais")
    os.makedirs(pasta_raw, exist_ok=True)
    fotos, erros = [], []
    for pos, linha in enumerate(linhas, 1):
        try:
            url = _url_publica(linha)
            grande = _url_foto_grande(url)
            tentativas = [grande] if grande != url else []
            tentativas.append(url)
            ultimo_erro = None
            im = dados = None
            for tentativa in tentativas:  # versao grande primeiro, original de reserva
                try:
                    _s, tipo, dados_try, final = _baixar(
                        _url_publica(tentativa), 15 * 1024 * 1024, timeout=25)
                    _url_publica(final)
                    im_try = Image.open(io.BytesIO(dados_try)); im_try.load()
                    if im is None or im_try.width * im_try.height > im.width * im.height:
                        im, dados = im_try, dados_try
                    if im.width >= 600:
                        break
                except Exception as e:
                    ultimo_erro = e
            if im is None:
                raise ultimo_erro or ValueError("nao consegui baixar a foto")
            if _parece_logo_qr(linha, im):
                raise ValueError("descartada: parece logo ou QR code, nao foto do produto")
            if im.width < 120 or im.height < 120:
                raise ValueError("imagem pequena demais (%dx%d)" % im.size)
            nome_id = "%02d" % (len(fotos) + 1)
            raw = os.path.join(pasta_raw, nome_id + _ext_imagem(im.format))
            with open(raw, "wb") as f:
                f.write(dados)
            previa = tratar_foto_ffmpeg(P, raw, os.path.join(pasta, nome_id),
                                        recortar=bool(d.get("recortar", True)))
            fotos.append({"id": previa["nome"], "raw": os.path.basename(raw),
                          "w": previa["w"], "h": previa["h"],
                          "tratamentos": previa["tratamentos"],
                          "url": "/conferencia/link-import/%s/%s" % (token, previa["nome"])})
        except Exception as e:
            erros.append({"linha": pos, "erro": str(e)[-180:]})
    if not fotos:
        shutil.rmtree(pasta, ignore_errors=True)
        return {"bloqueado": False, "fotos": [], "erros": erros,
                "erro": "nenhum link virou foto",
                "alternativa": ("Confira se copiou o endereço da imagem (botão direito "
                                "na foto > Copiar endereço da imagem), um link por linha.")}
    TOKENS[token] = {"pasta": pasta, "fotos": fotos, "titulo": "",
                     "preco": "", "url": "", "quando": time.time(), "direto": True}
    return {"token": token, "fotos": fotos, "erros": erros,
            "aviso": "Prévia já tratada com ffmpeg. Original de cada foto fica guardado ao importar."}


def tratar_arquivo_importado(P, destino, pasta_fotos):
    """Foto que entrou por arquivo: preserva original em originais/ e
    devolve a versao tratada com ffmpeg como foto principal."""
    base, _ext = os.path.splitext(os.path.basename(destino))
    pasta_orig = os.path.join(pasta_fotos, "originais")
    os.makedirs(pasta_orig, exist_ok=True)
    nome_orig = P.nome_livre(pasta_orig, os.path.basename(destino))
    caminho_orig = os.path.join(pasta_orig, nome_orig)
    shutil.copy2(destino, caminho_orig)
    tratada = tratar_foto_ffmpeg(P, caminho_orig,
                                 os.path.join(pasta_fotos, base + "-tratada-tmp"))
    try:
        os.remove(destino)
    except OSError:
        pass
    nome_final = P.nome_livre(pasta_fotos, base + os.path.splitext(tratada["nome"])[1])
    caminho_final = os.path.join(pasta_fotos, nome_final)
    os.replace(tratada["destino"], caminho_final)
    return {"nome": nome_final, "original": "originais/" + nome_orig,
            "tratamentos": tratada["tratamentos"], "w": tratada["w"], "h": tratada["h"]}

# ---------------- lote 82: coletor de um clique ----------------
# O favorito roda na pagina que o Rafael abriu e clicou; ele so manda os
# enderecos das fotos grandes. Nada da pagina e executado aqui: validamos
# cada URL como imagem publica (mesmo caminho dos links diretos), tratamos
# com ffmpeg e deixamos a previa esperando a confirmacao dele no Painel.
COLETOR_PENDENTE = None
COLETOR_ULTIMO = None


def _coletor_registrar(P, ok, qtd=0, erro=""):
    global COLETOR_ULTIMO
    COLETOR_ULTIMO = {"ok": bool(ok), "qtd": int(qtd or 0),
                      "erro": str(erro or "")[:300], "quando": time.time()}
    try:
        pasta = os.path.join(P.CONFERENCIA, "coletor")
        os.makedirs(pasta, exist_ok=True)
        with open(os.path.join(pasta, "ultimo.json"), "w", encoding="utf-8") as f:
            json.dump(COLETOR_ULTIMO, f, ensure_ascii=False)
    except OSError:
        pass


def coletor_token(P):
    """Token do favorito, guardado so neste PC (fora do codigo)."""
    pasta = os.path.join(P.CONFERENCIA, "coletor")
    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, "token.txt")
    try:
        with open(caminho, encoding="utf-8") as f:
            token = f.read().strip()
    except OSError:
        token = ""
    if len(token) < 24:
        token = secrets.token_urlsafe(24)
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(token)
    return token


def coletor_receber(P, d):
    global COLETOR_PENDENTE
    if not isinstance(d, dict) or not secrets.compare_digest(
            str(d.get("token") or ""), coletor_token(P)):
        _coletor_registrar(P, False, 0, "favorito desatualizado")
        raise ValueError("favorito desatualizado — feche e reabra o Painel, "
                         "apague o favorito antigo e arraste o botão Coletar "
                         "fotos para os favoritos de novo, na gaveta Produto")
    urls = d.get("urls")
    if not isinstance(urls, list) or not urls:
        raise ValueError("nenhuma foto grande achada nessa página")
    urls = [str(u).strip()[:2048] for u in urls[:12] if str(u).strip()]
    if not urls:
        raise ValueError("nenhuma foto grande achada nessa página")
    resultado = importar_links_diretos(
        P, {"links": urls, "recortar": bool(d.get("recortar", True))})
    if not resultado.get("fotos"):
        _coletor_registrar(P, False, 0,
                           resultado.get("erro", "nenhuma foto entrou"))
        return {"ok": False, "qtd": 0, "erros": resultado.get("erros", []),
                "erro": resultado.get("erro", "nenhuma foto entrou")}
    COLETOR_PENDENTE = {
        "id": secrets.token_hex(6),
        "token": resultado["token"],
        "fotos": resultado["fotos"],
        "erros": resultado.get("erros", []),
        "titulo": str(d.get("titulo") or "")[:160],
        "quando": time.time(),
    }
    _coletor_registrar(P, True, len(resultado["fotos"]))
    return {"ok": True, "qtd": len(resultado["fotos"]),
            "erros": resultado.get("erros", [])}


def coletor_pendente(P):
    ultimo = COLETOR_ULTIMO
    if ultimo is None:
        try:
            with open(os.path.join(P.CONFERENCIA, "coletor", "ultimo.json"),
                      encoding="utf-8") as f:
                ultimo = json.load(f)
        except (OSError, ValueError):
            ultimo = None
    if ultimo and time.time() - float(ultimo.get("quando") or 0) > 3600:
        ultimo = None
    if not COLETOR_PENDENTE:
        return {"pendente": None, "ultimo": ultimo}
    if time.time() - COLETOR_PENDENTE["quando"] > 3600:
        return {"pendente": None, "ultimo": ultimo}
    return {"pendente": COLETOR_PENDENTE, "ultimo": ultimo}


def coletor_consumir(P, d):
    global COLETOR_PENDENTE
    if COLETOR_PENDENTE and str((d or {}).get("id") or "") == COLETOR_PENDENTE["id"]:
        COLETOR_PENDENTE = None
    return {"ok": True}


# ---------------- modelo: video de produto 10s ----------------
def modelo_produto10s(P, d):
    """Gera um clipe curto por foto (zoom suave + fundo desfocado), prontos
    para a linha do tempo somar 10 s com fade de 0,4 s entre eles."""
    ff = shutil.which("ffmpeg")
    if not ff:
        raise ValueError("ffmpeg não encontrado neste PC")
    nomes = [os.path.basename(str(n)) for n in (d.get("fotos") or [])][:6]
    nomes = [n for n in nomes if n]
    if len(nomes) < 2:
        raise ValueError("escolha pelo menos 2 fotos (o modelo usa 4)")
    caminhos = []
    for nome in nomes:
        caminho = P.achar_foto(nome)
        if not caminho:
            raise ValueError("foto não encontrada: " + nome)
        caminhos.append(caminho)
    fade = 0.4
    dur = round((10.0 + (len(nomes) - 1) * fade) / len(nomes), 3)
    base = slug(d.get("nome_base"), "produto10s")
    os.makedirs(P.PASTAS["clipes"], exist_ok=True)
    clipes = []
    for i, caminho in enumerate(caminhos, 1):
        nome = P.nome_livre(P.PASTAS["clipes"], "%s-foto%d.mp4" % (base, i))
        destino = os.path.join(P.PASTAS["clipes"], nome)
        # fundo desfocado da propria foto + foto inteira no meio + zoom lento
        filtro = (
            "[0:v]split[a][b];"
            "[a]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,boxblur=22:5,eq=brightness=-0.07:saturation=0.92[bg];"
            "[b]scale=1080:1920:force_original_aspect_ratio=decrease[fg];"
            "[bg][fg]overlay=(W-w)/2:(H-h)/2,"
            "scale=w='1080*(1+0.07*t/{dur})':h='1920*(1+0.07*t/{dur})':eval=frame,"
            "crop=1080:1920,scale=720:1280,fps=30,format=yuv420p[v]"
        ).format(dur=dur)
        r = subprocess.run(
            [ff, "-y", "-loop", "1", "-framerate", "30", "-t", "%.3f" % dur,
             "-i", caminho,
             "-f", "lavfi", "-t", "%.3f" % dur,
             "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
             "-filter_complex", filtro, "-map", "[v]", "-map", "1:a",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
             "-c:a", "aac", "-b:a", "96k", "-shortest",
             "-movflags", "+faststart", destino],
            capture_output=True, stdin=subprocess.DEVNULL, timeout=300,
            creationflags=_sem_janela(P))
        if r.returncode != 0 or not os.path.isfile(destino):
            raise ValueError("não consegui montar o clipe da foto %d" % i)
        clipes.append({"nome": nome, "dur": dur})
    return {"clipes": clipes, "dur_clip": dur, "fade": fade, "total": 10.0}
