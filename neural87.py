"""Lote 87: primeira fase neural leve + uso basico da placa de video.

Tudo local e leve (CPU): memoria dos padroes do Rafael, busca na midia
por nome/cor/texto da foto, melhor foto por nitidez e batidas da musica.
A placa (GeForce 210) entra so na previa do navegador (WebGL); aqui so
detectamos o que ela e, sem prometer CUDA/NVENC que ela nao tem.
"""
import json, os, re, shutil, subprocess, time, unicodedata
from collections import Counter

SEM_JANELA = 0x08000000
_cache_gpu = None


def _norm(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c))


# ---------------- placa de video ----------------
def estado_gpu():
    global _cache_gpu
    if _cache_gpu:
        return _cache_gpu
    info = {"nome": "", "memoria_mb": 0, "driver": "", "nvenc": False,
            "cuda": False, "resumo": ""}
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-CimInstance Win32_VideoController | Select-Object -First 1 "
             "Name,AdapterRAM,DriverVersion | ConvertTo-Json -Compress"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            stdin=subprocess.DEVNULL, creationflags=SEM_JANELA, timeout=30)
        d = json.loads((r.stdout or "{}").strip() or "{}")
        info["nome"] = str(d.get("Name") or "")
        info["memoria_mb"] = int((d.get("AdapterRAM") or 0) / 1048576)
        info["driver"] = str(d.get("DriverVersion") or "")
    except Exception:
        pass
    nome = info["nome"].lower()
    # GeForce 210 (2009): sem NVENC (nasceu na serie 600) e sem CUDA util
    # para IA; o ffmpeg lista os nomes, mas o encoder falha ao abrir.
    info["nvenc"] = bool(re.search(r"gtx|rtx|quadro", nome)) and "210" not in nome
    info["resumo"] = (
        "A placa ajuda na prévia suave (desenho acelerado no navegador). "
        "Ela nao tem o bloco de exportar rapido (NVENC) nem forca para IA "
        "pesada: exportar e gerar continuam no processador, como hoje.")
    _cache_gpu = info
    return info


# ---------------- memoria do jeito dele ----------------
def _memoria_path(base):
    return os.path.join(base, "memoria-jeito.json")


