"""Seu Jeito - Painel de Videos. Roda so no seu PC (127.0.0.1).

O editor e os micro-neuronios locais funcionam sem nenhum programa ou
chave de terceiros. Gerar video com IA usa o CLI/conta oficial do provedor,
instalado por fora por cada pessoa; sem ele, so a geracao fica indisponivel.
"""
import acabamento, editor, neuronios105, longo99, importa3d, efeito3d92, distribuicao91, vendas90, voz89, assistente88, hashlib, melhorias80, neural87, neural88, http.server, json, mimetypes, os, re, shutil, subprocess, sys, threading, time, urllib.parse, webbrowser

BASE = os.path.dirname(os.path.abspath(__file__))
PORT = 8765
URL = "http://127.0.0.1:%d" % PORT
CFG = os.path.join(BASE, "config.json")
MINIATURAS = os.path.join(BASE, "miniaturas")
CONFERENCIA = os.path.join(BASE, "conferencia")
MUSICAS = os.path.join(BASE, "musicas")
SEGURAS = os.path.join(BASE, "musicas-seguras")  # lote 80: faixas geradas no Painel
CIRCULOS = os.path.join(BASE, "circulos")
PROJETOS = os.path.join(BASE, "projetos")
LUTS = os.path.join(BASE, "luts")
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")
SEM_JANELA = 0x08000000
PIX = shutil.which("pixverse")
JOBS = []
MUDOU = threading.Condition()
FFMPEG = threading.Semaphore(2)
MINI_SEM = threading.Semaphore(3)  # miniaturas sao leves: fila propria, sem travar atras do export

PADRAO = {
    "fotos": os.path.join(BASE, "fotos"),
    "prompts": os.path.join(BASE, "prompts"),
    "clipes": os.path.join(os.path.expanduser("~"), "Videos", "PixVerse"),
}
TITULOS = {"fotos": "Escolha a pasta das imagens", "prompts": "Escolha a pasta dos prompts",
           "clipes": "Escolha a pasta dos videos"}
PASTAS = dict(PADRAO)


# ---------- configuracao ----------
def carregar():
    try:
        with open(CFG, encoding="utf-8-sig") as f:
            cfg = json.load(f)
    except Exception:
        cfg = {}
    for tipo in PADRAO:
        p = str(cfg.get(tipo, "")).strip()
        if p and (tipo == "clipes" or os.path.isdir(p)):
            PASTAS[tipo] = p
        try:
            os.makedirs(PASTAS[tipo], exist_ok=True)
        except OSError:
            PASTAS[tipo] = PADRAO[tipo]
            os.makedirs(PASTAS[tipo], exist_ok=True)
    for pasta in (MINIATURAS, CONFERENCIA, MUSICAS, SEGURAS, CIRCULOS, LUTS):
        os.makedirs(pasta, exist_ok=True)


def salvar():
    with open(CFG, "w", encoding="utf-8") as f:
        json.dump(PASTAS, f, ensure_ascii=False, indent=1)


def definir(tipo, caminho):
    p = str(caminho).strip().strip('"')
    if tipo not in PASTAS or not p or not os.path.isdir(os.path.normpath(p)):
        return False
    PASTAS[tipo] = os.path.normpath(p)
    salvar()
    return True


def escolher(titulo):
    """Abre a janela de pastas do Windows na frente de tudo e devolve o caminho escolhido (ou vazio)."""
    script = os.path.join(BASE, "escolher-pasta.ps1")
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass",
                        "-File", script, "-Titulo", titulo],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL, creationflags=SEM_JANELA, timeout=300)
    return (r.stdout or "").strip()


# ---------- arquivos ----------
def listar(tipo, exts, recentes=False):
    pasta = PASTAS[tipo]
    try:
        nomes = [n for n in os.listdir(pasta)
                 if n.lower().endswith(exts) and os.path.isfile(os.path.join(pasta, n))]
    except OSError:
        return []
    if recentes:
        try:
            return sorted(nomes, key=lambda n: -os.path.getmtime(os.path.join(pasta, n)))
        except OSError:
            return nomes
    return sorted(nomes, key=str.lower)


def ler_texto(nome):
    p = os.path.join(PASTAS["prompts"], os.path.basename(str(nome)))
    if not p.lower().endswith(".txt") or not os.path.isfile(p):
        return None
    with open(p, "rb") as f:
        dados = f.read()
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return dados.decode(enc).strip()
        except UnicodeDecodeError:
            pass
    return dados.decode("utf-8", errors="replace").strip()


def miniatura(origem, largura, instante=None):
    """Gera (ou reaproveita) uma miniatura JPG de uma imagem ou de um video. Devolve o caminho ou None."""
    ff = shutil.which("ffmpeg")
    if not ff or not os.path.isfile(origem):
        return None
    st = os.stat(origem)
    chave = hashlib.md5(("%s|%d|%d|%d" % (origem, st.st_mtime_ns, st.st_size, largura)).encode()).hexdigest()
    saida = os.path.join(MINIATURAS, chave + ".jpg")

    def pronta():
        return os.path.isfile(saida) and os.path.getsize(saida) > 0

    if pronta():
        return saida
    with MINI_SEM:
        if pronta():
            return saida
        tentativas = [instante, None] if instante else [None]
        for t in tentativas:
            cmd = [ff, "-y"] + (["-ss", t] if t else []) + ["-i", origem, "-vf", "scale=%d:-2" % largura,
                                                           "-frames:v", "1", "-q:v", "5", saida]
            try:
                subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL,
                               creationflags=SEM_JANELA, timeout=60)
            except Exception:
                pass
            if pronta():
                return saida
    return None


# ---------- PixVerse e ffmpeg ----------
def run(args, timeout=900):
    ambiente = dict(os.environ)
    for prov, valor in assistente88.carregar_chaves_selecionadas(BASE).items():
        ambiente[assistente88.PROVEDORES[prov]["env"]] = valor
    r = subprocess.run([PIX] + args, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL, creationflags=SEM_JANELA,
                       timeout=timeout, env=ambiente)
    return (r.stdout or "") + (r.stderr or "")


def creditos_porcentagem():
    """Saldo PixVerse em porcentagem simples, sem numero bruto na tela.

    A conta devolve o saldo atual (diario + plano + bonus), mas nao o total
    do plano nem o usado. A base e o maior saldo ja registrado neste Painel
    (arquivo local creditos-base.json); quando o saldo sobe (renovacao),
    a base acompanha. Nunca inventa saldo: sem resposta valida, avisa.
    """
    try:
        dados = json.loads(run(["account", "info", "--json"], 60))
        c = dados.get("credits") or {}
        total = float(c.get("total"))
    except Exception:
        return {"texto": "Nao consegui consultar os creditos agora. Tente de novo em instantes.",
                "dica": "A consulta a conta nao respondeu; nenhum saldo foi inventado."}
    arq = os.path.join(BASE, "creditos-base.json")
    maior = total
    try:
        with open(arq, encoding="utf-8") as f:
            maior = max(total, float(json.load(f).get("maior_saldo") or total))
    except Exception:
        pass
    try:
        with open(arq, "w", encoding="utf-8") as f:
            json.dump({"maior_saldo": maior, "atualizado": int(time.time())}, f)
    except Exception:
        pass
    restante = 100 if maior <= 0 else max(0, min(100, round(total / maior * 100)))
    usado = 100 - restante
    return {"texto": "Creditos: %d%% restantes \u00b7 %d%% usados" % (restante, usado),
            "restante": restante, "usado": usado,
            "dica": ("Porcentagem sobre o maior saldo ja registrado neste Painel "
                     "(a conta nao informa o total do plano). Quando o saldo "
                     "renova e sobe, a base acompanha e volta a 100%.")}

