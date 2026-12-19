"""Lote 92 (3D passo 1+2): efeitos 3D leves por cima do video.

O navegador desenha a cena transparente (WebGL local, sem CDN, leve para a
GeForce 210: particulas, anel, neon, camera e pos leve) quadro a quadro e
manda os pixels crus RGBA para ca (PNG pelo navegador custava ~1,5s por
quadro neste PC; pixel cru custa milissegundos). Este modulo guarda os
quadros, monta o
WebM com alpha (VP9 yuva420p) com o ffmpeg e devolve o nome do arquivo na
pasta de clipes, para entrar como camada V2/V3 no Editor (o export compoe
com overlay; transicao entre trechos continua xfade, como ja era).
Se o formato escolhido for PNG, a sequencia fica guardada na pasta de
clipes (efeitos-3d-png/<nome>) e o WebM dela e gerado mesmo assim, porque
e ele que vira camada. Nada sai deste PC, nenhum custo.
"""
import datetime
import json
import os
import re
import secrets
import shutil
import subprocess

SEM_JANELA = getattr(subprocess, "CREATE_NO_WINDOW", 0)

# Biblioteca de efeitos prontos (um clique). intensidade/cor/duracao sao
# o ponto de partida calmo; ele ajusta na gaveta antes de renderizar.
CATALOGO = [
    {"id": "confete", "nome": "Confete caindo", "familia": "Particulas",
     "descricao": "Papeizinhos coloridos caindo e girando — oferta e comemoração sem cobrir o produto.",
     "intensidade": 70, "cor": "#f59e0b", "variadas": True, "duracao": 4,
     "camera": "nenhuma", "publicos": ["geral", "pet", "45mais"]},
    {"id": "faiscas", "nome": "Faíscas douradas", "familia": "Particulas",
     "descricao": "Faiscas subindo com brilho — preço bom, novidade, drone e tecnologia.",
     "intensidade": 60, "cor": "#fbbf24", "variadas": False, "duracao": 3,
     "camera": "dolly", "publicos": ["geral", "45mais"]},
    {"id": "fogo", "nome": "Chama suave", "familia": "Particulas",
     "descricao": "Chama leve subindo na base — comida, churrasco, inverno. Sem exagero.",
     "intensidade": 50, "cor": "#f97316", "variadas": False, "duracao": 4,
     "camera": "nenhuma", "publicos": ["geral"]},
    {"id": "nevoa", "nome": "Névoa calma", "familia": "Atmosfera",
     "descricao": "Nevoa macia passando devagar — conforto, descanso, gestante e 45+.",
     "intensidade": 45, "cor": "#c4b5fd", "variadas": False, "duracao": 5,
     "camera": "pan", "publicos": ["gestante", "45mais", "pet"]},
    {"id": "anel", "nome": "Anel de energia", "familia": "Energia",
     "descricao": "Anel luminoso abrindo do centro — chama o olho pro produto nos primeiros 4s.",
     "intensidade": 60, "cor": "#22d3ee", "variadas": False, "duracao": 3,
     "camera": "dolly", "publicos": ["geral", "pet"]},
    {"id": "neon", "nome": "Moldura neon", "familia": "Neon",
     "descricao": "Contorno neon pulsando devagar nas bordas — loja, oferta, tecnologia.",
     "intensidade": 55, "cor": "#e879f9", "variadas": False, "duracao": 4,
     "camera": "nenhuma", "publicos": ["geral"]},
    {"id": "brilhos", "nome": "Brilhos suaves", "familia": "Atmosfera",
     "descricao": "Pontinhos de luz piscando devagar — o mais calmo de todos, gestante e 45+.",
     "intensidade": 40, "cor": "#fde68a", "variadas": False, "duracao": 5,
     "camera": "nenhuma", "publicos": ["gestante", "45mais", "pet"]},
    {"id": "coracoes", "nome": "Corações subindo", "familia": "Particulas",
     "descricao": "Coracoes pequenos subindo — pet, bebê, presente, carinho.",
     "intensidade": 50, "cor": "#f472b6", "variadas": False, "duracao": 4,
     "camera": "tilt", "publicos": ["pet", "gestante", "geral"]},
]
_POR_ID = {e["id"]: e for e in CATALOGO}
RESOLUCOES = [(540, 960), (720, 1280), (1080, 1920), (720, 720), (1280, 720)]
_SESSAO_OK = re.compile(r"^[0-9]{8}-[0-9]{6}-[0-9a-f]{8}$")