def _ler_memoria(base):
    try:
        with open(_memoria_path(base), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _salvar_memoria(base, d):
    with open(_memoria_path(base), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def aprender(base, dados):
    """Guarda contagem dos textos que ele usou. So no PC dele."""
    mem = _ler_memoria(base)
    for campo in ("gancho", "fecho", "leg1", "leg2", "leg3", "nome",
                  "beneficio", "musica"):
        v = str((dados or {}).get(campo) or "").strip()[:140]
        if len(v) < 3:
            continue
        caixa = mem.setdefault(campo, {})
        caixa[v] = int(caixa.get(v, 0)) + 1
    mem["atualizado"] = time.strftime("%Y-%m-%d %H:%M")
    _salvar_memoria(base, mem)
    return {"ok": True}


def apagar_memoria(base):
    try:
        os.remove(_memoria_path(base))
    except OSError:
        pass
    try:
        os.remove(os.path.join(base, ".neural-cache.json"))
    except OSError:
        pass
    return {"ok": True}


def _mais_usado(caixa):
    if not isinstance(caixa, dict) or not caixa:
        return ""
    return max(caixa.items(), key=lambda kv: kv[1])[0]


def sugestao(base, projetos_dir):
    """Sugestao editavel: memoria dele + o que ja aparece nos projetos."""
    mem = _ler_memoria(base)
    cont = {c: Counter(mem.get(c) or {}) for c in
            ("gancho", "fecho", "leg1", "leg2", "leg3", "nome", "beneficio")}
    produtos = Counter()
    try:
        nomes = [n for n in os.listdir(projetos_dir) if n.endswith(".json")]
    except OSError:
        nomes = []
    for nome in nomes[:60]:
        try:
            with open(os.path.join(projetos_dir, nome), encoding="utf-8-sig") as f:
                p = json.load(f)
        except Exception:
            continue
        prod = p.get("produto") or {}
        if prod.get("nome"):
            produtos[str(prod["nome"])[:80]] += 1
        for c in p.get("camadas") or []:
            if c.get("tipo") == "texto" and c.get("texto"):
                campo = "gancho" if float(c.get("t0") or 0) < 4 else "fecho"
                cont[campo][str(c["texto"])[:140]] += 1
        for i, leg in enumerate((p.get("legendas") or [])[:3]):
            if leg.get("texto"):
                cont["leg%d" % (i + 1)][str(leg["texto"])[:140]] += 1
    sug = {c: (_mais_usado(dict(cont[c])) if cont[c] else "") for c in cont}
    sug["produtos"] = [n for n, _ in produtos.most_common(5)]
    sug["tem_memoria"] = bool(mem)
    return sug


# ---------------- busca inteligente na midia ----------------
CORES = {
    "vermelho": (200, 40, 40), "rosa": (235, 130, 170), "marsala": (130, 40, 55),
    "azul": (50, 90, 200), "marinho": (25, 40, 90), "verde": (50, 160, 80),
    "amarelo": (235, 200, 60), "laranja": (235, 130, 40), "roxo": (140, 80, 200),
    "preto": (25, 25, 25), "branco": (240, 240, 240), "cinza": (130, 130, 130),
    "marrom": (120, 80, 50), "bege": (215, 195, 165),
}


def _cor_dominante(caminho):
    try:
        from PIL import Image
        im = Image.open(caminho).convert("RGB")
        im.thumbnail((48, 48))
        px = list(im.getdata())
        # ignora quase-branco de fundo de anuncio quando ha cor de verdade
        vivos = [p for p in px if max(p) - min(p) > 35 and max(p) < 245]
        amostra = vivos or px
        r = sum(p[0] for p in amostra) / len(amostra)
        g = sum(p[1] for p in amostra) / len(amostra)
        b = sum(p[2] for p in amostra) / len(amostra)
        melhor, dist = "", 1e9
        for nome, (cr, cg, cb) in CORES.items():
            d = (r - cr) ** 2 + (g - cg) ** 2 + (b - cb) ** 2
            if d < dist:
                melhor, dist = nome, d
        return melhor
    except Exception:
        return ""


def _cache(base):
    try:
        with open(os.path.join(base, ".neural-cache.json"), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _ocr_foto(caminho):
    tess = shutil.which("tesseract")
    if not tess:
        return ""
    try:
        r = subprocess.run([tess, caminho, "stdout", "-l", "por+eng",
                            "--psm", "11"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace",
                           stdin=subprocess.DEVNULL,
                           creationflags=SEM_JANELA, timeout=20)
        return re.sub(r"\s+", " ", r.stdout or "").strip()[:300]
    except Exception:
        return ""


def buscar_midia(base, pastas, termo):
    """pastas: dict rotulo->caminho. Busca por nome, cor, tipo e texto da foto."""
    termo_n = _norm(termo).strip()
    palavras = [p for p in termo_n.split() if len(p) > 1]
    cache = _cache(base)
    mudou = False
    resultados = []
    exts = {".jpg": "foto", ".jpeg": "foto", ".png": "foto", ".webp": "foto",
            ".mp4": "video", ".mov": "video", ".webm": "video",
            ".mp3": "audio", ".wav": "audio", ".m4a": "audio"}
    for rotulo, pasta in pastas.items():
        try:
            nomes = os.listdir(pasta)
        except OSError:
            continue
        for nome in nomes[:400]:
            caminho = os.path.join(pasta, nome)
            if not os.path.isfile(caminho):
                continue
            tipo = exts.get(os.path.splitext(nome)[1].lower())
            if not tipo:
                continue
            st = os.stat(caminho)
            chave = "%s|%d|%d" % (caminho, st.st_mtime_ns, st.st_size)
            meta = cache.get(chave)
            if meta is None:
                meta = {"cor": _cor_dominante(caminho) if tipo == "foto" else "",
                        "texto": ""}
                cache[chave] = meta
                mudou = True
            alvo = _norm("%s %s %s %s" % (nome, tipo, meta.get("cor", ""),
                                          meta.get("texto", "")))
            pontos = sum(2 if p in _norm(nome) else 1 for p in palavras
                         if p in alvo)
            # texto dentro da foto: so le (OCR) se ainda nao casou e e foto
            if palavras and pontos == 0 and tipo == "foto" and not meta.get("ocr_feito"):
                meta["texto"] = _ocr_foto(caminho)
                meta["ocr_feito"] = True
                mudou = True
                alvo = _norm("%s %s" % (alvo, meta["texto"]))
                pontos = sum(1 for p in palavras if p in alvo)
            if not palavras or pontos:
                resultados.append({
                    "nome": nome, "tipo": tipo, "pasta": rotulo,
                    "cor": meta.get("cor", ""), "pontos": pontos,
                    "data": time.strftime("%d/%m/%Y", time.localtime(st.st_mtime)),
                    "texto": (meta.get("texto") or "")[:80]})
    if mudou:
        try:
            with open(os.path.join(base, ".neural-cache.json"), "w",
                      encoding="utf-8") as f:
                json.dump(cache, f, ensure_ascii=False)
        except OSError:
            pass
    resultados.sort(key=lambda r: (-r["pontos"], r["nome"].lower()))
    return {"resultados": resultados[:40]}


# ---------------- melhor foto ----------------
def melhor_foto(pasta_fotos, nomes):
    """Nitidez + luz equilibrada; rosto visivel ganha um empurrao.

    Lote 102: com o detector leve (neural88, YuNet local) a foto com
    rosto visivel recebe ate +35% na nota, conforme o tamanho do
    rosto; nitidez e luz continuam mandando (foto borrada com rosto
    nao passa na frente de foto nitida). Sem detector, vale o de
    sempre: so nitidez e luz.
    """
    try:
        import numpy as np
        from PIL import Image
    except Exception:
        return {"erro": "sem Pillow/NumPy neste Python"}
    avaliadas = []
    for nome in (nomes or [])[:24]:
        caminho = os.path.join(pasta_fotos, os.path.basename(str(nome)))
        if not os.path.isfile(caminho):
            continue
        try:
            im = Image.open(caminho).convert("L")
            im.thumbnail((360, 360))
            a = np.asarray(im, dtype="float32")
            lap = (-4 * a[1:-1, 1:-1] + a[:-2, 1:-1] + a[2:, 1:-1]
                   + a[1:-1, :-2] + a[1:-1, 2:])
            nitidez = float(lap.var())
            luz = float(a.mean())
            # luz boa fica no meio; escuro/estourado perde ponto
            nota_luz = max(0.0, 1.0 - abs(luz - 135) / 135)
            rostos = []
            try:
                import neural88
                rostos = neural88._rostos_haar(caminho)
            except Exception:
                rostos = []
            maior = max([r["w"] * r["h"] for r in rostos], default=0.0)
            empurrao = 1.0 + 0.35 * min(1.0, maior / 0.08)
            avaliadas.append({"nome": os.path.basename(caminho),
                              "nitidez": round(nitidez, 1),
                              "luz": round(luz),
                              "rostos": len(rostos),
                              "rosto_area": round(maior * 100, 1),
                              "nota": round(nitidez * (0.55 + 0.45 * nota_luz)
                                            * empurrao, 1)})
        except Exception:
            continue
    if not avaliadas:
        return {"erro": "nenhuma foto valida para avaliar"}
    avaliadas.sort(key=lambda x: -x["nota"])
    try:
        import neural88
        tem_detector = neural88.detector_rosto_pronto()
    except Exception:
        tem_detector = False
    return {"melhor": avaliadas[0]["nome"], "avaliadas": avaliadas,
            "rosto": ("detector de rosto leve ligado neste PC (local): "
                      "foto com rosto visível ganha um empurrão na nota; "
                      "nitidez e luz continuam mandando"
                      if tem_detector else
                      "sem detector de rosto leve neste PC; vale nitidez e luz")}


# ---------------- batidas da musica ----------------
def batidas(caminho_audio, duracao_max=120):
    ff = shutil.which("ffmpeg")
    if not ff or not os.path.isfile(caminho_audio):
        return {"erro": "musica nao encontrada"}
    try:
        import numpy as np
        r = subprocess.run(
            [ff, "-v", "error", "-t", str(duracao_max), "-i", caminho_audio,
             "-ac", "1", "-ar", "22050", "-f", "f32le", "-"],
            capture_output=True, stdin=subprocess.DEVNULL,
            creationflags=SEM_JANELA, timeout=90)
        x = np.frombuffer(r.stdout, dtype="float32")
        if x.size < 22050:
            return {"erro": "audio curto demais para achar batida"}
        # energia em janelas de 20ms; batida = salto de energia
        jan = 441
        n = x.size // jan
        energia = np.sqrt((x[:n * jan].reshape(n, jan) ** 2).mean(axis=1) + 1e-9)
        salto = np.maximum(0, np.diff(energia))
        limiar = float(np.percentile(salto, 92)) if salto.size else 0
        tempos, ultimo = [], -9.0
        for i in range(1, len(salto) - 1):
            t = i * jan / 22050.0
            if (salto[i] > limiar and salto[i] >= salto[i - 1]
                    and salto[i] >= salto[i + 1] and t - ultimo >= 0.35):
                tempos.append(round(t, 2))
                ultimo = t
            if len(tempos) >= 40:
                break
        return {"batidas": tempos, "qtd": len(tempos)}
    except Exception as e:
        return {"erro": "nao consegui ouvir a musica: %s" % e}