def aparar(src):
    """Detecta faixas escuras ou claras nas bordas da foto e devolve o filtro de corte do ffmpeg (ou vazio)."""
    ff = shutil.which("ffmpeg")
    if not ff:
        return ""

    def medir(prefixo):
        try:
            r = subprocess.run([ff, "-hide_banner", "-loop", "1", "-t", "0.2", "-i", src, "-vf",
                                prefixo + "cropdetect=limit=40:round=2:reset=0", "-f", "null", "-"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace",
                               stdin=subprocess.DEVNULL, creationflags=SEM_JANELA, timeout=60)
        except Exception:
            return None
        err = r.stderr or ""
        tam = re.search(r"Video: [^\n]*?, (\d+)x(\d+)", err)
        cortes = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", err)
        if not tam or not cortes:
            return None
        larg, alt = int(tam.group(1)), int(tam.group(2))
        w, h, x, y = map(int, cortes[-1])
        return larg, alt, x, y, larg - x - w, alt - y - h

    lados, larg, alt = [0, 0, 0, 0], 0, 0
    for prefixo in ("", "negate,"):
        m = medir(prefixo)
        if m:
            larg, alt = m[0], m[1]
            lados = [max(lados[i], m[2 + i]) for i in range(4)]
    if not larg or not any(lados):
        return ""
    lim = (int(larg * 0.08), int(alt * 0.08), int(larg * 0.08), int(alt * 0.08))
    esq, topo, dire, base = [min(v + 2, lim[i]) if v else 0 for i, v in enumerate(lados)]
    w, h = larg - esq - dire, alt - topo - base
    w, h = w - w % 2, h - h % 2
    if (esq, topo, dire, base) == (0, 0, 0, 0) or w < larg * 0.8 or h < alt * 0.8:
        return ""
    return "crop=%d:%d:%d:%d" % (w, h, esq, topo)


def tratar(src, modo):
    """Converte a foto para PNG 1080x1920 (9:16) com ffmpeg. Devolve o caminho ou None."""
    ff = shutil.which("ffmpeg")
    if not ff:
        return None
    pasta = os.path.join(BASE, "tratadas")
    os.makedirs(pasta, exist_ok=True)
    out = os.path.join(pasta, os.path.splitext(os.path.basename(src))[0] + "_" + modo + ".png")
    nitidez = "unsharp=5:5:0.5:5:5:0.0"
    corte = aparar(src)
    pre = corte + "," if corte else ""
    if modo == "cortar":
        vf = pre + "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920," + nitidez
    else:
        vf = (pre + "split[a][b];"
              "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30[bg];"
              "[b]scale=1080:1920:force_original_aspect_ratio=decrease," + nitidez + "[fg];"
              "[bg][fg]overlay=(W-w)/2:(H-h)/2")
    r = subprocess.run([ff, "-y", "-i", src, "-vf", vf, "-frames:v", "1", out],
                       capture_output=True, stdin=subprocess.DEVNULL,
                       creationflags=SEM_JANELA, timeout=120)
    return out if r.returncode == 0 and os.path.isfile(out) else None


# ---------- tarefas e avisos em tempo real ----------
def notificar():
    with MUDOU:
        MUDOU.notify_all()


def passo(j, msg):
    j["msg"] = msg
    notificar()


def falha(j, msg):
    j["status"], j["msg"] = "erro", msg
    notificar()


_ASSINATURA_CACHE = {"chave": None, "clipes": ""}

def assinatura():
    # o SSE chama isto a cada 1s: a lista de clipes so e relida quando a pasta
    # muda (arquivo novo/apagado muda o mtime da pasta) ou a cada 30s
    try:
        pasta = PASTAS["clipes"]
        try:
            chave = (pasta, os.stat(pasta).st_mtime_ns, int(time.time() // 30))
        except OSError:
            chave = None
        if chave is None or chave != _ASSINATURA_CACHE["chave"]:
            _ASSINATURA_CACHE["chave"] = chave
            _ASSINATURA_CACHE["clipes"] = "|".join(listar("clipes", (".mp4",), True))
        return json.dumps(JOBS, sort_keys=True) + "|" + _ASSINATURA_CACHE["clipes"]
    except Exception:
        return ""


def acabar(video, altura):
    """Acabamento final com ffmpeg: aparar bordas, reduzir ruido, ampliar (Lanczos) e dar nitidez. Cria *_melhorado.mp4."""
    ff = shutil.which("ffmpeg")
    if not ff:
        return None
    alt = 1280 if altura == "720" else 1920
    larg = alt * 9 // 16
    saida = os.path.splitext(video)[0] + "_melhorado.mp4"
    vf = ("crop=trunc(iw*0.94/2)*2:trunc(ih*0.94/2)*2:iw*0.03:ih*0.03,hqdn3d=1.5:1.5:4:4,"
          "scale=%d:%d:flags=lanczos:force_original_aspect_ratio=increase,crop=%d:%d,"
          "unsharp=5:5:0.6:5:5:0.0" % (larg, alt, larg, alt))
    with FFMPEG:
        r = subprocess.run([ff, "-y", "-v", "error", "-i", video, "-vf", vf, "-map", "0:v", "-map", "0:a?",
                            "-c:v", "libx264", "-preset", "veryfast", "-threads", "2", "-crf", "18", "-pix_fmt", "yuv420p",
                            "-c:a", "copy", saida],
                           capture_output=True, stdin=subprocess.DEVNULL, creationflags=SEM_JANELA | 0x00004000, timeout=900)
    return saida if r.returncode == 0 and os.path.isfile(saida) else None


def job(j):
    try:
        if j["trat"] in ("cortar", "caber") and not j["img"].startswith("https://"):
            passo(j, "tratando imagem")
            novo = tratar(j["img"], j["trat"])
            if not novo:
                return falha(j, "ffmpeg nao conseguiu tratar a imagem (ffmpeg instalado?)")
            j["img"] = novo
        passo(j, "enviando")
        if j.get("refs"):  # varias fotos de referencia (ate 10)
            comando = ["create", "reference", "--model", "v6", "--images"] + j["refs"] + [
                "--prompt", j["prompt"], "--quality", j["q"], "--duration", str(j["d"]),
                "--aspect-ratio", "9:16", "--audio" if j.get("audio", "sim") == "sim" else "--no-audio", "--no-wait", "--json"]
        else:
            comando = ["create", "video", "--image", j["img"], "--prompt", j["prompt"],
                       "-m", "v6", "-q", j["q"], "-d", str(j["d"]), "--aspect-ratio", "9:16",
                       "--audio" if j.get("audio", "sim") == "sim" else "--no-audio", "--no-wait", "--json"]
        out = run(comando)
        m = re.search(r'"video_id"\s*:\s*"?(\d+)', out) or re.search(r'"id"\s*:\s*"?(\d+)', out)
        if not m:
            return falha(j, out[-300:])
        vid = m.group(1)
        passo(j, "gerando (ID %s)" % vid)
        run(["task", "wait", vid, "--json"])
        passo(j, "baixando")
        antes = set(os.listdir(PASTAS["clipes"]))
        saida = run(["asset", "download", vid, "--dest", PASTAS["clipes"]])
        if set(os.listdir(PASTAS["clipes"])) == antes:
            return falha(j, "nada foi baixado. " + saida[-250:])
        novos = [n for n in set(os.listdir(PASTAS["clipes"])) - antes if n.lower().endswith(".mp4")]
        if j["fim"] != "nao" and novos:
            passo(j, "melhorando o video")
            if not acabar(os.path.join(PASTAS["clipes"], novos[0]), j["fim"]):
                j["status"], j["msg"] = "pronto", "ID %s (o acabamento falhou; o video original foi mantido)" % vid
                return notificar()
        j["status"], j["msg"] = "pronto", "ID " + vid
        notificar()
    except Exception as e:
        falha(j, str(e))


def job_montar(j, cfg):
    try:
        passo(j, "montando em 9:16")
        with FFMPEG:
            saida, folha = acabamento.montar_cfg(cfg, PASTAS["clipes"], CONFERENCIA)
        j["status"], j["msg"] = "pronto", "%s (folha de conferencia: %s)" % (os.path.basename(str(saida)), os.path.basename(str(folha)))
        notificar()
    except Exception as e:
        falha(j, str(e)[-300:])


def job_ocr(j):
    try:
        passo(j, "lendo o texto das fotos")
        c = acabamento.fotos(PASTAS["fotos"])
        j["status"], j["msg"] = "pronto", "%d limpas e %d com texto (copiadas para as subpastas de fotos)" % (c["limpas"], c["com_texto"])
        notificar()
    except Exception as e:
        falha(j, str(e)[-300:])


def estilo(d):
    """Valida as opções de estilo da foto do círculo (vêm do navegador)."""
    def num(k, a, b, padrao):
        try:
            return max(a, min(b, float(d.get(k, padrao))))
        except (TypeError, ValueError):
            return padrao
    cor = str(d.get("borda_cor", "#FFFFFF"))
    forma = d.get("forma")
    fundo = str(d.get("fundo", "#FFFFFF"))
    return {"forma": forma if forma in ("circulo", "arredondado", "quadrado") else "circulo",
            "borda_cor": cor if re.fullmatch(r"#[0-9a-fA-F]{6}", cor) else "#FFFFFF",
            "borda": int(num("borda", 0, 30, 8)), "brilho": num("brilho", 0.5, 1.8, 1.0),
            "contraste": num("contraste", 0.5, 1.8, 1.0), "cor": num("cor", 0, 2, 1.0),
            "nitidez": int(num("nitidez", 0, 300, 0)),
            "auto": str(d.get("auto", "")).lower() in ("1", "true"),
            "luz": str(d.get("luz", "")).lower() in ("1", "true"),
            "fundo": fundo if re.fullmatch(r"#[0-9a-fA-F]{6}", fundo) else "#FFFFFF",
            "redondo": int(num("redondo", 0, 190, 32)),
            "margens": [int(num(c, 0, 80, 0)) for c in ("m_cima", "m_baixo", "m_esq", "m_dir")]}


def validar_objetos(lista):
    """Valida os objetos (texto, balão, forma, foto) que vêm do navegador."""
    def cor(v, padrao):
        v = str(v or "")
        return v if re.fullmatch(r"#[0-9a-fA-F]{6}", v) else padrao

    def num(v, a, b, padrao):
        try:
            return max(a, min(b, float(v)))
        except (TypeError, ValueError):
            return padrao
    out = []
    for o in (lista if isinstance(lista, list) else [])[:12]:
        if not isinstance(o, dict) or o.get("tipo") not in ("texto", "balao", "forma", "foto"):
            continue
        r = {"tipo": o["tipo"], "texto": str(o.get("texto", ""))[:80],
             "forma": o.get("forma") if o.get("forma") in ("retangulo", "arredondado", "circulo", "pentagono", "estrela", "linha") else "retangulo",
             "tam": int(num(o.get("tam"), 20, 1000, 200)), "cor_texto": cor(o.get("cor_texto"), "#FFFFFF"),
             "enche": cor(o.get("enche"), ""), "contorno": cor(o.get("contorno"), "#000000"),
             "espessura": int(num(o.get("espessura"), 0, 30, 4)), "redondo": int(num(o.get("redondo"), 0, 300, 32)),
             "opac": int(num(o.get("opac"), 5, 100, 100)),
             "ponta": o.get("ponta") if o.get("ponta") in ("baixo-esq", "baixo-dir", "sem") else "baixo-esq",
             "pos": o.get("pos") if o.get("pos") in list(acabamento.POSICOES) + ["personalizado"] else "centro",
             "x": int(num(o.get("x"), 0, 1080, 540)), "y": int(num(o.get("y"), 0, 1920, 960)),
             "inicio": num(o.get("inicio"), 0, 60, 0), "dur": num(o.get("dur"), 0.5, 30, 2)}
        if o["tipo"] == "foto":
            r["foto"] = achar_foto(o.get("foto", ""))
            if not r["foto"]:
                continue
        out.append(r)
    return out


def achar_foto(nome):
    nome = os.path.basename(str(nome))
    return next((os.path.join(b, nome) for b in (CIRCULOS, PASTAS["fotos"]) if nome and os.path.isfile(os.path.join(b, nome))), "")


def abrir_photoscape():
    import glob
    exes = [e for p in (r"C:\PhotoScape*", r"C:\Program Files*\PhotoScape*", r"C:\Temp\ps*") for e in glob.glob(p + r"\PhotoScape.exe")]
    if not exes:
        return "PhotoScape.exe nao encontrado em C:\\PhotoScape* nem em Program Files"
    subprocess.Popen([exes[0]], cwd=os.path.dirname(exes[0]))
    if hasattr(os, "startfile"):
        os.startfile(CIRCULOS)
    return ""


def listar_luts():
    try:
        return sorted(n for n in os.listdir(LUTS) if n.lower().endswith(".cube"))
    except OSError:
        return []


def importar_lut(dados, nome):
    """Guarda um LUT .cube na pasta luts (valida cabecalho e tamanho)."""
    nome = os.path.basename(str(nome or ""))
    if not nome.lower().endswith(".cube") or not dados or len(dados) > 20 * 1024 * 1024:
        raise ValueError("arquivo .cube invalido ou grande demais (max. 20 MB)")
    texto = dados[:65536].decode("utf-8", "ignore")
    if "LUT_3D_SIZE" not in texto and "LUT_1D_SIZE" not in texto:
        raise ValueError("esse arquivo nao parece um LUT .cube (sem LUT_3D_SIZE)")
    os.makedirs(LUTS, exist_ok=True)
    destino = os.path.join(LUTS, nome)
    with open(destino, "wb") as f:
        f.write(dados)
    return {"nome": nome, "luts": listar_luts()}


def forma_onda(caminho):
    """Picos do audio (600 pontos) para desenhar na linha do tempo, com cache."""
    import array, hashlib
    st = os.stat(caminho)
    chave = hashlib.sha1(f"{caminho}|{st.st_mtime}|{st.st_size}".encode()).hexdigest()[:16]
    cache = os.path.join(MINIATURAS, "onda_" + chave + ".json")
    if os.path.isfile(cache):
        try:
            with open(cache, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    ff = shutil.which("ffmpeg")
    if not ff:
        return {"picos": [], "dur": 0}
    r = subprocess.run([ff, "-v", "error", "-i", caminho, "-vn", "-ac", "1", "-ar", "8000",
                        "-f", "s16le", "-"], capture_output=True, timeout=120,
                       stdin=subprocess.DEVNULL, creationflags=SEM_JANELA)
    bruto = r.stdout[:len(r.stdout) // 2 * 2]
    if not bruto:
        return {"picos": [], "dur": 0}
    n = 600
    total_amostras = len(bruto) // 2
    passo = max(1, total_amostras // n)
    try:
        import numpy as np
        amostras = np.frombuffer(bruto, dtype=np.int16).astype(np.int32)
        inicios = np.arange(0, total_amostras, passo)
        picos = [round(float(v) / 32768, 3)
                 for v in np.maximum.reduceat(np.abs(amostras), inicios)]
        del amostras
    except Exception:
        amostras = array.array("h")
        amostras.frombytes(bruto)
        picos = []
        for i in range(0, len(amostras), passo):
            trecho = amostras[i:i + passo]
            picos.append(round(max(abs(x) for x in trecho) / 32768, 3) if trecho else 0)
    dados = {"picos": picos[:n], "dur": round(total_amostras / 8000, 3)}
    try:
        os.makedirs(MINIATURAS, exist_ok=True)
        with open(cache, "w", encoding="utf-8") as f:
            json.dump(dados, f)
    except OSError:
        pass
    return dados


def job_editor(j, proj):
    try:
        passo(j, "renderizando o editor")
        destino = os.path.join(PASTAS["clipes"], "editor_%d.mp4" % int(time.time() * 1000))
        with FFMPEG:
            editor.exportar(proj, destino)
        j["status"], j["msg"] = "pronto", os.path.basename(destino)
        notificar()
    except Exception as e:
        falha(j, str(e)[-300:])


def novo_job(nome, d, alvo, *args, q="9:16"):
    j = {"nome": nome, "status": "rodando", "msg": "na fila", "img": "", "prompt": "", "q": q, "d": d,
         "trat": "nao", "fim": "nao"}
    JOBS.append(j)
    notificar()
    threading.Thread(target=alvo, args=(j,) + args, daemon=True).start()


# ---------- servidor ----------

# ---------- abrir pasta na frente + importar arquivo (lote 49) ----------
def abrir_pasta_frente(pasta):
    """Abre a pasta no Explorer e traz a janela pra frente do Painel."""
    try:
        os.startfile(pasta)
    except OSError:
        return
    def trazer():
        try:
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.windll.user32
            titulo = os.path.basename(os.path.normpath(pasta)).lower()
            achou = []
            @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
            def enum(hwnd, _):
                if not user32.IsWindowVisible(hwnd):
                    return True
                buf = ctypes.create_unicode_buffer(512)
                user32.GetWindowTextW(hwnd, buf, 512)
                classe = ctypes.create_unicode_buffer(256)
                user32.GetClassNameW(hwnd, classe, 256)
                if classe.value == "CabinetWClass" and titulo in buf.value.lower():
                    achou.append(hwnd)
                return True
            for _ in range(30):
                achou.clear()
                user32.EnumWindows(enum, 0)
                if achou:
                    hwnd = achou[-1]
                    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
                    # truque do Alt: libera o SetForegroundWindow vindo de outro processo
                    user32.keybd_event(0x12, 0, 0, 0)
                    user32.keybd_event(0x12, 0, 2, 0)
                    user32.BringWindowToTop(hwnd)
                    user32.SetForegroundWindow(hwnd)
                    return
                time.sleep(0.15)
        except Exception:
            pass
    threading.Thread(target=trazer, daemon=True).start()


VIDEO_EXT = (".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v")
AUDIO_EXT = (".mp3", ".m4a", ".wav", ".ogg", ".aac", ".flac")

def nome_livre(pasta, nome):
    base, ext = os.path.splitext(nome)
    base = (re.sub(r"[^\w\- ]+", "_", base).strip(" _")[:60] or "importado")
    candidato = base + ext.lower()
    n = 2
    while os.path.exists(os.path.join(pasta, candidato)):
        candidato = "%s (%d)%s" % (base, n, ext.lower()); n += 1
    return candidato


# ---------- lote 68: Ferramentas (Tesseract + ImageMagick) ----------
def _ferr_nome(nome, ext):
    base = re.sub(r"[^\w\- ]+", "_", os.path.splitext(os.path.basename(str(nome)))[0]).strip(" _")[:50] or "ferramenta"
    destino = os.path.join(PASTAS["fotos"], base + ext)
    n = 2
    while os.path.exists(destino):
        destino = os.path.join(PASTAS["fotos"], "%s-%d%s" % (base, n, ext)); n += 1
    return destino

def _ferr_resultado(caminho):
    copia = os.path.join(CONFERENCIA, os.path.basename(caminho))
    try:
        shutil.copy2(caminho, copia)
    except OSError:
        copia = caminho
    return {"nome": os.path.basename(caminho), "pasta": "fotos",
            "url": "/conferencia/" + urllib.parse.quote(os.path.basename(copia)) + "?t=%d" % int(time.time() * 1000)}

def _tesseract(caminho):
    exe = shutil.which("tesseract")
    if not exe:
        raise ValueError("Tesseract não encontrado neste PC")
    r = subprocess.run([exe, caminho, "stdout", "-l", "por+eng", "--psm", "6"],
                       capture_output=True, stdin=subprocess.DEVNULL, timeout=120,
                       creationflags=SEM_JANELA if os.name == "nt" else 0)
    if r.returncode != 0:
        raise ValueError("o Tesseract não conseguiu ler essa imagem")
    return r.stdout.decode("utf-8", "replace").strip()

def ferramentas_ocr(dados, nome):
    ext = os.path.splitext(os.path.basename(str(nome)))[1].lower()
    if ext in (".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"):
        # legenda queimada: um quadro a cada 2s (ate 30), OCR em cada um,
        # linhas repetidas seguidas entram uma vez so
        ff = shutil.which("ffmpeg")
        if not ff:
            raise ValueError("ffmpeg não encontrado neste PC")
        tmp = os.path.join(CONFERENCIA, "ocr-video" + ext)
        pasta = os.path.join(CONFERENCIA, "ocr-quadros")
        shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta, exist_ok=True)
        with open(tmp, "wb") as f:
            f.write(dados)
        r = subprocess.run([ff, "-y", "-i", tmp, "-vf", "fps=1/2,scale=960:-2",
                            "-frames:v", "30", os.path.join(pasta, "q%03d.png")],
                           capture_output=True, stdin=subprocess.DEVNULL, timeout=300,
                           creationflags=SEM_JANELA if os.name == "nt" else 0)
        try:
            os.remove(tmp)
        except OSError:
            pass
        quadros = sorted(os.listdir(pasta)) if os.path.isdir(pasta) else []
        if r.returncode != 0 or not quadros:
            raise ValueError("não consegui tirar quadros desse vídeo")
        from concurrent.futures import ThreadPoolExecutor
        def ler(q):
            try:
                return _tesseract(os.path.join(pasta, q))
            except Exception:
                return ""
        with ThreadPoolExecutor(max_workers=4) as pool:
            textos = list(pool.map(ler, quadros))
        linhas, vistas = [], set()
        for texto in textos:
            for linha in texto.splitlines():
                linha = re.sub(r"\s+", " ", linha).strip()
                chave = linha.lower()
                if len(linha) >= 3 and chave not in vistas:
                    vistas.add(chave); linhas.append(linha)
        shutil.rmtree(pasta, ignore_errors=True)
        return {"texto": "\n".join(linhas), "quadros": len(quadros)}
    if ext not in IMG_EXT + (".bmp", ".tif", ".tiff", ".gif"):
        raise ValueError("escolha uma foto (jpg, png, webp) ou um vídeo")
    tmp = os.path.join(CONFERENCIA, "ocr-foto" + ext)
    with open(tmp, "wb") as f:
        f.write(dados)
    try:
        return {"texto": _tesseract(tmp)}
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass

def ferramentas_imagem(dados, nome, modo, fmt, largura, texto):
    magick = shutil.which("magick")
    if not magick:
        raise ValueError("ImageMagick não encontrado neste PC")
    ext = os.path.splitext(os.path.basename(str(nome)))[1].lower()
    if ext not in IMG_EXT + (".bmp", ".tif", ".tiff", ".gif"):
        raise ValueError("escolha uma foto (jpg, png, webp)")
    fmt = fmt if fmt in ("png", "jpg", "webp") else "png"
    tmp = os.path.join(CONFERENCIA, "ferr-entrada" + ext)
    with open(tmp, "wb") as f:
        f.write(dados)
    sufixo = {"converter": "-convertida", "marca": "-marca", "capa": "-capa-9x16"}.get(modo, "-convertida")
    destino = _ferr_nome(os.path.splitext(os.path.basename(str(nome)))[0] + sufixo, "." + fmt)
    args = [magick, tmp, "-auto-orient"]
    if modo == "capa":
        args += ["-resize", "1080x1920^", "-gravity", "center", "-extent", "1080x1920"]
    elif modo == "marca":
        marca = re.sub(r"[\r\n]+", " ", str(texto or "")).strip()[:60] or "Ofertas Secretas"
        args += ["-gravity", "SouthEast", "-pointsize", "42", "-fill", "white",
                 "-stroke", "black", "-strokewidth", "2", "-annotate", "+24+24", marca]
    elif largura in ("1080", "720", "540"):
        args += ["-resize", largura + "x>"]
    if fmt == "jpg":
        args += ["-background", "white", "-flatten", "-quality", "92"]
    args.append(destino)
    r = subprocess.run(args, capture_output=True, stdin=subprocess.DEVNULL, timeout=180,
                       creationflags=SEM_JANELA if os.name == "nt" else 0)
    try:
        os.remove(tmp)
    except OSError:
        pass
    if r.returncode != 0 or not os.path.isfile(destino):
        raise ValueError("o ImageMagick não conseguiu tratar essa foto")
    return _ferr_resultado(destino)

def ferramentas_colagem(itens):
    import base64 as _b64
    magick = shutil.which("magick")
    if not magick:
        raise ValueError("ImageMagick não encontrado neste PC")
    if not isinstance(itens, list) or not (2 <= len(itens) <= 9):
        raise ValueError("escolha de 2 a 9 fotos para a colagem")
    pasta = os.path.join(CONFERENCIA, "colagem-entrada")
    shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta, exist_ok=True)
    arquivos = []
    for i, item in enumerate(itens):
        dados = _b64.b64decode(str(item.get("dados", "")), validate=False)
        if not dados or len(dados) > 12 * 1024 * 1024:
            raise ValueError("uma das fotos está vazia ou grande demais")
        ext = os.path.splitext(os.path.basename(str(item.get("nome", "foto.jpg"))))[1].lower()
        if ext not in IMG_EXT + (".bmp", ".gif"):
            ext = ".jpg"
        caminho = os.path.join(pasta, "f%02d%s" % (i, ext))
        with open(caminho, "wb") as f:
            f.write(dados)
        arquivos.append(caminho)
    destino = _ferr_nome("colagem", ".png")
    r = subprocess.run([magick, "montage"] + arquivos +
                       ["-auto-orient", "-thumbnail", "540x540^", "-gravity", "center",
                        "-extent", "540x540", "-tile", "3x", "-geometry", "+8+8",
                        "-background", "#12121b", destino],
                       capture_output=True, stdin=subprocess.DEVNULL, timeout=300,
                       creationflags=SEM_JANELA if os.name == "nt" else 0)
    shutil.rmtree(pasta, ignore_errors=True)
    if r.returncode != 0 or not os.path.isfile(destino):
        raise ValueError("o ImageMagick não conseguiu montar a colagem")
    return _ferr_resultado(destino)

# ---------- lote 69: ImageMagick direto no video (quadro a quadro) ----------
VIDEO_JOBS = {}
VIDEO_TRAVA = threading.Lock()

EFEITOS_VIDEO = {
    "pb": "preto-e-branco", "sepia": "sepia", "cartoon": "cartoon",
    "lapis": "desenho-a-lapis", "desfoque": "desfoque", "nitidez": "nitidez",
    "vinheta": "vinheta", "borda": "borda", "marca": "marca-dagua",
    "nenhum": "gif",
}

def _efeito_args(efeito, largura, altura, texto):
    if efeito == "pb":
        return ["-colorspace", "Gray"]
    if efeito == "sepia":
        return ["-sepia-tone", "80%"]
    if efeito == "cartoon":
        return ["-modulate", "105,145,100", "-posterize", "5"]
    if efeito == "lapis":
        return ["-colorspace", "Gray", "-charcoal", "1.5"]  # sketch levava ~20s/quadro no i7
    if efeito == "desfoque":
        return ["-blur", "0x5"]
    if efeito == "nitidez":
        return ["-unsharp", "0x1+1.1+0.02"]
    if efeito == "vinheta":
        # gradiente radial multiplicado: mesmo visual, ~10x mais rapido que -vignette
        return ["(", "-size", "%dx%d" % (largura // 2 * 2, altura // 2 * 2),
                "radial-gradient:white-black", "-level", "35%,100%", ")",
                "-compose", "multiply", "-composite"]
    if efeito == "borda":
        grossa = max(8, round(min(largura, altura) * 0.025))
        return ["-bordercolor", "#8b5cf6", "-border", str(grossa),
                "-resize", "%dx%d!" % (largura // 2 * 2, altura // 2 * 2)]
    if efeito == "marca":
        marca = re.sub(r"[\r\n]+", " ", str(texto or "")).strip()[:60] or "Ofertas Secretas"
        fonte = max(20, min(72, round(largura / 16)))
        return ["-gravity", "SouthEast", "-pointsize", str(fonte), "-fill", "white",
                "-stroke", "black", "-strokewidth", "2",
                "-annotate", "+%d+%d" % (fonte // 2, fonte // 2), marca]
    return []

def _video_pedido(d):
    if not isinstance(d, dict):
        raise ValueError("pedido invalido")
    nome = os.path.basename(str(d.get("clipe", "")))
    caminho = os.path.join(PASTAS["clipes"], nome)
    if not nome.lower().endswith(".mp4") or not os.path.isfile(caminho):
        raise ValueError("clique num trecho da linha do tempo primeiro")
    efeito = str(d.get("efeito", ""))
    if efeito not in EFEITOS_VIDEO:
        raise ValueError("escolha um efeito")
    meta = editor.info(caminho)
    if not meta.get("dur") or not meta.get("w"):
        raise ValueError("não consegui ler esse vídeo")
    ini = max(0.0, min(float(d.get("ini") or 0), meta["dur"] - 0.2))
    fim = max(ini + 0.2, min(float(d.get("fim") or meta["dur"]), meta["dur"]))
    return nome, caminho, efeito, ini, fim, meta

_FPS_CACHE = {}

def _video_fps(caminho):
    try:
        chave = (caminho, os.path.getmtime(caminho))
    except OSError:
        chave = None
    if chave is not None and chave in _FPS_CACHE:
        return _FPS_CACHE[chave]
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", caminho],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL,
                       creationflags=SEM_JANELA if os.name == "nt" else 0)
    try:
        num, den = (r.stdout or "30/1").strip().split("/")
        fps = float(num) / float(den)
    except Exception:
        fps = 30.0
    fps = max(1.0, min(60.0, fps))
    if chave is not None:
        if len(_FPS_CACHE) > 200:
            _FPS_CACHE.clear()
        _FPS_CACHE[chave] = fps
    return fps

def _video_estimativa(caminho, efeito, ini, fim, meta, texto):
    """Mede o efeito num quadro de verdade e estima o trecho inteiro."""
    ff = shutil.which("ffmpeg"); magick = shutil.which("magick")
    if not ff or not magick:
        raise ValueError("ffmpeg ou ImageMagick não encontrado neste PC")
    quadro = os.path.join(CONFERENCIA, "previa-magick-quadro.jpg")
    previa = os.path.join(CONFERENCIA, "previa-magick.jpg")
    instante = ini + min(0.5, (fim - ini) / 2)
    r = subprocess.run([ff, "-y", "-ss", "%.3f" % instante, "-i", caminho,
                        "-frames:v", "1", "-q:v", "3", quadro],
                       capture_output=True, stdin=subprocess.DEVNULL, timeout=120,
                       creationflags=SEM_JANELA if os.name == "nt" else 0)
    if r.returncode != 0 or not os.path.isfile(quadro):
        raise ValueError("não consegui tirar um quadro desse trecho")
    comeco = time.time()
    args = [magick, quadro] + _efeito_args(efeito, meta["w"], meta["h"], texto) + \
           ["-resize", "540x>", "-quality", "88", previa]
    r = subprocess.run(args, capture_output=True, stdin=subprocess.DEVNULL, timeout=180,
                       creationflags=SEM_JANELA if os.name == "nt" else 0)
    por_quadro = max(0.01, time.time() - comeco)
    if r.returncode != 0 or not os.path.isfile(previa):
        raise ValueError("o ImageMagick não conseguiu aplicar esse efeito")
    fps = _video_fps(caminho)
    quadros = max(1, round((fim - ini) * fps))
    nucleos = max(1, min(6, (os.cpu_count() or 4) - 2))
    estimativa = por_quadro * quadros / nucleos + (fim - ini) * 0.4 + 2
    return {"url": "/conferencia/previa-magick.jpg?t=%d" % int(time.time() * 1000),
            "duracao": round(fim - ini, 1), "quadros": quadros,
            "estimativa_seg": max(2, round(estimativa))}

def ferramentas_video_previa(d):
    nome, caminho, efeito, ini, fim, meta = _video_pedido(d)
    return _video_estimativa(caminho, efeito, ini, fim, meta, d.get("texto"))

def _video_job(jid, nome, caminho, efeito, ini, fim, meta, texto, gif):
    def marca(**kw):
        with VIDEO_TRAVA:
            VIDEO_JOBS[jid].update(kw)
    comeco = time.time()
    pasta = os.path.join(CONFERENCIA, "magick-video-" + jid)
    crus = os.path.join(pasta, "crus"); prontos = os.path.join(pasta, "prontos")
    try:
        ff = shutil.which("ffmpeg"); magick = shutil.which("magick")
        if not ff or not magick:
            raise ValueError("ffmpeg ou ImageMagick não encontrado neste PC")
        shutil.rmtree(pasta, ignore_errors=True)
        os.makedirs(crus); os.makedirs(prontos)
        fps = _video_fps(caminho)
        fps_gif = min(12.0, fps)
        marca(status="tirando os quadros", pct=2)
        filtro = "fps=%.3f,scale=480:-2" % fps_gif if gif else "scale=trunc(iw/2)*2:trunc(ih/2)*2"
        extrair = [ff, "-y", "-ss", "%.3f" % ini, "-t", "%.3f" % (fim - ini),
                   "-i", caminho, "-vf", filtro]
        extrair += ["-q:v", "3", os.path.join(crus, "q%05d.jpg")]
        r = subprocess.run(extrair, capture_output=True, stdin=subprocess.DEVNULL,
                           timeout=1800, creationflags=SEM_JANELA if os.name == "nt" else 0)
        quadros = sorted(os.listdir(crus)) if os.path.isdir(crus) else []
        if r.returncode != 0 or not quadros:
            raise ValueError("não consegui tirar os quadros desse trecho")
        if len(quadros) > 5400:
            raise ValueError("trecho longo demais para quadro a quadro — divida em pedaços menores")
        largura = 480 if gif else meta["w"] // 2 * 2
        altura = round(meta["h"] * largura / meta["w"] / 2) * 2 if gif else meta["h"] // 2 * 2
        args_efeito = _efeito_args(efeito, largura, altura, texto)
        feitos = [0]
        def tratar(q):
            destino = os.path.join(prontos, q)
            if args_efeito:
                rr = subprocess.run([magick, os.path.join(crus, q)] + args_efeito +
                                    ["-quality", "90", destino],
                                    capture_output=True, stdin=subprocess.DEVNULL, timeout=300,
                                    env=dict(os.environ, MAGICK_THREAD_LIMIT="1"),
                                    creationflags=SEM_JANELA if os.name == "nt" else 0)
                if rr.returncode != 0 or not os.path.isfile(destino):
                    raise ValueError("o ImageMagick falhou num quadro")
            else:
                shutil.copy2(os.path.join(crus, q), destino)
            with VIDEO_TRAVA:
                feitos[0] += 1
                VIDEO_JOBS[jid].update(status="aplicando o efeito quadro a quadro",
                                       pct=5 + round(75 * feitos[0] / len(quadros)))
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=max(1, min(6, (os.cpu_count() or 4) - 2))) as pool:
            list(pool.map(tratar, quadros))
        marca(status="montando o resultado", pct=85)
        base = os.path.splitext(nome)[0] + "-" + EFEITOS_VIDEO[efeito]
        if gif:
            destino = _ferr_nome(base, ".gif")
            paleta = os.path.join(pasta, "paleta.png")
            padrao = os.path.join(prontos, "q%05d.jpg")
            r = subprocess.run([ff, "-y", "-framerate", "%.3f" % fps_gif, "-i", padrao,
                                "-vf", "palettegen", paleta],
                               capture_output=True, stdin=subprocess.DEVNULL, timeout=600,
                               creationflags=SEM_JANELA if os.name == "nt" else 0)
            if r.returncode == 0:
                r = subprocess.run([ff, "-y", "-framerate", "%.3f" % fps_gif, "-i", padrao,
                                    "-i", paleta, "-lavfi", "paletteuse", "-loop", "0", destino],
                                   capture_output=True, stdin=subprocess.DEVNULL, timeout=600,
                                   creationflags=SEM_JANELA if os.name == "nt" else 0)
            if r.returncode != 0 or not os.path.isfile(destino):
                raise ValueError("não consegui montar o GIF")
            resultado = _ferr_resultado(destino)
            resultado.update({"gif": True, "quadros": len(quadros),
                              "segundos": round(time.time() - comeco, 1)})
            marca(status="pronto", pct=100, resultado=resultado)
            return
        destino = os.path.join(PASTAS["clipes"], nome_livre(PASTAS["clipes"], base + ".mp4"))
        montar = [ff, "-y", "-framerate", "%.4f" % fps,
                  "-i", os.path.join(prontos, "q%05d.jpg"),
                  "-ss", "%.3f" % ini, "-t", "%.3f" % (fim - ini), "-i", caminho,
                  "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "veryfast",
                  "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", destino]
        r = subprocess.run(montar, capture_output=True, stdin=subprocess.DEVNULL,
                           timeout=1800, creationflags=SEM_JANELA if os.name == "nt" else 0)
        if r.returncode != 0 or not os.path.isfile(destino):
            raise ValueError("não consegui montar o vídeo com o efeito")
        marca(status="pronto", pct=100,
              resultado={"nome": os.path.basename(destino), "gif": False,
                         "quadros": len(quadros),
                         "segundos": round(time.time() - comeco, 1)})
    except Exception as e:
        marca(status="erro", erro=str(e)[-300:] or "algo falhou")
    finally:
        shutil.rmtree(pasta, ignore_errors=True)

def ferramentas_video_aplicar(d):
    nome, caminho, efeito, ini, fim, meta = _video_pedido(d)
    gif = bool(d.get("gif"))
    if efeito == "nenhum" and not gif:
        raise ValueError("escolha um efeito, ou use o botão do GIF")
    jid = "%d" % int(time.time() * 1000)
    with VIDEO_TRAVA:
        VIDEO_JOBS[jid] = {"status": "começando", "pct": 0}
    threading.Thread(target=_video_job, daemon=True,
                     args=(jid, nome, caminho, efeito, ini, fim, meta,
                           d.get("texto"), gif)).start()
    return {"job": jid}

def ferramentas_video_status(jid):
    with VIDEO_TRAVA:
        job = dict(VIDEO_JOBS.get(str(jid)) or {})
    if not job:
        raise ValueError("trabalho não encontrado — feche e reabra o Painel uma vez")
    return job


# ---------- lote 78: remover fundo + melhorar imagem ----------
def _quadro_video(caminho, instante, destino):
    ff = shutil.which("ffmpeg")
    if not ff:
        raise ValueError("ffmpeg não encontrado neste PC")
    r = subprocess.run([ff, "-y", "-ss", "%.3f" % instante, "-i", caminho,
                        "-frames:v", "1", "-q:v", "3", destino],
                       capture_output=True, stdin=subprocess.DEVNULL, timeout=120,
                       creationflags=SEM_JANELA if os.name == "nt" else 0)
    if r.returncode != 0 or not os.path.isfile(destino):
        raise ValueError("não consegui tirar um quadro desse vídeo")
    return destino

def _cor_das_bordas(im):
    """Cor dominante das bordas/cantos: e o fundo provavel (tela verde, parede)."""
    w, h = im.size
    px = im.convert("RGB").load()
    amostras = []
    passo = max(1, min(w, h) // 40)
    for x in range(0, w, passo):
        amostras.append(px[x, 0]); amostras.append(px[x, h - 1])
    for y in range(0, h, passo):
        amostras.append(px[0, y]); amostras.append(px[w - 1, y])
    amostras.sort()
    return amostras[len(amostras) // 2]

def _mascara_grabcut(im):
    """Segmentacao local (OpenCV GrabCut): separa o assunto do fundo.
    Devolve imagem RGBA com fundo transparente, ou None sem OpenCV."""
    try:
        import cv2
        import numpy as np
    except Exception:
        return None
    rgb = im.convert("RGB")
    escala = min(1.0, 900 / max(rgb.size))
    pequena = rgb.resize((max(8, round(rgb.width * escala)),
                          max(8, round(rgb.height * escala)))) if escala < 1 else rgb
    arr = cv2.cvtColor(np.array(pequena), cv2.COLOR_RGB2BGR)
    mascara = np.zeros(arr.shape[:2], np.uint8)
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    mx = max(2, round(arr.shape[1] * 0.04)); my = max(2, round(arr.shape[0] * 0.04))
    cv2.grabCut(arr, mascara, (mx, my, arr.shape[1] - 2 * mx, arr.shape[0] - 2 * my),
                bgd, fgd, 4, cv2.GC_INIT_WITH_RECT)
    alfa = np.where((mascara == 2) | (mascara == 0), 0, 255).astype("uint8")
    alfa = cv2.GaussianBlur(alfa, (5, 5), 0)
    from PIL import Image
    alfa_im = Image.fromarray(alfa).resize(rgb.size)
    saida = rgb.convert("RGBA")
    saida.putalpha(alfa_im)
    return saida

def _sem_fundo_pil(im, tol=0.18):
    """Um toque: GrabCut quando da; senao, tira a cor das bordas (chroma)."""
    recorte = _mascara_grabcut(im)
    if recorte is not None:
        return recorte, "segmentação local (GrabCut)"
    from PIL import Image
    import numpy as np
    rgb = im.convert("RGB")
    cor = np.array(_cor_das_bordas(rgb), dtype=float)
    arr = np.array(rgb).astype(float)
    dist = np.sqrt(((arr - cor) ** 2).sum(axis=2)) / 441.0
    alfa = np.clip((dist - tol * 0.55) / max(0.05, tol * 0.9), 0, 1) * 255
    saida = rgb.convert("RGBA")
    saida.putalpha(Image.fromarray(alfa.astype("uint8")))
    return saida, "cor do fundo das bordas"

def _melhorar_pil(im, forte=False, ampliar=False):
    """Nitidez, menos ruido e cor/luz mais vivas. Nao inventa detalhe."""
    from PIL import Image, ImageEnhance, ImageFilter
    rgb = im.convert("RGB")
    try:
        import cv2
        import numpy as np
        arr = cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2BGR)
        arr = cv2.fastNlMeansDenoisingColored(arr, None, 6 if forte else 4, 6 if forte else 4, 7, 21)
        rgb = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB))
    except Exception:
        rgb = rgb.filter(ImageFilter.MedianFilter(3))
    rgb = ImageEnhance.Contrast(rgb).enhance(1.10 if forte else 1.06)
    rgb = ImageEnhance.Color(rgb).enhance(1.16 if forte else 1.10)
    rgb = ImageEnhance.Brightness(rgb).enhance(1.02)
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=2, percent=140 if forte else 95, threshold=2))
    if ampliar:
        novo = (min(2400, rgb.width * 2), min(2400, rgb.height * 2))
        rgb = rgb.resize(novo, Image.LANCZOS)
        rgb = rgb.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    return rgb

def ferramentas_foto_tratar(d):
    nome = os.path.basename(str(d.get("foto", "")))
    caminho = achar_foto(nome)
    if not caminho:
        raise ValueError("escolha uma foto primeiro")
    from PIL import Image
    modo = d.get("modo")
    im = Image.open(caminho)
    antes = _ferr_resultado(caminho)["url"]
    if modo == "fundo":
        saida, como = _sem_fundo_pil(im, float(d.get("tol") or 0.18))
        destino = _ferr_nome(os.path.splitext(nome)[0] + "-sem-fundo", ".png")
        saida.save(destino)
        r = _ferr_resultado(destino); r.update({"antes": antes, "como": como})
        return r
    if modo == "melhorar":
        saida = _melhorar_pil(im, bool(d.get("forte")), bool(d.get("ampliar")))
        destino = _ferr_nome(os.path.splitext(nome)[0] + "-melhorada", ".jpg")
        saida.save(destino, quality=93)
        r = _ferr_resultado(destino); r.update({"antes": antes, "como": "nitidez, menos ruído e cor/luz"})
        return r
    raise ValueError("modo invalido")

def _filtro_melhorar(forte, ampliar, meta):
    f = ["hqdn3d=3:2:5:4" if forte else "hqdn3d=2:1.5:4:3",
         "eq=contrast=%.2f:saturation=%.2f:brightness=0.01" % (1.10 if forte else 1.06, 1.16 if forte else 1.10),
         "unsharp=5:5:%.2f:5:5:0" % (1.1 if forte else 0.8)]
    if ampliar:
        f.append("scale=%d:%d:flags=lanczos" % (min(2160, meta["w"] * 2 // 2 * 2),
                                                min(3840, meta["h"] * 2 // 2 * 2)))
    return ",".join(f)

def _tratar_pedido(d):
    nome = os.path.basename(str(d.get("clipe", "")))
    caminho = os.path.join(PASTAS["clipes"], nome)
    if not nome.lower().endswith((".mp4", ".webm")) or not os.path.isfile(caminho):
        raise ValueError("clique num trecho ou num PiP primeiro")
    modo = d.get("modo")
    if modo not in ("fundo", "melhorar"):
        raise ValueError("modo invalido")
    meta = editor.info(caminho)
    if not meta.get("dur") or not meta.get("w"):
        raise ValueError("não consegui ler esse vídeo")
    ini = max(0.0, min(float(d.get("ini") or 0), meta["dur"] - 0.2))
    fim = max(ini + 0.2, min(float(d.get("fim") or meta["dur"]), meta["dur"]))
    return nome, caminho, modo, ini, fim, meta

def ferramentas_tratar_previa(d):
    nome, caminho, modo, ini, fim, meta = _tratar_pedido(d)
    from PIL import Image
    instante = ini + min(0.5, (fim - ini) / 2)
    antes = _quadro_video(caminho, instante, os.path.join(CONFERENCIA, "tratar-antes.jpg"))
    url_antes = "/conferencia/tratar-antes.jpg?t=%d" % int(time.time() * 1000)
    comeco = time.time()
    if modo == "fundo":
        im = Image.open(antes)
        cor = _cor_das_bordas(im)
        recorte, como = _sem_fundo_pil(im, float(d.get("tol") or 0.18))
        # previa sobre xadrez, para ver a transparencia de verdade
        fundo = Image.new("RGBA", recorte.size, (58, 56, 72, 255))
        fundo.alpha_composite(recorte)
        depois = os.path.join(CONFERENCIA, "tratar-depois.jpg")
        fundo.convert("RGB").save(depois, quality=88)
        fps = min(30.0, _video_fps(caminho))
        quadros = max(1, round((fim - ini) * fps))
        por_quadro = max(0.02, time.time() - comeco)
        return {"antes": url_antes,
                "depois": "/conferencia/tratar-depois.jpg?t=%d" % int(time.time() * 1000),
                "cor": "#%02X%02X%02X" % cor, "como": como, "quadros": quadros,
                "estimativa_chroma_seg": max(2, round((fim - ini) * 0.8 + 2)),
                "estimativa_pesado_seg": max(3, round(por_quadro * quadros / 2 + 2))}
    ff = shutil.which("ffmpeg")
    depois = os.path.join(CONFERENCIA, "tratar-depois.jpg")
    r = subprocess.run([ff, "-y", "-ss", "%.3f" % instante, "-i", caminho,
                        "-frames:v", "1", "-vf", _filtro_melhorar(bool(d.get("forte")), False, meta),
                        "-q:v", "3", depois],
                       capture_output=True, stdin=subprocess.DEVNULL, timeout=120,
                       creationflags=SEM_JANELA if os.name == "nt" else 0)
    if r.returncode != 0 or not os.path.isfile(depois):
        raise ValueError("não consegui melhorar esse quadro")
    return {"antes": url_antes,
            "depois": "/conferencia/tratar-depois.jpg?t=%d" % int(time.time() * 1000),
            "como": "nitidez, menos ruído e cor/luz — não inventa detalhe que não existe",
            "estimativa_seg": max(2, round((fim - ini) * (1.6 if d.get("ampliar") else 0.7) + 2))}

def _tratar_job(jid, nome, caminho, modo, ini, fim, meta, opcoes):
    def marca(**kw):
        with VIDEO_TRAVA:
            VIDEO_JOBS[jid].update(kw)
    comeco = time.time()
    pasta = os.path.join(CONFERENCIA, "tratar-" + jid)
    try:
        ff = shutil.which("ffmpeg")
        if not ff:
            raise ValueError("ffmpeg não encontrado neste PC")
        base = os.path.splitext(nome)[0]
        if modo == "melhorar":
            marca(status="melhorando a imagem", pct=10)
            destino = os.path.join(PASTAS["clipes"],
                                   nome_livre(PASTAS["clipes"], base + "-melhorado.mp4"))
            cmd = [ff, "-y", "-ss", "%.3f" % ini, "-t", "%.3f" % (fim - ini), "-i", caminho,
                   "-vf", _filtro_melhorar(bool(opcoes.get("forte")), bool(opcoes.get("ampliar")), meta),
                   "-map", "0:v", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast",
                   "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", destino]
            r = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL,
                               timeout=1800, creationflags=SEM_JANELA if os.name == "nt" else 0)
            if r.returncode != 0 or not os.path.isfile(destino):
                raise ValueError("não consegui melhorar esse trecho")
            marca(status="pronto", pct=100, resultado={
                "nome": os.path.basename(destino), "gif": False,
                "segundos": round(time.time() - comeco, 1)})
            return
        # remover fundo do video: webm com transparencia (alfa de verdade)
        destino = os.path.join(PASTAS["clipes"],
                               nome_livre(PASTAS["clipes"], base + "-sem-fundo.webm"))
        tol = max(0.01, min(0.6, float(opcoes.get("tol") or 0.18)))
        if not opcoes.get("pesado"):
            from PIL import Image
            quadro = _quadro_video(caminho, ini + min(0.5, (fim - ini) / 2),
                                   os.path.join(CONFERENCIA, "tratar-cor.jpg"))
            cor = opcoes.get("cor") or "#%02X%02X%02X" % _cor_das_bordas(Image.open(quadro))
            if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(cor)):
                cor = "#00FF00"
            marca(status="removendo o fundo (cor das bordas)", pct=10)
            filtro = "chromakey=0x%s:%.2f:0.08,format=yuva420p" % (cor[1:].upper(), tol)
            cmd = [ff, "-y", "-ss", "%.3f" % ini, "-t", "%.3f" % (fim - ini), "-i", caminho,
                   "-vf", filtro, "-map", "0:v", "-map", "0:a?",
                   "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "26",
                   "-deadline", "good", "-cpu-used", "4", "-auto-alt-ref", "0", "-c:a", "libopus", "-shortest", destino]
            r = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL,
                               timeout=1800, creationflags=SEM_JANELA if os.name == "nt" else 0)
            if r.returncode != 0 or not os.path.isfile(destino):
                raise ValueError("não consegui remover o fundo desse trecho")
        else:
            # pesado: segmentacao quadro a quadro (checkbox desligado por padrao)
            from PIL import Image
            shutil.rmtree(pasta, ignore_errors=True)
            crus = os.path.join(pasta, "crus"); prontos = os.path.join(pasta, "prontos")
            os.makedirs(crus); os.makedirs(prontos)
            fps = min(30.0, _video_fps(caminho))
            marca(status="tirando os quadros", pct=3)
            r = subprocess.run([ff, "-y", "-ss", "%.3f" % ini, "-t", "%.3f" % (fim - ini),
                                "-i", caminho, "-vf", "fps=%.3f,scale=720:-2" % fps,
                                os.path.join(crus, "q%05d.png")],
                               capture_output=True, stdin=subprocess.DEVNULL, timeout=1800,
                               creationflags=SEM_JANELA if os.name == "nt" else 0)
            quadros = sorted(os.listdir(crus)) if os.path.isdir(crus) else []
            if r.returncode != 0 or not quadros:
                raise ValueError("não consegui tirar os quadros desse trecho")
            if len(quadros) > 3600:
                raise ValueError("trecho longo demais para segmentação quadro a quadro — divida em pedaços")
            feitos = [0]
            def segmentar(q):
                with Image.open(os.path.join(crus, q)) as im:
                    recorte, _como = _sem_fundo_pil(im, tol)
                recorte.save(os.path.join(prontos, q))
                with VIDEO_TRAVA:
                    feitos[0] += 1
                    VIDEO_JOBS[jid].update(status="segmentando quadro a quadro",
                                           pct=5 + round(80 * feitos[0] / len(quadros)))
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=3) as pool:
                list(pool.map(segmentar, quadros))
            marca(status="montando o vídeo transparente", pct=88)
            cmd = [ff, "-y", "-framerate", "%.4f" % fps, "-i", os.path.join(prontos, "q%05d.png"),
                   "-ss", "%.3f" % ini, "-t", "%.3f" % (fim - ini), "-i", caminho,
                   "-map", "0:v", "-map", "1:a?", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p",
                   "-b:v", "0", "-crf", "26", "-deadline", "good", "-cpu-used", "4", "-auto-alt-ref", "0",
                   "-c:a", "libopus", "-shortest", destino]
            r = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL,
                               timeout=1800, creationflags=SEM_JANELA if os.name == "nt" else 0)
            if r.returncode != 0 or not os.path.isfile(destino):
                raise ValueError("não consegui montar o vídeo sem fundo")
        marca(status="pronto", pct=100, resultado={
            "nome": os.path.basename(destino), "gif": False, "transparente": True,
            "segundos": round(time.time() - comeco, 1)})
    except Exception as e:
        marca(status="erro", erro=str(e)[-300:] or "algo falhou")
    finally:
        shutil.rmtree(pasta, ignore_errors=True)

def ferramentas_tratar_aplicar(d):
    nome, caminho, modo, ini, fim, meta = _tratar_pedido(d)
    jid = "%d" % int(time.time() * 1000)
    with VIDEO_TRAVA:
        VIDEO_JOBS[jid] = {"status": "começando", "pct": 0}
    threading.Thread(target=_tratar_job, daemon=True,
                     args=(jid, nome, caminho, modo, ini, fim, meta, d)).start()
    return {"job": jid}

def pasta_downloads():
    return os.environ.get("SEUJEITO_DOWNLOADS") or os.path.join(
        os.path.expanduser("~"), "Downloads")


class H(http.server.BaseHTTPRequestHandler):
    def send(self, code, corpo, tipo="application/json", extras=None):
        if isinstance(corpo, (dict, list)):
            corpo = json.dumps(corpo).encode()
        elif isinstance(corpo, str):
            corpo = corpo.encode()
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        for nome, valor in (extras or {}).items():
            self.send_header(nome, valor)
        self.end_headers()
        self.wfile.write(corpo)

    def _coletor_cors(self):
        # So o coletor: a pagina que o Rafael abriu manda os enderecos das
        # fotos para este PC. Token do favorito valida quem mandou.
        return {"Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "POST, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type",
                "Access-Control-Allow-Private-Network": "true"}

    def do_OPTIONS(self):
        if urllib.parse.urlparse(self.path).path == "/api/coletor/fotos":
            return self.send(204, b"", "text/plain", self._coletor_cors())
        return self.send(404, {})

    def servir(self, pasta, nome, cache=False):
        # Subpastas seguras (ex.: conferencia/link-import/<token>/foto.jpg,
        # a previa do coletor) sem deixar sair da pasta servida.
        rel = urllib.parse.unquote(nome).replace("\\", "/").lstrip("/")
        destino = os.path.normpath(os.path.join(pasta, rel))
        base = os.path.normpath(pasta)
        if destino != base and not destino.startswith(base + os.sep):
            return self.send(404, "nao encontrado", "text/plain")
        self.arquivo(destino, cache)

    def arquivo(self, p, cache=False):
        if not os.path.isfile(p):
            return self.send(404, "nao encontrado", "text/plain")
        tipo = mimetypes.guess_type(p)[0] or "application/octet-stream"
        tam = os.path.getsize(p)
        if tam == 0:
            return self.send(200, b"", tipo)
        ini, fim, code = 0, tam - 1, 200
        m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                ini = int(m.group(1))
                if m.group(2):
                    fim = min(int(m.group(2)), tam - 1)
            else:
                ini = max(0, tam - int(m.group(2)))
            code = 206
        if ini > fim:
            return self.send(416, "intervalo invalido", "text/plain")
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(fim - ini + 1))
        if cache:
            self.send_header("Cache-Control", "public, max-age=604800")
        if code == 206:
            self.send_header("Content-Range", "bytes %d-%d/%d" % (ini, fim, tam))
        self.end_headers()
        try:
            with open(p, "rb") as f:
                f.seek(ini)
                resto = fim - ini + 1
                while resto > 0:
                    bloco = f.read(min(65536, resto))
                    if not bloco:
                        break
                    self.wfile.write(bloco)
                    resto -= len(bloco)
        except (ConnectionError, OSError):
            pass

    def eventos(self):
        """Conexao aberta (Server-Sent Events): avisa o navegador assim que algo muda."""
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        ultimo, espera = None, 0
        try:
            while True:
                atual = assinatura()
                if atual != ultimo:
                    ultimo, espera = atual, 0
                    self.wfile.write(b"data: mudou\n\n")
                    self.wfile.flush()
                elif espera >= 15:
                    espera = 0
                    self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
                with MUDOU:
                    MUDOU.wait(1.0)
                espera += 1
        except (ConnectionError, OSError):
            pass

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        p, q = u.path, urllib.parse.parse_qs(u.query)
        arg = lambda k: q.get(k, [""])[0]
        if p == "/":
            return self.servir(BASE, "painel.html")
        if p == "/api/eventos":
            return self.eventos()
        if p == "/api/estado":
            return self.send(200, {"pastas": PASTAS})
        if p == "/api/fotos":
            return self.send(200, listar("fotos", IMG_EXT))
        if p == "/api/prompts":
            return self.send(200, listar("prompts", (".txt",)))
        if p == "/api/prompt":
            texto = ler_texto(arg("n"))
            if texto is None:
                return self.send(404, {"erro": "arquivo nao encontrado"})
            return self.send(200, {"texto": texto})
        if p == "/api/clipes":
            return self.send(200, listar("clipes", (".mp4",), True))
        if p == "/api/musicas":
            return self.send(200, melhorias80.listar_musicas(sys.modules[__name__]))
        if p == "/api/musicas-seguras":
            return self.send(200, melhorias80.listar_musicas_seguras(sys.modules[__name__]))
        if p == "/api/flow/downloads":
            return self.send(200, assistente88.listar_downloads(pasta_downloads()))
        if p == "/api/chaves":
            return self.send(200, {"provedores": assistente88.estado_chaves(BASE),
                                   "selecionados": assistente88.selecionados(BASE)})
        if p == "/api/voz/estado":
            return self.send(200, voz89.estado())
        if p == "/api/vendas":
            return self.send(200, vendas90.listar(BASE))
        if p == "/api/vendas/exportar.csv":
            return self.send(200, vendas90.exportar_csv(BASE),
                             "text/csv; charset=utf-8",
                             {"Content-Disposition":
                              "attachment; filename=o-que-vende.csv"})
        if p == "/api/efeito3d/catalogo":
            return self.send(200, efeito3d92.catalogo())
        if p == "/api/efeito3d/lista":
            return self.send(200, efeito3d92.listar(PASTAS["clipes"]))
        if p == "/api/3d/blender":
            return self.send(200, importa3d.detectar_blender())
        if p == "/api/3d/blender/status":
            return self.send(200, importa3d.status_blender(arg("job")))
        if p == "/api/distribuicao":
            return self.send(200, distribuicao91.listar(BASE))
        if p == "/api/neuronios":
            return self.send(200, neuronios105.catalogo(BASE))
        if p == "/api/neuronios/estado":
            return self.send(200, neuronios105.estado())
        if p == "/api/neural/estado":
            return self.send(200, neural87.estado_gpu())
        if p == "/api/neural/sugestao":
            return self.send(200, neural87.sugestao(BASE, PROJETOS))
        if p == "/api/neural/buscar":
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            return self.send(200, neural87.buscar_midia(BASE, {
                "fotos": PASTAS["fotos"], "clipes": PASTAS["clipes"],
                "musicas": MUSICAS, "seguras": SEGURAS},
                (q.get("q") or [""])[0]))
        if p == "/api/coletor/token":
            return self.send(200, {"token": melhorias80.coletor_token(sys.modules[__name__]),
                                   "porta": PORT})
        if p == "/api/coletor/pendente":
            return self.send(200, melhorias80.coletor_pendente(sys.modules[__name__]))
        if p == "/api/circulos":
            try:
                return self.send(200, sorted(n for n in os.listdir(CIRCULOS) if n.lower().endswith((".jpg", ".jpeg", ".png"))))
            except OSError:
                return self.send(200, [])
        if p.startswith("/musicas/"):
            caminho = melhorias80.achar_audio(sys.modules[__name__], p[9:])
            if not caminho:
                return self.send(404, "nao encontrado", "text/plain")
            return self.arquivo(caminho)
        if p == "/api/editor/projetos":
            return self.send(200, editor.listar_projetos(PROJETOS))
        if p == "/api/editor/projeto":
            dados = editor.ler_projeto(PROJETOS, arg("n"))
            if dados is None:
                return self.send(404, {"erro": "projeto nao encontrado"})
            return self.send(200, dados)
        if p == "/editor.js":
            return self.servir(BASE, "editor.js")
        if p == "/api/editor/luts":
            return self.send(200, listar_luts())
        if p == "/api/editor/onda":
            nome = os.path.basename(arg("n"))
            caminho = (melhorias80.achar_audio(sys.modules[__name__], nome)
                       if arg("tipo") == "musica"
                       else os.path.join(PASTAS["clipes"], nome))
            if not nome or not os.path.isfile(caminho):
                return self.send(404, {"erro": "arquivo nao encontrado"})
            try:
                return self.send(200, forma_onda(caminho))
            except Exception as e:
                return self.send(500, {"erro": str(e)[-200:]})
        if p == "/api/editor/info":
            nome = os.path.basename(arg("n"))
            caminho = os.path.join(PASTAS["clipes"], nome)
            if not nome.lower().endswith((".mp4", ".webm")) or not os.path.isfile(caminho):
                return self.send(404, {"erro": "video nao encontrado"})
            return self.send(200, editor.info(caminho))
        if p == "/api/previa":
            foto = achar_foto(arg("foto"))
            if not foto:
                return self.send(404, {"erro": "foto nao encontrada"})
            try:
                est = estilo({k: arg(k) for k in ("forma", "borda_cor", "borda", "brilho", "contraste", "cor", "nitidez", "auto", "luz", "fundo", "redondo", "m_cima", "m_baixo", "m_esq", "m_dir")})
                destino = os.path.join(CONFERENCIA, "previa.png")
                acabamento.png_circulo(foto, destino, d=240, **est)
            except Exception as e:
                return self.send(500, {"erro": str(e)[-200:]})
            return self.send(200, {"url": "/conferencia/previa.png?t=%d" % int(time.time() * 1000)})
        if p == "/api/folha":
            nome = os.path.basename(arg("n"))
            video = os.path.join(PASTAS["clipes"], nome)
            if not nome.lower().endswith(".mp4") or not os.path.isfile(video):
                return self.send(404, {"erro": "video nao encontrado"})
            try:
                png = acabamento.folha(video, CONFERENCIA)
            except Exception as e:
                return self.send(500, {"erro": str(e)[-300:]})
            return self.send(200, {"url": "/conferencia/" + urllib.parse.quote(os.path.basename(str(png))) + "?t=%d" % os.path.getmtime(str(png))})
        if p.startswith("/conferencia/"):
            return self.servir(CONFERENCIA, p[13:])
        if p == "/api/jobs":
            return self.send(200, JOBS)
        if p == "/api/creditos":
            return self.send(200, creditos_porcentagem())
        if p == "/api/escolher":
            tipo = arg("tipo")
            if tipo in TITULOS:
                novo = escolher(TITULOS[tipo])
                if novo:
                    definir(tipo, novo)
            return self.send(200, {"ok": True})
        if p == "/api/definir":
            if not definir(arg("tipo"), arg("p")):
                return self.send(400, {"erro": "pasta nao encontrada"})
            return self.send(200, {"ok": True})
        if p == "/api/abrir":
            abrir_pasta_frente(PASTAS["clipes"])
            return self.send(200, {"ok": True})
        if p == "/api/sair":
            self.send(200, {"ok": True})
            threading.Thread(target=self.server.shutdown, daemon=True).start()
            return
        if p.startswith("/thumbs/"):
            nome = os.path.basename(urllib.parse.unquote(p[8:]))
            origem = os.path.join(PASTAS["fotos"], nome)
            if not nome.lower().endswith(IMG_EXT):
                return self.send(404, "nao encontrado", "text/plain")
            return self.arquivo(miniatura(origem, 240) or origem, True)
        if p.startswith("/poster/"):
            nome = os.path.basename(urllib.parse.unquote(p[8:]))
            mini = miniatura(os.path.join(PASTAS["clipes"], nome), 360, "0.5") if nome.lower().endswith(".mp4") else None
            if not mini:
                return self.send(404, "sem miniatura", "text/plain")
            return self.arquivo(mini, True)
        if p.startswith("/fotos/"):
            return self.servir(PASTAS["fotos"], p[7:])
        if p.startswith("/clipes/"):
            return self.servir(PASTAS["clipes"], p[8:])
        self.send(404, "nao encontrado", "text/plain")

    def do_POST(self):
        rota = urllib.parse.urlparse(self.path).path
        if rota not in ("/api/gerar", "/api/montar", "/api/ocr", "/api/enviar", "/api/photoscape", "/api/editor/exportar", "/api/editor/camada", "/api/editor/legenda", "/api/editor/salvar", "/api/editor/apagar", "/api/editor/extrair-audio", "/api/editor/gravar-audio", "/api/editor/exportar-mp3", "/api/voz/legenda", "/api/voz/limpar-previa", "/api/voz/narrar", "/api/voz/apagar", "/api/importar", "/api/ferramentas/ocr", "/api/ferramentas/imagem", "/api/ferramentas/colagem",
                   "/api/ferramentas/video-previa", "/api/ferramentas/video-aplicar",
                   "/api/ferramentas/video-status", "/api/editor/lut",
                   "/api/ferramentas/foto-tratar", "/api/ferramentas/tratar-previa",
                   "/api/ferramentas/tratar-aplicar",
                   "/api/importar-link/baixar", "/api/importar-links-diretos",
                   "/api/modelo-produto10s",
                   "/api/coletor/fotos", "/api/coletor/consumir",
                   "/api/musicas-seguras/gerar", "/api/neural/aprender",
                   "/api/neural/apagar-memoria", "/api/vendas/salvar",
                   "/api/vendas/apagar", "/api/vendas/importar",
                   "/api/vendas/apagar-memoria", "/api/distribuicao/gerar",
                   "/api/distribuicao/fila", "/api/distribuicao/postado",
                   "/api/distribuicao/apagar", "/api/3d/importar-zip", "/api/3d/importar-webm",
                   "/api/3d/importar-pasta", "/api/3d/blender/gerar",
                   "/api/3d/blender/cancelar", "/api/efeito3d/sugerir", "/api/efeito3d/estimar",
                   "/api/efeito3d/iniciar", "/api/efeito3d/quadro",
                   "/api/efeito3d/finalizar", "/api/efeito3d/cancelar", "/api/neural/melhor-foto",
                   "/api/neural/batidas", "/api/neural/enquadrar",
                   "/api/neural/enquadrar-aplicar", "/api/neural/conferir-fotos",
                   "/api/neural/igualar-luz", "/api/chaves",
                   "/api/assistente/gerar", "/api/assistente/prompts-picados", "/api/assistente/melhorar-capa",
                   "/api/flow/importar-download", "/api/longo/plano",
                   "/api/longo/iniciar", "/api/longo/status",
                   "/api/longo/cancelar", "/api/longo/regenerar",
                   "/api/neuronios/iniciar", "/api/neuronios/alternar",
                   "/api/neuronios/sentir", "/api/neuronios/antecipacao",
                   "/api/neuronios/movimento", "/api/neuronios/prompt-novo",
                   "/api/neuronios/intersecao"):
            return self.send(404, {})
        if rota in ("/api/chaves", "/api/assistente/gerar", "/api/assistente/prompts-picados",
                    "/api/assistente/melhorar-capa", "/api/flow/importar-download"):
            try:
                tam = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tam) or b"{}") if 0 < tam < 1048576 else {}
            except Exception:
                dados = {}
            if rota == "/api/chaves":
                if str(dados.get("acao") or "") == "selecionar":
                    return self.send(200, assistente88.selecionar_chave(
                        BASE, str(dados.get("provedor") or "")))
                return self.send(200, assistente88.salvar_chave(
                    BASE, str(dados.get("provedor") or ""), dados.get("chave")))
            if rota == "/api/assistente/prompts-picados":
                return self.send(200, assistente88.prompts_picados(BASE, dados))
            if rota == "/api/assistente/melhorar-capa":
                return self.send(200, assistente88.melhorar_capa(
                    BASE, dados, PASTAS["fotos"]))
            if rota == "/api/flow/importar-download":
                return self.send(200, assistente88.importar_download(
                    pasta_downloads(), PASTAS["clipes"], dados.get("nome")))
            return self.send(200, assistente88.gerar(BASE, dados))
        if rota.startswith("/api/neuronios/"):
            try:
                tam = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tam) or b"{}") if 0 < tam < 1048576 else {}
            except Exception:
                dados = {}
            if rota == "/api/neuronios/alternar":
                return self.send(200, neuronios105.alternar(
                    BASE, str(dados.get("id") or ""), bool(dados.get("ligado"))))
            if rota == "/api/neuronios/sentir":
                return self.send(200, neuronios105.sentir(
                    BASE, PASTAS, PROJETOS, MUSICAS, SEGURAS, dados))
            if rota == "/api/neuronios/antecipacao":
                return self.send(200, neuronios105.decidir_antecipacao(BASE, dados))
            if rota == "/api/neuronios/movimento":
                return self.send(200, neuronios105.registrar_movimento(BASE, dados))
            if rota == "/api/neuronios/prompt-novo":
                return self.send(200, neuronios105.salvar_prompt_novo(
                    BASE, str(dados.get("nome") or ""), str(dados.get("texto") or "")))
            if rota == "/api/neuronios/intersecao":
                return self.send(200, neuronios105.intersecao(
                    BASE, PASTAS, PROJETOS, MUSICAS, SEGURAS, dados))
            return self.send(200, neuronios105.iniciar(
                BASE, PASTAS, PROJETOS, MUSICAS, SEGURAS, dados))
        if rota.startswith("/api/longo/"):
            try:
                tam = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tam) or b"{}") if 0 < tam < 1048576 else {}
            except Exception:
                dados = {}
            eu = sys.modules[__name__]
            try:
                if rota == "/api/longo/plano":
                    return self.send(200, longo99.plano(eu, dados))
                if rota == "/api/longo/iniciar":
                    return self.send(200, longo99.iniciar(eu, dados))
                if rota == "/api/longo/status":
                    return self.send(200, longo99.status(eu, dados))
                if rota == "/api/longo/cancelar":
                    return self.send(200, longo99.cancelar(eu, dados))
                if rota == "/api/longo/regenerar":
                    return self.send(200, longo99.regenerar(eu, dados))
            except ValueError as e:
                return self.send(200, {"erro": str(e)})
            except Exception as e:
                return self.send(500, {"erro": str(e)[-200:]})
            return self.send(404, {})
        if rota.startswith("/api/voz/"):
            try:
                tam = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tam) or b"{}") if 0 < tam < 1048576 else {}
            except Exception:
                dados = {}
            if rota == "/api/voz/narrar":
                return self.send(200, voz89.narrar_windows(
                    dados.get("texto"), MUSICAS, str(dados.get("voz") or ""),
                    dados.get("velocidade", 0)))
            if rota == "/api/voz/apagar":
                return self.send(200, voz89.apagar_gerado(MUSICAS, dados.get("nome")))
            caminho = melhorias80.achar_audio(sys.modules[__name__], dados.get("musica"))
            if not caminho:
                return self.send(200, {"erro": "escolha a narração (bloco verde) primeiro"})
            if rota == "/api/voz/legenda":
                try:
                    desloc = max(0.0, min(600.0, float(dados.get("desloc") or 0)))
                except Exception:
                    desloc = 0.0
                return self.send(200, voz89.legenda_da_voz(
                    caminho, dados.get("texto"), desloc))
            if rota == "/api/voz/limpar-previa":
                return self.send(200, voz89.limpar_previa(
                    caminho, MUSICAS, dados.get("audio")))
            return self.send(404, {})
        if rota.startswith("/api/efeito3d/"):
            if rota == "/api/efeito3d/quadro":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                tam = int(self.headers.get("Content-Length", 0))
                bruto = self.rfile.read(tam) if 0 < tam <= 16777216 else b""
                return self.send(200, efeito3d92.quadro(
                    BASE, (q.get("sessao") or [""])[0],
                    (q.get("i") or ["-1"])[0], bruto))
            try:
                tam = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tam) or b"{}") if 0 < tam < 4194304 else {}
            except Exception:
                dados = {}
            if rota == "/api/efeito3d/sugerir":
                return self.send(200, efeito3d92.sugerir(dados))
            if rota == "/api/efeito3d/estimar":
                return self.send(200, efeito3d92.estimar(dados))
            if rota == "/api/efeito3d/iniciar":
                return self.send(200, efeito3d92.iniciar(BASE, dados))
            if rota == "/api/efeito3d/finalizar":
                return self.send(200, efeito3d92.finalizar(BASE, PASTAS["clipes"], dados))
            if rota == "/api/efeito3d/cancelar":
                return self.send(200, efeito3d92.cancelar(BASE, dados))
            return self.send(404, {})
        if rota.startswith("/api/3d/"):
            q3 = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            nome3 = (q3.get("nome") or [""])[0]
            fps3 = (q3.get("fps") or ["30"])[0]
            if rota in ("/api/3d/importar-zip", "/api/3d/importar-webm"):
                tam = int(self.headers.get("Content-Length", 0))
                if tam <= 0 or tam > 900 * 1024 * 1024:
                    return self.send(400, {"erro": "arquivo vazio ou maior que 900 MB"})
                dados3 = self.rfile.read(tam)
                if rota.endswith("importar-zip"):
                    return self.send(200, importa3d.importar_zip(
                        dados3, PASTAS["clipes"], nome3, fps3))
                return self.send(200, importa3d.importar_webm(
                    dados3, PASTAS["clipes"], nome3))
            try:
                tam = int(self.headers.get("Content-Length", 0))
                dados3 = json.loads(self.rfile.read(tam) or b"{}") if 0 < tam < 1048576 else {}
            except Exception:
                dados3 = {}
            if rota == "/api/3d/importar-pasta":
                return self.send(200, importa3d.importar_pasta(
                    dados3.get("caminho"), PASTAS["clipes"],
                    dados3.get("nome"), dados3.get("fps")))
            if rota == "/api/3d/blender/gerar":
                return self.send(200, importa3d.iniciar_blender(
                    BASE, PASTAS["clipes"], dados3))
            if rota == "/api/3d/blender/cancelar":
                return self.send(200, importa3d.cancelar_blender(dados3.get("job")))
            return self.send(404, {})
        if rota.startswith("/api/distribuicao/"):
            try:
                tam = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tam) or b"{}") if 0 < tam < 4194304 else {}
            except Exception:
                dados = {}
            if rota == "/api/distribuicao/gerar":
                return self.send(200, distribuicao91.gerar_pacote(BASE, PASTAS["clipes"], dados))
            if rota == "/api/distribuicao/fila":
                return self.send(200, distribuicao91.salvar_fila(BASE, dados))
            if rota == "/api/distribuicao/postado":
                return self.send(200, distribuicao91.marcar_postado(BASE, dados))
            if rota == "/api/distribuicao/apagar":
                return self.send(200, distribuicao91.apagar(BASE, dados.get("id")))
            return self.send(404, {})
        if rota.startswith("/api/vendas/"):
            try:
                tam = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tam) or b"{}") if 0 < tam < 4194304 else {}
            except Exception:
                dados = {}
            if rota == "/api/vendas/salvar":
                return self.send(200, vendas90.salvar(BASE, dados))
            if rota == "/api/vendas/apagar":
                return self.send(200, vendas90.apagar(BASE, dados.get("id")))
            if rota == "/api/vendas/importar":
                return self.send(200, vendas90.importar_csv(BASE, dados.get("texto")))
            if rota == "/api/vendas/apagar-memoria":
                return self.send(200, vendas90.apagar_memoria(BASE))
            return self.send(404, {})
        if rota.startswith("/api/neural/"):
            try:
                tam = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tam) or b"{}") if 0 < tam < 1048576 else {}
            except Exception:
                dados = {}
            if rota == "/api/neural/aprender":
                return self.send(200, neural87.aprender(BASE, dados))
            if rota == "/api/neural/apagar-memoria":
                return self.send(200, neural87.apagar_memoria(BASE))
            if rota == "/api/neural/melhor-foto":
                return self.send(200, neural87.melhor_foto(PASTAS["fotos"], dados.get("fotos")))
            if rota == "/api/neural/enquadrar":
                caminho = achar_foto(dados.get("foto"))
                if not caminho:
                    return self.send(200, {"erro": "foto nao encontrada"})
                return self.send(200, neural88.analisar_enquadramento(caminho))
            if rota == "/api/neural/enquadrar-aplicar":
                caminho = achar_foto(dados.get("foto"))
                if not caminho:
                    return self.send(200, {"erro": "foto nao encontrada"})
                return self.send(200, neural88.aplicar_enquadramento(
                    caminho, PASTAS["fotos"], dados.get("recorte")))
            if rota == "/api/neural/conferir-fotos":
                return self.send(200, neural88.conferir_fotos(
                    achar_foto, dados.get("fotos")))
            if rota == "/api/neural/igualar-luz":
                return self.send(200, neural88.igualar_luz(
                    achar_foto, PASTAS["fotos"], CONFERENCIA,
                    dados.get("fotos"), dados.get("referencia"),
                    dados.get("intensidade"), bool(dados.get("aplicar"))))
            if rota == "/api/neural/batidas":
                nome = os.path.basename(str(dados.get("musica") or ""))
                for pasta in (MUSICAS, SEGURAS, PASTAS["clipes"]):
                    caminho = os.path.join(pasta, nome)
                    if nome and os.path.isfile(caminho):
                        return self.send(200, neural87.batidas(caminho))
                return self.send(200, {"erro": "musica nao encontrada"})
        if rota == "/api/importar":
            return self.importar()
        if rota == "/api/editor/lut":
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            tam = int(self.headers.get("Content-Length", 0))
            if tam <= 0 or tam > 20 * 1024 * 1024:
                return self.send(400, {"erro": "arquivo vazio ou grande demais (max. 20 MB)"})
            try:
                return self.send(200, importar_lut(self.rfile.read(tam), q.get("n", [""])[0]))
            except ValueError as e:
                return self.send(400, {"erro": str(e)})
        if rota in ("/api/ferramentas/ocr", "/api/ferramentas/imagem"):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            arg = lambda k: q.get(k, [""])[0]
            tam = int(self.headers.get("Content-Length", 0))
            if tam <= 0 or tam > 80 * 1024 * 1024:
                return self.send(400, {"erro": "arquivo vazio ou grande demais (máx. 80 MB)"})
            dados = self.rfile.read(tam)
            try:
                if rota.endswith("/ocr"):
                    return self.send(200, ferramentas_ocr(dados, arg("n")))
                return self.send(200, ferramentas_imagem(dados, arg("n"), arg("modo"),
                                                         arg("fmt"), arg("largura"), arg("texto")))
            except ValueError as e:
                return self.send(400, {"erro": str(e)})
            except Exception as e:
                return self.send(500, {"erro": str(e)[-200:]})
        if rota == "/api/enviar":
            return self.enviar()
        if rota == "/api/editor/gravar-audio":
            dados = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            if not dados:
                return self.send(400, {"erro": "gravacao vazia"})
            ff = shutil.which("ffmpeg")
            if not ff:
                return self.send(500, {"erro": "ffmpeg nao encontrado"})
            nome = "gravacao_%s.mp3" % time.strftime("%Y%m%d-%H%M%S")
            tmp = os.path.join(MUSICAS, nome + ".webm")
            destino = os.path.join(MUSICAS, nome)
            with open(tmp, "wb") as f:
                f.write(dados)
            r = subprocess.run([ff, "-y", "-i", tmp, "-vn", "-codec:a", "libmp3lame", "-q:a", "2", destino],
                               capture_output=True, stdin=subprocess.DEVNULL, timeout=120)
            try:
                os.remove(tmp)
            except OSError:
                pass
            if r.returncode != 0 or not os.path.isfile(destino):
                return self.send(500, {"erro": "nao consegui converter a gravacao"})
            return self.send(200, {"nome": nome})
        if rota == "/api/coletor/fotos":
            # So do proprio PC, corpo pequeno, token do favorito.
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                return self.send(403, {"erro": "coletor só aceita do próprio PC"},
                                 extras=self._coletor_cors())
            tam = int(self.headers.get("Content-Length", 0))
            if tam <= 0 or tam > 64 * 1024:
                return self.send(400, {"erro": "pedido vazio ou grande demais"},
                                 extras=self._coletor_cors())
            try:
                d = json.loads(self.rfile.read(tam) or "{}")
                r = melhorias80.coletor_receber(sys.modules[__name__], d)
                return self.send(200, r, extras=self._coletor_cors())
            except ValueError as e:
                return self.send(400, {"erro": str(e)}, extras=self._coletor_cors())
            except Exception as e:
                return self.send(500, {"erro": str(e)[-200:]},
                                 extras=self._coletor_cors())
        try:
            d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or "{}")
        except ValueError:
            return self.send(400, {"erro": "pedido invalido"})
        if rota == "/api/coletor/consumir":
            return self.send(200, melhorias80.coletor_consumir(sys.modules[__name__], d))
        if rota in ("/api/ferramentas/video-previa", "/api/ferramentas/video-aplicar",
                    "/api/ferramentas/video-status", "/api/ferramentas/foto-tratar",
                    "/api/ferramentas/tratar-previa", "/api/ferramentas/tratar-aplicar"):
            try:
                if rota.endswith("video-previa"):
                    return self.send(200, ferramentas_video_previa(d))
                if rota.endswith("video-aplicar"):
                    return self.send(200, ferramentas_video_aplicar(d))
                if rota.endswith("foto-tratar"):
                    return self.send(200, ferramentas_foto_tratar(d))
                if rota.endswith("tratar-previa"):
                    return self.send(200, ferramentas_tratar_previa(d))
                if rota.endswith("tratar-aplicar"):
                    return self.send(200, ferramentas_tratar_aplicar(d))
                return self.send(200, ferramentas_video_status(d.get("job")))
            except ValueError as e:
                return self.send(400, {"erro": str(e)})
            except Exception as e:
                return self.send(500, {"erro": str(e)[-200:]})
        if rota in ("/api/importar-link/baixar",
                    "/api/importar-links-diretos",
                    "/api/modelo-produto10s", "/api/musicas-seguras/gerar"):
            try:
                eu = sys.modules[__name__]
                if rota == "/api/importar-link/baixar":
                    return self.send(200, melhorias80.importar_link_baixar(eu, d))
                if rota == "/api/importar-links-diretos":
                    return self.send(200, melhorias80.importar_links_diretos(eu, d))
                if rota == "/api/modelo-produto10s":
                    return self.send(200, melhorias80.modelo_produto10s(eu, d))
                return self.send(200, melhorias80.gerar_musicas_seguras(eu))
            except ValueError as e:
                return self.send(400, {"erro": str(e)})
            except Exception as e:
                return self.send(500, {"erro": str(e)[-200:]})
        if rota == "/api/ferramentas/colagem":
            try:
                return self.send(200, ferramentas_colagem(d.get("fotos")))
            except ValueError as e:
                return self.send(400, {"erro": str(e)})
            except Exception as e:
                return self.send(500, {"erro": str(e)[-200:]})
        if rota == "/api/editor/extrair-audio":
            clipe = os.path.basename(str(d.get("clipe", "")))
            origem = os.path.join(PASTAS["clipes"], clipe)
            if not clipe.lower().endswith(".mp4") or not os.path.isfile(origem):
                return self.send(400, {"erro": "video nao encontrado"})
            ff = shutil.which("ffmpeg")
            if not ff:
                return self.send(500, {"erro": "ffmpeg nao encontrado"})
            nome = os.path.splitext(clipe)[0] + "_audio.mp3"
            destino = os.path.join(MUSICAS, nome)
            n = 2
            while os.path.exists(destino):
                nome = "%s_audio%d.mp3" % (os.path.splitext(clipe)[0], n)
                destino = os.path.join(MUSICAS, nome)
                n += 1
            r = subprocess.run([ff, "-y", "-i", origem, "-vn", "-codec:a", "libmp3lame", "-q:a", "2", destino],
                               capture_output=True, stdin=subprocess.DEVNULL, timeout=300)
            if r.returncode != 0 or not os.path.isfile(destino):
                return self.send(500, {"erro": "esse video nao tem audio para extrair"})
            return self.send(200, {"nome": nome})
        if rota == "/api/editor/exportar-mp3":
            try:
                return self.send(200, editor.exportar_mp3(d, PASTAS["clipes"], achar_foto, [MUSICAS, SEGURAS], LUTS))
            except ValueError as e:
                return self.send(400, {"erro": str(e)})
            except Exception as e:
                return self.send(500, {"erro": str(e)[-200:]})
        if rota == "/api/editor/salvar":
            try:
                nome = editor.salvar_projeto(PROJETOS, d.get("nome"), d.get("projeto"), bool(d.get("auto")))
            except ValueError as e:
                return self.send(400, {"erro": str(e)})
            return self.send(200, {"nome": nome})
        if rota == "/api/editor/apagar":
            return self.send(200, {"ok": editor.apagar_projeto(PROJETOS, d.get("nome"))})
        if rota == "/api/editor/legenda":
            nome = editor.png_legenda_previa(d.get("texto"), d.get("estilo"), d.get("aspecto"), CONFERENCIA)
            return self.send(200, {"url": "/conferencia/" + nome})
        if rota == "/api/editor/camada":
            try:
                nome = editor.png_previa(d.get("camada"), d.get("aspecto"), achar_foto, PASTAS["clipes"], CONFERENCIA)
            except ValueError as e:
                return self.send(400, {"erro": str(e)})
            return self.send(200, {"url": "/conferencia/" + nome})
        if rota == "/api/editor/exportar":
            try:
                proj = editor.validar(d, PASTAS["clipes"], achar_foto, [MUSICAS, SEGURAS], LUTS)
            except ValueError as e:
                return self.send(400, {"erro": str(e)})
            novo_job("Editor (%d trechos)" % len(proj["segmentos"]), proj["total"], job_editor, proj, q=proj["aspecto"])
            return self.send(200, {"ok": True})
        if rota == "/api/photoscape":
            erro = abrir_photoscape()
            return self.send(200, {"erro": erro} if erro else {"ok": True})
        if rota == "/api/ocr":
            novo_job("Separar fotos (OCR)", 0, job_ocr)
            return self.send(200, {"ok": True})
        if rota == "/api/montar":
            return self.montar(d)
        if d.get("refs"):
            return self.gerar_ref(d)
        img = str(d.get("url", "")).strip()
        if img:
            if not img.startswith("https://"):
                return self.send(400, {"erro": "o link precisa comecar com https://"})
        else:
            img = os.path.join(PASTAS["fotos"], os.path.basename(str(d.get("foto", ""))))
            if not os.path.isfile(img):
                return self.send(400, {"erro": "escolha uma foto ou cole um link"})
        prompt = re.sub(r'[&|<>^%"]', " ", str(d.get("prompt", "")))
        prompt = re.sub(r"\s+", " ", prompt).strip()
        if not prompt:
            return self.send(400, {"erro": "escreva o prompt de movimento"})
        q = d.get("q") if d.get("q") in ("360p", "540p", "720p", "1080p") else "540p"
        try:
            dur = max(1, min(15, int(d.get("d", 5))))
        except (TypeError, ValueError):
            dur = 5
        trat = d.get("trat") if d.get("trat") in ("cortar", "caber") else "nao"
        fim = d.get("fim") if d.get("fim") in ("720", "1080") else "nao"
        j = {"nome": os.path.basename(img.split("?")[0]), "status": "rodando", "msg": "na fila",
             "img": img, "prompt": prompt, "q": q, "d": dur, "trat": trat, "fim": fim,
             "audio": "nao" if d.get("audio") == "nao" else "sim"}
        JOBS.append(j)
        notificar()
        threading.Thread(target=job, args=(j,), daemon=True).start()
        self.send(200, {"ok": True})

    def gerar_ref(self, d):
        lista = d.get("refs") if isinstance(d.get("refs"), list) else []
        refs = [os.path.join(PASTAS["fotos"], os.path.basename(str(n))) for n in lista[:10]]
        if not refs or not all(os.path.isfile(r) for r in refs):
            return self.send(400, {"erro": "escolha de 1 a 10 fotos de referencia"})
        prompt = re.sub(r'[&|<>^%"]', " ", str(d.get("prompt", "")))
        prompt = re.sub(r"\s+", " ", prompt).strip()
        if not prompt:
            return self.send(400, {"erro": "escreva o prompt de movimento"})
        q = d.get("q") if d.get("q") in ("360p", "540p", "720p", "1080p") else "540p"
        try:
            dur = max(1, min(15, int(d.get("d", 5))))
        except (TypeError, ValueError):
            dur = 5
        fim = d.get("fim") if d.get("fim") in ("720", "1080") else "nao"
        j = {"nome": "%d fotos de referencia" % len(refs), "status": "rodando", "msg": "na fila", "img": refs[0],
             "refs": refs, "prompt": prompt, "q": q, "d": dur, "trat": "nao", "fim": fim,
             "audio": "nao" if d.get("audio") == "nao" else "sim"}
        JOBS.append(j)
        notificar()
        threading.Thread(target=job, args=(j,), daemon=True).start()
        self.send(200, {"ok": True})

    def importar(self):
        """Recebe o arquivo cru (video ou musica) e guarda na pasta certa.
        Video que nao e .mp4 vira .mp4; audio fora de mp3/m4a/wav vira .mp3."""
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        nome = os.path.basename(q.get("n", ["arquivo"])[0])
        ext = os.path.splitext(nome)[1].lower()
        if ext in IMG_EXT:
            tipo, pasta, ext_final = "foto", PASTAS["fotos"], ext
        elif ext in VIDEO_EXT:
            tipo, pasta, ext_final = "video", PASTAS["clipes"], ".mp4"
        elif ext in AUDIO_EXT:
            tipo, pasta = "audio", MUSICAS
            ext_final = ext if ext in (".mp3", ".m4a", ".wav") else ".mp3"
        else:
            return self.send(400, {"erro": "esse tipo de arquivo nao entra: " + (ext or nome)})
        tam = int(self.headers.get("Content-Length", 0))
        if tam <= 0 or tam > 2_000_000_000:
            return self.send(400, {"erro": "arquivo vazio ou maior que 2 GB"})
        os.makedirs(pasta, exist_ok=True)
        final = nome_livre(pasta, os.path.splitext(nome)[0] + ext_final)
        destino = os.path.join(pasta, final)
        tmp = destino + ".parte"
        restante = tam
        with open(tmp, "wb") as f:
            while restante > 0:
                bloco = self.rfile.read(min(1024 * 1024, restante))
                if not bloco:
                    break
                f.write(bloco); restante -= len(bloco)
        if restante > 0:
            try: os.remove(tmp)
            except OSError: pass
            return self.send(400, {"erro": "o envio cortou no meio, tenta de novo"})
        if ext == ext_final:
            os.replace(tmp, destino)
        else:
            ff = shutil.which("ffmpeg")
            if not ff:
                os.remove(tmp)
                return self.send(500, {"erro": "ffmpeg nao encontrado para converter"})
            if tipo == "video":
                cmd = [ff, "-y", "-i", tmp, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                       "-c:a", "aac", "-movflags", "+faststart", destino]
            else:
                cmd = [ff, "-y", "-i", tmp, "-vn", "-codec:a", "libmp3lame", "-q:a", "2", destino]
            r = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL, timeout=1800)
            try: os.remove(tmp)
            except OSError: pass
            if r.returncode != 0 or not os.path.isfile(destino):
                return self.send(500, {"erro": "nao consegui converter esse arquivo"})
        resposta = {"nome": final, "tipo": tipo}
        if tipo == "foto":
            # lote 81: tratar com ffmpeg antes de usar (original em originais/)
            try:
                trat = melhorias80.tratar_arquivo_importado(
                    sys.modules[__name__], destino, pasta)
                final = trat["nome"]; destino = os.path.join(pasta, final)
                resposta.update({"nome": final, "original": trat["original"],
                                 "tratamentos": trat["tratamentos"]})
            except Exception as e:
                resposta["tratar_erro"] = str(e)[-160:]
        if tipo == "foto" and q.get("melhorar", ["0"])[0] == "1":
            # lote 80: melhorar na importacao, original preservada ao lado
            try:
                from PIL import Image
                im = Image.open(destino)
                melhor = _melhorar_pil(im, False, q.get("ampliar", ["0"])[0] == "1")
                nome_m = nome_livre(pasta, re.sub(r" \(\d+\)$", "", os.path.splitext(final)[0]) + "-melhorada.jpg")
                melhor.save(os.path.join(pasta, nome_m), quality=93)
                resposta["melhorada"] = nome_m
            except Exception as e:
                resposta["melhorar_erro"] = str(e)[-160:]
        return self.send(200, resposta)

    def enviar(self):
        import io
        from PIL import Image
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        nome = os.path.basename(q.get("n", ["foto"])[0])
        tam = int(self.headers.get("Content-Length", 0))
        if tam <= 0 or tam > 25 * 1024 * 1024:
            return self.send(400, {"erro": "arquivo vazio ou maior que 25 MB"})
        dados = self.rfile.read(tam)
        try:
            img = Image.open(io.BytesIO(dados)).convert("RGB")
        except Exception:
            return self.send(400, {"erro": "isso nao parece uma imagem valida"})
        final = (re.sub(r"[^\w\-]+", "_", os.path.splitext(nome)[0]).strip("_")[:40] or "foto") + ".jpg"
        img.save(os.path.join(CIRCULOS, final), "JPEG", quality=92)
        self.send(200, {"nome": final})

    def montar(self, d):
        pasta = PASTAS["clipes"]
        clipes = [os.path.basename(str(c)) for c in d.get("clipes", []) if str(c).lower().endswith(".mp4")]
        if not clipes or not all(os.path.isfile(os.path.join(pasta, c)) for c in clipes):
            return self.send(400, {"erro": "escolha pelo menos um video"})
        try:
            seg = max(1.0, min(8.0, float(d.get("seg", 3.5))))
        except (TypeError, ValueError):
            seg = 3.5
        cfg = {"clipes": [os.path.join(pasta, c) for c in clipes], "segundos_por_clipe": seg,
               "saida": os.path.join(pasta, "final_%d.mp4" % int(time.time() * 1000))}
        for k in ("gancho", "faixa"):
            t = str(d.get(k, "")).strip()[:80]
            if t:
                cfg[k] = t
        tam = [t.strip()[:4] for t in str(d.get("tamanhos", "")).split(",") if t.strip()][:5]
        if tam:
            cfg["tamanhos"] = tam
        foto = achar_foto(d.get("circulo", ""))
        if foto:
            try:
                ini, dur = float(d.get("inicio", 3)), float(d.get("duracao", 1.5))
            except (TypeError, ValueError):
                ini, dur = 3.0, 1.5
            cfg["circulos"] = [{"foto": foto, "inicio": max(0, ini), "duracao": max(0.5, min(4, dur)), "estilo": estilo(d)}]
        mus = os.path.join(MUSICAS, os.path.basename(str(d.get("musica", ""))))
        if d.get("musica") and os.path.isfile(mus):
            cfg["musica"] = mus
        objs = validar_objetos(d.get("objetos"))
        if objs:
            cfg["objetos"] = objs
        novo_job("Montagem 9:16 (%d clipes)" % len(clipes), round(seg * len(clipes), 1), job_montar, cfg)
        self.send(200, {"ok": True})

    def log_message(self, *a):
        pass


def aviso(texto):
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, texto, "Painel de Videos", 0x10)
    except Exception:
        print(texto)


def main():
    if not PIX:
        print("Aviso: CLI de geracao de video nao encontrado neste PC. "
              "O editor abre normalmente; gerar com IA fica indisponivel "
              "ate instalar o programa oficial do provedor e conectar "
              "a sua conta/chave.")
    carregar()
    try:
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H)
    except OSError:
        if "--abrir" in sys.argv:
            webbrowser.open(URL)
        return
    print("Painel rodando em %s (feche esta janela para parar)" % URL)
    if "--abrir" in sys.argv:
        threading.Timer(1, lambda: webbrowser.open(URL)).start()
    srv.serve_forever()
    srv.server_close()


if __name__ == "__main__":
    main()