def _num(v, a, b, padrao):
    try:
        return max(a, min(b, float(v)))
    except (TypeError, ValueError):
        return padrao


def _cor(v, padrao="#f59e0b"):
    v = str(v or "")
    return v if re.fullmatch(r"#[0-9a-fA-F]{6}", v) else padrao


def catalogo():
    return {"ok": True, "efeitos": CATALOGO,
            "resolucoes": [{"largura": w, "altura": h} for w, h in RESOLUCOES]}


def sugerir(dados):
    """Sugestao simples e honesta (regra local, sem IA paga): olha o
    produto e o publico e propoe UM efeito calmo. Quem aprova e ele —
    nada e aplicado sozinho."""
    dados = dados or {}
    produto = str(dados.get("produto") or "").lower()
    publico = str(dados.get("publico") or "geral").lower()
    if publico not in ("gestante", "45mais", "pet", "geral"):
        publico = "geral"

    def tem(*palavras):
        return any(p in produto for p in palavras)

    if tem("drone", "fone", "celular", "relogio", "relógio", "led", "gamer", "camera", "câmera"):
        escolha, porque = "neon", "produto de tecnologia combina com neon, sem cobrir o produto"
    elif tem("churrasco", "panela", "fogao", "fogão", "air fryer", "churrasqueira", "vela"):
        escolha, porque = "fogo", "produto de cozinha/calor combina com chama suave na base"
    elif tem("oferta", "promocao", "promoção", "desconto", "cupom", "kit", "combo"):
        escolha, porque = "confete", "oferta/kit pede comemoracao leve: confete caindo"
    elif tem("pet", "gato", "cachorro", "cao", "cão", "coleira", "racao", "ração", "brinquedo pet"):
        escolha, porque = "coracoes", "pet e carinho: coracoes pequenos subindo, sem assustar"
    elif tem("bebe", "bebê", "gestante", "maternidade", "fralda", "mamadeira", "body"):
        escolha, porque = "brilhos", "bebe/gestante pede o mais calmo: brilhos suaves"
    elif tem("cama", "travesseiro", "cobertor", "pijama", "descanso", "massagem", "conforto"):
        escolha, porque = "nevoa", "conforto/descanso combina com nevoa calma"
    elif publico == "gestante":
        escolha, porque = "brilhos", "publico gestante: brilhos suaves, nada chamativo demais"
    elif publico == "45mais":
        escolha, porque = "brilhos", "publico 45+: efeito calmo e legivel, sem poluir a tela"
    elif publico == "pet":
        escolha, porque = "coracoes", "publico pet: coracoes pequenos, carinho sem exagero"
    else:
        escolha, porque = "anel", "geral: anel de energia chama o olho pro produto no começo"
    base = _POR_ID[escolha]
    intensidade = base["intensidade"]
    if publico in ("gestante", "45mais"):
        intensidade = min(intensidade, 45)  # calmo para quem ja foi passado pra tras
    return {"ok": True, "efeito": escolha, "nome": base["nome"],
            "intensidade": intensidade, "cor": base["cor"],
            "variadas": base["variadas"], "duracao": base["duracao"],
            "camera": base["camera"], "porque": porque,
            "aviso": "Sugestao, nao ordem: confira na previa e aprove com um clique."}


