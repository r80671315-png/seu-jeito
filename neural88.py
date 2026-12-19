"""Etapa 1 neural local (lote 88): enquadramento 9:16, foto repetida ou
borrada e igualar luz/cor entre as fotos do video.

Tudo local e leve (CPU, Pillow + NumPy). Se um dia houver OpenCV no
Python do Painel, o detector de rosto (Haar) entra sozinho; sem ele,
vale a area saliente (detalhe + cor viva) e o centro de massa dela.
Nada e aplicado sem o Rafael ver antes/depois e aprovar; os arquivos
originais nunca sao apagados nem sobrescritos.
"""
import os, re, time


def _img(caminho):
    from PIL import Image
    im = Image.open(caminho)
    im = im.convert("RGB")
    return im


def _nome_livre(pasta, nome):
    base, ext = os.path.splitext(nome)
    cand, n = nome, 2
    while os.path.exists(os.path.join(pasta, cand)):
        cand = "%s-%d%s" % (base, n, ext)
        n += 1
    return cand


def _slug(nome):
    s = re.sub(r"[^A-Za-z0-9_-]+", "-", os.path.splitext(str(nome))[0]).strip("-")
    return (s or "foto")[:60]


# ---------------- 1. enquadramento inteligente 9:16 ----------------
_detector_rosto = None