def _params(dados):
    dados = dados or {}
    efeito = str(dados.get("efeito") or "confete")
    if efeito not in _POR_ID:
        efeito = "confete"
    w = int(_num(dados.get("largura"), 180, 1920, 540))
    h = int(_num(dados.get("altura"), 180, 1920, 960))
    w -= w % 2
    h -= h % 2
    duracao = _num(dados.get("duracao"), 0.5, 15, 4)
    fps = int(_num(dados.get("fps"), 12, 30, 30))
    quadros = max(2, min(450, int(round(duracao * fps))))
    return {"efeito": efeito, "largura": w, "altura": h,
            "duracao": round(quadros / fps, 3), "fps": fps, "quadros": quadros,
            "formato": "png" if str(dados.get("formato")) == "png" else "webm",
            "intensidade": int(_num(dados.get("intensidade"), 5, 200, 60)),
            "cor": _cor(dados.get("cor"))}


def estimar(dados):
    """Aviso de tempo honesto para o i7-860 + GeForce 210: desenhar no
    navegador + PNG com alpha + VP9 alpha no ffmpeg. Fator calibrado na
    bancada (540x960); resolucao maior pesa pelo numero de pixels."""
    p = _params(dados)
    mp = p["largura"] * p["altura"] / 1e6
    por_quadro = 0.06 + 0.28 * mp
    segundos = p["quadros"] * por_quadro
    if p["formato"] == "png":
        segundos *= 0.8
    baixo = max(2, int(segundos * 0.7))
    alto = max(baixo + 2, int(segundos * 1.6))
    if p["largura"] * p["altura"] >= 1080 * 1920:
        aviso = ("1080x1920 e o mais pesado neste PC: pode passar de um minuto. "
                 "540x960 ja fica nitido por cima do video e rende bem mais rapido.")
    elif segundos > 45:
        aviso = "Vai demorar um pouco neste PC; da pra cancelar no meio sem perder nada."
    else:
        aviso = "Leve para este PC. A previa ja mostra como fica antes de renderizar."
    return {"ok": True, **p, "segundos_min": baixo, "segundos_max": alto,
            "aviso": aviso}


def _pasta_sessao(base, sessao):
    if not _SESSAO_OK.match(str(sessao or "")):
        return None
    return os.path.join(base, "conferencia", "efeito3d", sessao)


def iniciar(base, dados):
    p = _params(dados)
    p["flip"] = bool((dados or {}).get("flip"))  # WebGL le de baixo pra cima
    sessao = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(4)
    pasta = _pasta_sessao(base, sessao)
    os.makedirs(pasta, exist_ok=True)
    with open(os.path.join(pasta, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(p, f, ensure_ascii=False)
    est = estimar(dados)
    return {"ok": True, "sessao": sessao, "quadros": p["quadros"],
            "segundos_min": est["segundos_min"], "segundos_max": est["segundos_max"]}


def quadro(base, sessao, indice, bruto):
    """Um quadro cru RGBA (largura*altura*4 bytes), na ordem. Append num
    arquivo so: sem PNG no navegador, o render anda ~50x mais rapido."""
    pasta = _pasta_sessao(base, sessao)
    if not pasta or not os.path.isdir(pasta):
        return {"erro": "sessao de render nao encontrada; comece de novo"}
    try:
        with open(os.path.join(pasta, "meta.json"), encoding="utf-8") as f:
            p = json.load(f)
        indice = int(indice)
    except Exception:
        return {"erro": "meta do render sumiu; comece de novo"}
    esperado = p["largura"] * p["altura"] * 4
    if not bruto or len(bruto) != esperado:
        return {"erro": "quadro com tamanho errado (%d, esperado %d)"
                % (len(bruto or b""), esperado)}
    caminho = os.path.join(pasta, "quadros.rgba")
    atual = os.path.getsize(caminho) // esperado if os.path.isfile(caminho) else 0
    if indice != atual or indice >= p["quadros"]:
        return {"erro": "quadro fora de ordem (%d, esperado %d)"
                % (indice, atual)}
    with open(caminho, "ab") as f:
        f.write(bruto)
    return {"ok": True, "indice": indice}


def cancelar(base, dados):
    pasta = _pasta_sessao(base, (dados or {}).get("sessao"))
    if pasta and os.path.isdir(pasta):
        shutil.rmtree(pasta, ignore_errors=True)
    return {"ok": True}


def finalizar(base, pasta_clipes, dados):
    dados = dados or {}
    pasta = _pasta_sessao(base, dados.get("sessao"))
    if not pasta or not os.path.isdir(pasta):
        return {"erro": "sessao de render nao encontrada; comece de novo"}
    try:
        with open(os.path.join(pasta, "meta.json"), encoding="utf-8") as f:
            p = json.load(f)
    except Exception:
        return {"erro": "meta do render sumiu; comece de novo"}
    bruto = os.path.join(pasta, "quadros.rgba")
    esperado = p["quadros"] * p["largura"] * p["altura"] * 4
    if not os.path.isfile(bruto) or os.path.getsize(bruto) != esperado:
        recebidos = (os.path.getsize(bruto) // (p["largura"] * p["altura"] * 4)
                     if os.path.isfile(bruto) else 0)
        return {"erro": "faltam quadros (%d de %d); renderize de novo"
                % (recebidos, p["quadros"])}
    os.makedirs(pasta_clipes, exist_ok=True)
    carimbo = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    nome = "efeito3d-%s-%s.webm" % (p["efeito"], carimbo)
    destino = os.path.join(pasta_clipes, nome)
    entrada = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
               "-s", "%dx%d" % (p["largura"], p["altura"]),
               "-r", str(p["fps"]), "-i", bruto]
    filtro = ("vflip," if p.get("flip") else "") + "format=yuva420p"
    cmd = entrada + ["-vf", filtro, "-c:v", "libvpx-vp9",
                     "-b:v", "0", "-crf", "30", "-deadline", "good",
                     "-cpu-used", "4", "-auto-alt-ref", "0", "-an", destino]
    r = subprocess.run(cmd, capture_output=True, text=True,
                       stdin=subprocess.DEVNULL, creationflags=SEM_JANELA,
                       timeout=900)
    if r.returncode != 0 or not os.path.isfile(destino):
        return {"erro": "ffmpeg nao montou o WebM com alpha: "
                + (r.stderr or "")[-300:]}
    png_pasta = None
    if p["formato"] == "png":
        png_pasta = os.path.join(pasta_clipes, "efeitos-3d-png", nome[:-5])
        os.makedirs(png_pasta, exist_ok=True)
        r = subprocess.run(
            entrada + ["-vf", "vflip" if p.get("flip") else "null",
                       os.path.join(png_pasta, "frame_%04d.png")],
            capture_output=True, text=True, stdin=subprocess.DEVNULL,
            creationflags=SEM_JANELA, timeout=900)
        if r.returncode != 0:
            return {"erro": "WebM pronto, mas a sequencia PNG falhou: "
                    + (r.stderr or "")[-300:]}
    shutil.rmtree(pasta, ignore_errors=True)
    return {"ok": True, "nome": nome, "efeito": p["efeito"],
            "duracao": p["duracao"], "largura": p["largura"],
            "altura": p["altura"], "quadros": p["quadros"],
            "tamanho": os.path.getsize(destino),
            "png_pasta": png_pasta}


def listar(pasta_clipes):
    try:
        nomes = [n for n in os.listdir(pasta_clipes)
                 if n.startswith("efeito3d-") and n.lower().endswith(".webm")]
    except OSError:
        nomes = []
    nomes.sort(key=lambda n: -os.path.getmtime(os.path.join(pasta_clipes, n)))
    return {"ok": True, "efeitos": [
        {"nome": n, "tamanho": os.path.getsize(os.path.join(pasta_clipes, n))}
        for n in nomes[:12]]}