def _modelo_rosto():
    """Modelo YuNet (232 KB) na pasta modelos, ao lado do Painel."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "modelos", "face_detection_yunet_2023mar.onnx")


def detector_rosto_pronto():
    """True se o detector leve de rosto consegue rodar neste PC."""
    try:
        import cv2
        if hasattr(cv2, "FaceDetectorYN_create") and os.path.isfile(_modelo_rosto()):
            return True
        casc = os.path.join(cv2.data.haarcascades,
                            "haarcascade_frontalface_default.xml")
        return hasattr(cv2, "CascadeClassifier") and os.path.isfile(casc)
    except Exception:
        return False


def _rostos_haar(caminho):
    """Rostos visiveis, local e leve (lote 102).

    Primeiro o YuNet do OpenCV (modelo de 232 KB em modelos/, cerca de
    0,02-0,04 s por foto no i7, medido); se um OpenCV antigo tiver o
    Haar classico, usa ele. Sem detector, lista vazia e vale o
    fallback de sempre (saliencia/nitidez/luz). Devolve caixas 0..1.
    """
    global _detector_rosto
    try:
        import cv2
        img = cv2.imread(caminho)
        if img is None:
            return []
        h, w = img.shape[:2]
        if hasattr(cv2, "FaceDetectorYN_create") and os.path.isfile(_modelo_rosto()):
            escala = min(1.0, 640.0 / max(w, h))
            peq = (cv2.resize(img, (int(w * escala), int(h * escala)))
                   if escala < 1 else img)
            if _detector_rosto is None:
                _detector_rosto = cv2.FaceDetectorYN_create(
                    _modelo_rosto(), "", (320, 320), 0.7, 0.3, 50)
            _detector_rosto.setInputSize((peq.shape[1], peq.shape[0]))
            _ok, faces = _detector_rosto.detect(peq)
            if faces is None:
                return []
            pw, ph = peq.shape[1], peq.shape[0]
            return [{"x": float(f[0] / pw), "y": float(f[1] / ph),
                     "w": float(f[2] / pw), "h": float(f[3] / ph),
                     "confianca": round(float(f[14]), 3)}
                    for f in faces]
        casc = os.path.join(cv2.data.haarcascades,
                            "haarcascade_frontalface_default.xml")
        if not (hasattr(cv2, "CascadeClassifier") and os.path.isfile(casc)):
            return []
        cinza = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        det = cv2.CascadeClassifier(casc)
        achados = det.detectMultiScale(cinza, 1.1, 5, minSize=(40, 40))
        return [{"x": float(x / w), "y": float(y / h),
                 "w": float(ww / w), "h": float(hh / h)}
                for x, y, ww, hh in achados]
    except Exception:
        return []


def _saliencia(im):
    """Mapa leve do que chama o olho: detalhe (gradiente) + cor viva,
    com leve preferencia pelo centro. Devolve array normalizado 0..1."""
    import numpy as np
    peq = im.copy()
    peq.thumbnail((240, 240))
    a = np.asarray(peq, dtype="float32") / 255.0
    cinza = a.mean(axis=2)
    gx = np.zeros_like(cinza); gy = np.zeros_like(cinza)
    gx[:, 1:-1] = np.abs(cinza[:, 2:] - cinza[:, :-2])
    gy[1:-1, :] = np.abs(cinza[2:, :] - cinza[:-2, :])
    detalhe = gx + gy
    viva = a.max(axis=2) - a.min(axis=2)          # saturacao aproximada
    # fundo de anuncio costuma ser quase branco e chapado: pesa menos
    fundo_claro = (cinza > 0.93) & (viva < 0.08)
    sal = detalhe * 2.2 + viva * 0.9
    sal[fundo_claro] *= 0.15
    h, w = sal.shape
    yy, xx = np.mgrid[0:h, 0:w]
    centro = np.exp(-(((xx / max(w - 1, 1) - 0.5) ** 2)
                      + ((yy / max(h - 1, 1) - 0.5) ** 2)) / 0.45)
    sal = sal * (0.55 + 0.45 * centro)
    # suaviza (media em blocos) para o foco nao pular num detalhe so
    k = 5
    pad = np.pad(sal, k // 2, mode="edge")
    suave = np.zeros_like(sal)
    for dy in range(k):
        for dx in range(k):
            suave += pad[dy:dy + h, dx:dx + w]
    sal = suave / (k * k)
    topo = float(sal.max()) or 1.0
    return sal / topo


def analisar_enquadramento(caminho):
    """Sugere o recorte 9:16 que guarda o produto/rosto. Nao aplica nada."""
    import numpy as np
    try:
        im = _img(caminho)
    except Exception:
        return {"erro": "não consegui abrir essa foto"}
    W, H = im.size
    sal = _saliencia(im)
    hs, ws = sal.shape
    # centro de massa da area saliente (so o que passa de 35% do topo)
    forte = np.where(sal > 0.35, sal - 0.35, 0.0)
    if forte.sum() <= 0:
        forte = sal
    yy, xx = np.mgrid[0:hs, 0:ws]
    cx = float((forte * xx).sum() / forte.sum()) / max(ws - 1, 1)
    cy = float((forte * yy).sum() / forte.sum()) / max(hs - 1, 1)
    # caixa do que importa: regiao que concentra a parte forte
    linhas = np.where(forte.sum(axis=1) > 0.02 * forte.sum(axis=1).max())[0]
    colunas = np.where(forte.sum(axis=0) > 0.02 * forte.sum(axis=0).max())[0]
    caixa = {"x": float(colunas[0] / ws), "y": float(linhas[0] / hs),
             "w": float((colunas[-1] - colunas[0] + 1) / ws),
             "h": float((linhas[-1] - linhas[0] + 1) / hs)}
    rostos = _rostos_haar(caminho)
    if rostos:
        r = max(rostos, key=lambda z: z["w"] * z["h"])
        # rosto manda: foco entre o centro do rosto e o centro de massa
        cx = 0.65 * (r["x"] + r["w"] / 2) + 0.35 * cx
        cy = 0.65 * (r["y"] + r["h"] / 2) + 0.35 * cy
        caixa = {"x": min(caixa["x"], r["x"]), "y": min(caixa["y"], r["y"]),
                 "w": max(caixa["x"] + caixa["w"], r["x"] + r["w"]) - min(caixa["x"], r["x"]),
                 "h": max(caixa["y"] + caixa["h"], r["y"] + r["h"]) - min(caixa["y"], r["y"])}
    # maior retangulo 9:16 que cabe na foto, centrado no foco e preso dentro
    alvo = 9.0 / 16.0
    if W / H > alvo:
        rw, rh = H * alvo / W, 1.0
    else:
        rw, rh = 1.0, (W / alvo) / H
    x = min(max(cx - rw / 2, 0.0), 1.0 - rw)
    y = min(max(cy - rh / 2, 0.0), 1.0 - rh)
    # se a caixa importante couber no recorte, desloca para guarda-la inteira
    if caixa["w"] <= rw:
        x = min(max(x, caixa["x"] + caixa["w"] - rw), caixa["x"])
        x = min(max(x, 0.0), 1.0 - rw)
    if caixa["h"] <= rh:
        y = min(max(y, caixa["y"] + caixa["h"] - rh), caixa["y"])
        y = min(max(y, 0.0), 1.0 - rh)
    ja_vertical = abs(W / H - alvo) < 0.03
    motivo = ("A foto já está quase 9:16; o recorte só ajeita o centro."
              if ja_vertical else
              "Achei o produto" + (" e o rosto" if rostos else "")
              + " e centrei o recorte 9:16 nele, sem cortar o que importa.")
    return {"ok": True, "largura": W, "altura": H,
            "foco": {"x": round(cx, 4), "y": round(cy, 4)},
            "caixa": {k: round(v, 4) for k, v in caixa.items()},
            "recorte": {"x": round(x, 4), "y": round(y, 4),
                        "w": round(rw, 4), "h": round(rh, 4)},
            "rostos": len(rostos), "motivo": motivo}


def aplicar_enquadramento(caminho, pasta_fotos, recorte):
    """Gera a foto nova 1080x1920 com o recorte aprovado. Original fica."""
    try:
        im = _img(caminho)
    except Exception:
        return {"erro": "não consegui abrir essa foto"}
    W, H = im.size
    r = recorte or {}
    x = min(max(float(r.get("x") or 0), 0.0), 0.95)
    y = min(max(float(r.get("y") or 0), 0.0), 0.95)
    w = min(max(float(r.get("w") or 1), 0.05), 1.0 - x)
    h = min(max(float(r.get("h") or 1), 0.05), 1.0 - y)
    caixa = (int(x * W), int(y * H), int((x + w) * W), int((y + h) * H))
    nova = im.crop(caixa).resize((1080, 1920))
    nome = _nome_livre(pasta_fotos,
                       _slug(os.path.basename(caminho)) + "-enquadrada.jpg")
    nova.save(os.path.join(pasta_fotos, nome), quality=92)
    return {"ok": True, "nome": nome, "largura": 1080, "altura": 1920}


# ---------------- 2. foto repetida ou borrada ----------------
def _dhash(im):
    cinza = im.convert("L").resize((9, 8))
    px = list(cinza.getdata())
    bits = 0
    for linha in range(8):
        for col in range(8):
            bits = (bits << 1) | (1 if px[linha * 9 + col] > px[linha * 9 + col + 1] else 0)
    return bits


def _nitidez(im):
    import numpy as np
    peq = im.convert("L")
    peq.thumbnail((360, 360))
    a = np.asarray(peq, dtype="float32")
    if a.shape[0] < 3 or a.shape[1] < 3:
        return 0.0, float(a.mean()) if a.size else 0.0
    lap = (-4 * a[1:-1, 1:-1] + a[:-2, 1:-1] + a[2:, 1:-1]
           + a[1:-1, :-2] + a[1:-1, 2:])
    return float(lap.var()), float(a.mean())


def conferir_fotos(achar, nomes):
    """Avisa repetida (hash perceptual) e borrada (nitidez). Nao apaga nada."""
    fotos = []
    for nome in (nomes or [])[:12]:
        nome = os.path.basename(str(nome or ""))
        caminho = achar(nome) if nome else ""
        if not caminho:
            continue
        try:
            im = _img(caminho)
        except Exception:
            continue
        nit, luz = _nitidez(im)
        fotos.append({"nome": nome, "hash": _dhash(im),
                      "nitidez": round(nit, 1), "luz": round(luz),
                      "largura": im.size[0], "altura": im.size[1],
                      "avisos": []})
    if not fotos:
        return {"erro": "nenhuma foto valida para conferir"}
    melhor_nit = max(f["nitidez"] for f in fotos) or 1.0
    for i, f in enumerate(fotos):
        for outra in fotos[:i]:
            dist = bin(f["hash"] ^ outra["hash"]).count("1")
            if dist <= 6:
                f["avisos"].append(
                    "Parece repetida da foto %s (quase a mesma imagem)."
                    % outra["nome"])
                break
            if dist <= 11:
                f["avisos"].append(
                    "Muito parecida com a foto %s — confira se vale as duas."
                    % outra["nome"])
                break
        # borrada: nitidez baixa em si e bem abaixo da melhor do conjunto
        if f["nitidez"] < 55 or (len(fotos) > 1
                                 and f["nitidez"] < 0.14 * melhor_nit
                                 and f["nitidez"] < 140):
            f["avisos"].append(
                "Parece borrada ou sem detalhe (nitidez %s; a melhor do "
                "conjunto tem %s). No vídeo ela pode passar impressão ruim."
                % (f["nitidez"], round(melhor_nit, 1)))
        if min(f["largura"], f["altura"]) < 480:
            f["avisos"].append(
                "Foto pequena (%dx%d): no 9:16 pode ficar serrilhada."
                % (f["largura"], f["altura"]))
    for f in fotos:
        del f["hash"]
    com_aviso = [f["nome"] for f in fotos if f["avisos"]]
    return {"ok": True, "fotos": fotos, "com_aviso": com_aviso,
            "resumo": ("Nenhuma repetida nem borrada. Pode seguir."
                       if not com_aviso else
                       "%d foto(s) com aviso. Você decide: manter ou tirar "
                       "da seleção (o arquivo não é apagado)." % len(com_aviso))}


# ---------------- 3. igualar luz e cor entre as fotos ----------------
def _estatisticas(im):
    import numpy as np
    peq = im.copy()
    peq.thumbnail((200, 200))
    a = np.asarray(peq, dtype="float32")
    return a.reshape(-1, 3).mean(axis=0), a.reshape(-1, 3).std(axis=0) + 1.0


def _ajustar(im, media, desvio, alvo_media, alvo_desvio, forca):
    """Normalizacao suave por canal, com freio para nao estourar a cor."""
    import numpy as np
    a = np.asarray(im, dtype="float32")
    ganho = np.clip(alvo_desvio / desvio, 0.78, 1.28)
    ganho = 1.0 + (ganho - 1.0) * forca
    desloc = np.clip(alvo_media - media * ganho, -42, 42) * forca
    b = np.clip(a * ganho + desloc, 0, 255).astype("uint8")
    from PIL import Image
    return Image.fromarray(b, "RGB")


def igualar_luz(achar, pasta_fotos, pasta_previa, nomes,
                referencia, intensidade, aplicar):
    """Iguala as fotos para a referencia (ou a mediana do conjunto).
    Previa gera miniaturas antes/depois; aplicar gera arquivos novos."""
    import numpy as np
    itens = []
    for nome in (nomes or [])[:8]:
        nome = os.path.basename(str(nome or ""))
        caminho = achar(nome) if nome else ""
        if not caminho:
            continue
        try:
            im = _img(caminho)
        except Exception:
            continue
        media, desvio = _estatisticas(im)
        itens.append({"nome": nome, "im": im, "media": media,
                      "desvio": desvio})
    if len(itens) < 2:
        return {"erro": "escolha pelo menos 2 fotos para igualar a luz"}
    ref = next((i for i in itens if i["nome"] == referencia), None)
    if ref is not None:
        alvo_media, alvo_desvio = ref["media"], ref["desvio"]
        rotulo_ref = "a foto " + ref["nome"]
    else:
        alvo_media = np.median([i["media"] for i in itens], axis=0)
        alvo_desvio = np.median([i["desvio"] for i in itens], axis=0)
        rotulo_ref = "a luz do meio do conjunto (mediana)"
    forca = min(max(float(intensidade if intensidade is not None else 70)
                    / 100.0, 0.0), 1.0)
    carimbo = int(time.time() * 1000)
    saida = []
    for i, item in enumerate(itens):
        nova = _ajustar(item["im"], item["media"], item["desvio"],
                        alvo_media, alvo_desvio, forca)
        antes_media = float(item["media"].mean())
        depois_media = float(_estatisticas(nova)[0].mean())
        registro = {"nome": item["nome"],
                    "luz_antes": round(antes_media),
                    "luz_depois": round(depois_media)}
        if aplicar:
            nome_novo = _nome_livre(pasta_fotos,
                                    _slug(item["nome"]) + "-luz-igualada.jpg")
            nova.save(os.path.join(pasta_fotos, nome_novo), quality=92)
            registro["novo"] = nome_novo
        else:
            os.makedirs(pasta_previa, exist_ok=True)
            for rot, foto in (("antes", item["im"]), ("depois", nova)):
                mini = foto.copy()
                mini.thumbnail((360, 360))
                arq = "igualar-%d-%d-%s.jpg" % (carimbo, i, rot)
                mini.save(os.path.join(pasta_previa, arq), quality=85)
                registro[rot] = "/conferencia/" + arq
        saida.append(registro)
    return {"ok": True, "referencia": rotulo_ref, "intensidade": round(forca * 100),
            "fotos": saida, "aplicado": bool(aplicar)}
