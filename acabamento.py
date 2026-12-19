"""Acabamento de vídeos de afiliado: 9:16 automático, fotos por OCR, folha de quadros.

Uso (PowerShell):
  python acabamento.py montar  config.json   -> monta o vídeo 9:16 + folha de conferência
  python acabamento.py folha   video.mp4     -> só a folha de quadros (1 por segundo)
  python acabamento.py fotos   C:\\pasta      -> separa fotos em limpas/ e com_texto/
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

W, H = 1080, 1920
ROSA = "#E91E63"
FONTES = [r"C:\Windows\Fonts\arialbd.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
# lote 95: fontes que ja vem no Windows (usadas no PC da pessoa, sem
# baixar nem redistribuir). id -> (negrito, normal) em C:\Windows\Fonts.
# Se a fonte nao existir (outro sistema), cai no padrao Arial/DejaVu.
FONTES_BIB = {
    "arial": ("arialbd.ttf", "arial.ttf"),
    "segoe": ("segoeuib.ttf", "segoeui.ttf"),
    "verdana": ("verdanab.ttf", "verdana.ttf"),
    "tahoma": ("tahomabd.ttf", "tahoma.ttf"),
    "calibri": ("calibrib.ttf", "calibri.ttf"),
    "candara": ("Candarab.ttf", "Candara.ttf"),
    "corbel": ("corbelb.ttf", "corbel.ttf"),
    "trebuchet": ("trebucbd.ttf", "trebuc.ttf"),
    "georgia": ("georgiab.ttf", "georgia.ttf"),
    "cambria": ("cambriab.ttf", "cambriab.ttf"),
    "book-antiqua": ("BOOKOSB.TTF", "BOOKOS.TTF"),
    "century": ("CENTURY.TTF", "CENTURY.TTF"),
    "comic": ("comicbd.ttf", "comic.ttf"),
    "segoe-print": ("segoeprb.ttf", "segoepr.ttf"),
    "ink-free": ("Inkfree.ttf", "Inkfree.ttf"),
    "impact": ("impact.ttf", "impact.ttf"),
    "consolas": ("consolab.ttf", "consola.ttf"),
}


def fonte(tam, nome=None, negrito=True):
    par = FONTES_BIB.get(str(nome or ""))
    if par:
        caminho = Path(r"C:\Windows\Fonts") / par[0 if negrito else 1]
        if caminho.exists():
            try:
                return ImageFont.truetype(str(caminho), tam)
            except Exception:
                pass
    for f in FONTES:
        if Path(f).exists():
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode:
        raise RuntimeError("Erro no ffmpeg: " + r.stderr[-600:])


# ---------- imagens de apoio (feitas com Pillow, sem problema de acento) ----------
def png_texto(texto, caminho, cor=ROSA, tam=64):
    medir = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while True:  # diminui a fonte até caber na largura do vídeo
        f = fonte(tam)
        l, t, r, b = medir.textbbox((0, 0), texto, font=f)
        w, h = r - l + 80, b - t + 50
        if w <= W - 100 or tam <= 28:
            break
        tam -= 4
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=cor)
    d.text((40 - l, 25 - t), texto, font=f, fill="white")
    img.save(caminho)


def png_circulo(foto, caminho, d=380, forma="circulo", borda_cor="#FFFFFF", borda=8,
                brilho=1.0, contraste=1.0, cor=1.0, nitidez=0, auto=False, luz=False,
                fundo="#FFFFFF", redondo=32, margens=(0, 0, 0, 0)):
    """Foto estilo PhotoScape: ajustes, margem (cor de fundo), formato/redondo e moldura.
    Valores em pixels da imagem de 380 px; margens = (acima, abaixo, esquerda, direita)."""
    k = d / 380
    im = ImageOps.fit(Image.open(foto).convert("RGB"), (d, d))
    if auto:
        im = ImageOps.autocontrast(im, cutoff=1)
    if luz:  # contra a luz: clareia as sombras
        im = im.point(lambda v: int(255 * (v / 255) ** 0.7))
    for ajuste, valor in ((ImageEnhance.Brightness, brilho), (ImageEnhance.Contrast, contraste),
                          (ImageEnhance.Color, cor)):
        if valor != 1:
            im = ajuste(im).enhance(valor)
    if nitidez:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=int(nitidez), threshold=2))

    cima, baixo, esq, dir_ = (round(v * k) for v in margens)
    mw, mh = d + esq + dir_, d + cima + baixo
    base = Image.new("RGB", (mw, mh), fundo)  # margem preenchida com a cor de fundo
    base.paste(im, (esq, cima))
    t = round(max(0, borda) * k)
    r = round(redondo * k)

    def forma_em(draw, w, h, raio, preencher):
        caixa = (0, 0, w - 1, h - 1)
        if forma == "circulo":
            draw.ellipse(caixa, fill=preencher)
        elif forma == "arredondado":
            draw.rounded_rectangle(caixa, min(raio, w // 2, h // 2), fill=preencher)
        else:
            draw.rectangle(caixa, fill=preencher)

    m = Image.new("L", (mw, mh), 0)
    forma_em(ImageDraw.Draw(m), mw, mh, r, 255)
    out = Image.new("RGBA", (mw + 2 * t, mh + 2 * t), (0, 0, 0, 0))
    if t:
        forma_em(ImageDraw.Draw(out), mw + 2 * t, mh + 2 * t, r + t, borda_cor)
    out.paste(base, (t, t), m)
    out.save(caminho)


def png_botoes(itens, caminho):
    f = fonte(70)
    img = Image.new("RGBA", (150, len(itens) * 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, t in enumerate(itens):
        d.rounded_rectangle((0, i * 110, 149, i * 110 + 95), 24, fill=ROSA)
        l, tp, r, b = d.textbbox((0, 0), t, font=f)
        d.text((75 - (r - l) / 2 - l, i * 110 + 48 - (b - tp) / 2 - tp), t, font=f, fill="white")
    img.save(caminho)


# ---------- objetos (texto, balão, forma, foto), como a aba Objeto do PhotoScape ----------
POSICOES = {"topo": (540, 260), "centro": (540, 960), "base": (540, 1560), "esq-topo": (270, 330),
            "dir-topo": (810, 330), "esq-base": (270, 1500), "dir-base": (810, 1500)}
SS = 2  # desenha em dobro e reduz: bordas suaves


def centro(o):
    return (o["x"], o["y"]) if o.get("pos") == "personalizado" else POSICOES.get(o.get("pos"), (540, 960))


def _fonte_ajustada(texto, tam, maxw, nome=None):
    medir = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while True:
        f = fonte(tam, nome)
        caixa = medir.textbbox((0, 0), texto, font=f)
        if caixa[2] - caixa[0] <= maxw or tam <= 20:
            return f, caixa
        tam -= 4


def _texto(o):
    esp = o["espessura"] * SS
    f, (l, t, r, b) = _fonte_ajustada(o["texto"] or " ", o["tam"] * SS,
                                      round((o.get("quadro_w") or 1080) * 0.92) * SS, o.get("fonte"))
    pad = esp + 6 * SS
    img = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad - l, pad - t), o["texto"], font=f, fill=o["cor_texto"],
                             stroke_width=esp, stroke_fill=o["contorno"])
    return img


def _balao(o):
    esp = max(1, o["espessura"] * SS)
    f, (l, t, r, b) = _fonte_ajustada(o["texto"] or " ", o["tam"] * SS,
                                      round((o.get("quadro_w") or 1080) * 0.84) * SS, o.get("fonte"))
    px, py = int(o["tam"] * 0.5 * SS), int(o["tam"] * 0.35 * SS)
    bw, bh = r - l + 2 * px, b - t + 2 * py
    cauda = 0 if o["ponta"] == "sem" else int(o["tam"] * 0.6 * SS)
    para_cima = str(o.get("ponta") or "").startswith("cima")
    dy = cauda if para_cima else 0
    img = Image.new("RGBA", (bw, bh + cauda), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fill, cor = o["enche"] or None, o["contorno"]
    d.rounded_rectangle((0, dy, bw - 1, dy + bh - 1), min(o["redondo"] * SS, bh // 2), fill=fill,
                        outline=cor if o["espessura"] else None, width=esp)
    if cauda:
        base_w = int(cauda * 1.1)
        esquerda = str(o["ponta"]).endswith("esq")
        x0 = int(bw * 0.16) if esquerda else bw - int(bw * 0.16) - base_w
        x1 = x0 + base_w
        ponta_x = x0 - int(cauda * 0.3) if esquerda else x1 + int(cauda * 0.3)
        if para_cima:
            y0, y1 = dy + esp, 0
        else:
            y0, y1 = dy + bh - 1 - esp, dy + bh + cauda - 1
        if fill:
            d.polygon([(x0, y0), (x1, y0), (ponta_x, y1)], fill=fill)
        if o["espessura"]:
            d.line([(x0, y0), (ponta_x, y1), (x1, y0)], fill=cor, width=esp, joint="curve")
        if fill:  # apaga o risco do balão onde a ponta se junta
            junta = dy + esp if para_cima else dy + bh - 1 - esp
            d.rectangle((x0 + esp, junta - esp, x1 - esp, junta + esp), fill=fill)
    d.text((px - l, dy + py - t), o["texto"], font=f, fill=o["cor_texto"])
    return img


FORMAS_NOVAS = ("seta-direita", "seta-baixo", "seta-cima", "selo", "coracao",
                "certo", "moldura", "faixa", "losango", "nuvem", "pata", "gota")


def _mascara_forma(forma, tam):
    """Desenha a silhueta (branco) do elemento novo numa mascara.
    Desenho proprio, simples, sem copiar adesivo de outro editor."""
    import math
    alt = round(tam * 0.42) if forma == "faixa" else tam
    m = Image.new("L", (tam, alt), 0)
    d = ImageDraw.Draw(m)
    c = tam / 2
    if forma == "faixa":
        d.rounded_rectangle((2, 2, tam - 3, alt - 3), alt // 2, fill=255)
    elif forma == "moldura":
        d.rounded_rectangle((0, 0, tam - 1, tam - 1), round(tam * 0.08), fill=255)
        borda = max(6, round(tam * 0.045))
        d.rounded_rectangle((borda, borda, tam - 1 - borda, tam - 1 - borda),
                            round(tam * 0.06), fill=0)
    elif forma.startswith("seta"):
        pts = [(0.08, 0.36), (0.55, 0.36), (0.55, 0.14), (0.94, 0.50),
               (0.55, 0.86), (0.55, 0.64), (0.08, 0.64)]
        if forma == "seta-baixo":
            pts = [(y, x) for x, y in pts]
        elif forma == "seta-cima":
            pts = [(y, 1 - x) for x, y in pts]
        d.polygon([(x * tam, y * tam) for x, y in pts], fill=255)
    elif forma == "selo":
        pts = []
        for i in range(48):
            r = tam * (0.48 if i % 2 == 0 else 0.42)
            a = math.radians(i * 360 / 48 - 90)
            pts.append((c + r * math.cos(a), c + r * math.sin(a)))
        d.polygon(pts, fill=255)
    elif forma == "coracao":
        pts = []
        for i in range(72):
            t = i * 2 * math.pi / 72
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((c + x * tam / 38, c - y * tam / 38))
        d.polygon(pts, fill=255)
    elif forma == "certo":
        d.ellipse((tam * 0.04, tam * 0.04, tam * 0.96, tam * 0.96), fill=255)
        d.line([(tam * 0.28, tam * 0.52), (tam * 0.44, tam * 0.68),
                (tam * 0.74, tam * 0.34)], fill=0, width=max(8, round(tam * 0.09)),
               joint="curve")
    elif forma == "losango":
        d.polygon([(c, tam * 0.03), (tam * 0.97, c), (c, tam * 0.97),
                   (tam * 0.03, c)], fill=255)
    elif forma == "nuvem":
        for x0, y0, x1, y1 in ((0.08, 0.42, 0.55, 0.82), (0.30, 0.20, 0.72, 0.82),
                               (0.52, 0.38, 0.94, 0.82)):
            d.ellipse((tam * x0, tam * y0, tam * x1, tam * y1), fill=255)
        d.rectangle((tam * 0.14, tam * 0.58, tam * 0.88, tam * 0.82), fill=255)
    elif forma == "pata":
        d.ellipse((tam * 0.24, tam * 0.48, tam * 0.76, tam * 0.92), fill=255)
        for x0, y0, x1, y1 in ((0.06, 0.30, 0.28, 0.56), (0.28, 0.12, 0.50, 0.42),
                               (0.52, 0.12, 0.74, 0.42), (0.74, 0.30, 0.96, 0.56)):
            d.ellipse((tam * x0, tam * y0, tam * x1, tam * y1), fill=255)
    elif forma == "gota":
        pts = []
        for i in range(72):
            t = i * 2 * math.pi / 72
            x = math.sin(t) * (math.sin(t / 2) ** 3)
            y = -math.cos(t)
            pts.append((c + x * tam * 0.42, c + y * tam * 0.46))
        d.polygon(pts, fill=255)
    return m


def _texto_no_elemento(img, o):
    texto = str(o.get("texto") or "").strip()
    if not texto:
        return img
    tam = o["tam"] * SS
    limite = round(img.width * (0.86 if o["forma"] == "faixa" else 0.72))
    tamanho = max(18 * SS, round(tam * (0.13 if o["forma"] == "faixa" else 0.16)))
    medir = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while tamanho > 14 * SS:
        f = fonte(tamanho, o.get("fonte"))
        linhas, atual = [], ""
        for palavra in texto.split():
            teste = (atual + " " + palavra).strip()
            if medir.textlength(teste, font=f) <= limite or not atual:
                atual = teste
            else:
                linhas.append(atual)
                atual = palavra
        linhas.append(atual)
        if (len(linhas) <= 3 and len(linhas) * tamanho * 1.18 <= img.height * 0.86
                and max(medir.textlength(l, font=f) for l in linhas) <= limite):
            break
        tamanho -= 4 * SS
    f = fonte(tamanho, o.get("fonte"))
    d = ImageDraw.Draw(img)
    y = (img.height - len(linhas) * tamanho * 1.18) / 2
    for linha in linhas:
        largura = medir.textlength(linha, font=f)
        caixa = medir.textbbox((0, 0), linha, font=f)
        d.text(((img.width - largura) / 2, y - caixa[1]), linha, font=f,
               fill=o.get("cor_texto") or "#FFFFFF")
        y += tamanho * 1.18
    return img


def _forma(o):
    esp, tam = o["espessura"] * SS, o["tam"] * SS
    if o["forma"] in FORMAS_NOVAS:
        mascara = _mascara_forma(o["forma"], tam)
        img = Image.new("RGBA", mascara.size, (0, 0, 0, 0))
        if esp and o["contorno"]:
            dilatada = mascara.filter(ImageFilter.MaxFilter(esp * 2 + 1))
            img.paste(Image.new("RGBA", mascara.size, o["contorno"]), (0, 0), dilatada)
        if o["enche"]:
            img.paste(Image.new("RGBA", mascara.size, o["enche"]), (0, 0), mascara)
        return _texto_no_elemento(img, o)
    fill, cor = o["enche"] or None, o["contorno"]
    if o["forma"] == "linha":
        img = Image.new("RGBA", (tam, max(esp, 2 * SS)), cor)
        return img
    img = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    caixa, kw = (0, 0, tam - 1, tam - 1), {"fill": fill, "outline": cor if esp else None, "width": max(esp, 1)}
    if o["forma"] == "retangulo":
        d.rectangle(caixa, **kw)
    elif o["forma"] == "arredondado":
        d.rounded_rectangle(caixa, min(o["redondo"] * SS, tam // 2), **kw)
    elif o["forma"] == "circulo":
        d.ellipse(caixa, **kw)
    else:
        import math
        R, c0 = tam / 2 - esp, tam / 2
        n = 5 if o["forma"] == "pentagono" else 10
        pts = [(c0 + (R if o["forma"] == "pentagono" or i % 2 == 0 else R * 0.42) * math.cos(math.radians(-90 + 360 / n * i)),
                c0 + (R if o["forma"] == "pentagono" or i % 2 == 0 else R * 0.42) * math.sin(math.radians(-90 + 360 / n * i)))
               for i in range(n)]
        d.polygon(pts, fill=fill)
        if esp:
            d.line(pts + [pts[0]], fill=cor, width=esp, joint="curve")
    return img


def _foto(o):
    esp, w = o["espessura"] * SS, o["tam"] * SS
    im = Image.open(o["foto"]).convert("RGBA")  # preserva fundo removido
    h = round(w * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    r = min(o["redondo"] * SS, w // 2, h // 2)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    out = Image.new("RGBA", (w + 2 * esp, h + 2 * esp), (0, 0, 0, 0))
    if esp:
        ImageDraw.Draw(out).rounded_rectangle((0, 0, w + 2 * esp - 1, h + 2 * esp - 1), r + esp, fill=o["contorno"])
    alfa = m.point(lambda v: v)
    if im.getchannel("A").getextrema()[0] < 255:
        from PIL import ImageChops
        alfa = ImageChops.multiply(m, im.getchannel("A"))
    out.paste(im, (esp, esp), alfa)
    return out


def png_objeto(o, caminho=None):
    img = {"texto": _texto, "balao": _balao, "forma": _forma}.get(o["tipo"], _foto)(o)
    img = img.resize((max(1, img.width // SS), max(1, img.height // SS)), Image.LANCZOS)
    if o.get("opac", 100) < 100:
        img.putalpha(img.getchannel("A").point(lambda v: v * o["opac"] // 100))
    if caminho:
        img.save(caminho)
    return img


def tem_audio(caminho):
    """True se o arquivo de vídeo tem trilha de áudio (precisa do ffprobe, que vem com o ffmpeg)."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                            "-of", "csv=p=0", str(caminho)], capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return bool(r.stdout.strip())
    except OSError:
        return False


# ---------- montagem ----------
def montar(cfg_path):
    cfg_path = Path(cfg_path)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    montar_cfg(cfg, cfg_path.parent)


def montar_cfg(cfg, base, pasta_folha=None):
    """Monta o vídeo. Caminhos relativos saem de 'base'; absolutos valem como estão."""
    base = Path(base)
    tmp = Path(tempfile.mkdtemp(prefix="acabamento_"))

    clipes = cfg["clipes"]
    n = len(clipes)
    seg = cfg.get("segundos_por_clipe", 3.5)
    total = seg * n
    ent, filt = [], []
    audios = [tem_audio(base / c) for c in clipes]
    com_audio = any(audios)  # mantém o som que o PixVerse gerou nos clipes

    for i, c in enumerate(clipes):
        ent += ["-i", str(base / c)]
        filt.append(
            f"[{i}:v]trim=0:{seg},setpts=PTS-STARTPTS,fps=30,split[a{i}][b{i}];"
            f"[a{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:5[bg{i}];"
            f"[b{i}]scale={W}:{H}:force_original_aspect_ratio=decrease[fg{i}];"
            f"[bg{i}][fg{i}]overlay=(W-w)/2:(H-h)/2,setsar=1[v{i}]")
        if com_audio:  # clipe sem som ganha silêncio, para o concat fechar
            filt.append(f"[{i}:a]atrim=0:{seg},asetpts=PTS-STARTPTS,aresample=44100,"
                        f"aformat=channel_layouts=stereo,apad=whole_dur={seg}[a{i}]" if audios[i] else
                        f"anullsrc=r=44100:cl=stereo,atrim=0:{seg},asetpts=PTS-STARTPTS[a{i}]")
    if com_audio:
        filt.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[base][aud]")
    else:
        filt.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[base]")

    # (png, início, duração, x, y, animação)
    ov = []
    if cfg.get("gancho"):
        png_texto(cfg["gancho"], tmp / "gancho.png", tam=70)
        ov.append((tmp / "gancho.png", 0, 2.2, "(W-w)/2", "180", "fade"))
    for k, c in enumerate(cfg.get("circulos", [])):
        png_circulo(base / c["foto"], tmp / f"c{k}.png", **c.get("estilo", {}))
        cx, cy = c.get("x", 230), c.get("y", 450)
        ov.append((tmp / f"c{k}.png", c["inicio"], c.get("duracao", 1.5),
                   f"{cx}-w/2", f"{cy}-h/2", "pop"))
    if cfg.get("faixa"):
        png_texto(cfg["faixa"], tmp / "faixa.png", cor="#FF9800", tam=64)
        ov.append((tmp / "faixa.png", max(0, total - 3), 3, "(W-w)/2", "H-420", "fade"))
    if cfg.get("tamanhos"):
        png_botoes(cfg["tamanhos"], tmp / "tam.png")
        ov.append((tmp / "tam.png", max(0, total - 3), 3, "W-w-40", "(H-h)/2", "fade"))

    for k, o in enumerate(cfg.get("objetos", [])):
        png_objeto(o, tmp / f"o{k}.png")
        cx, cy = centro(o)
        ov.append((tmp / f"o{k}.png", o["inicio"], o["dur"], f"{cx}-w/2", f"{cy}-h/2",
                   "fade" if o["tipo"] == "texto" else "pop"))

    cur = "base"
    for j, (png, ini, dur, x, y, anim) in enumerate(ov):
        idx = n + j
        ent += ["-loop", "1", "-framerate", "30", "-t", str(dur + 0.1), "-i", str(png)]
        pre = "format=rgba,"
        if anim == "pop":
            pre += "scale=w='max(2,iw*min(1,t/0.2))':h=-1:eval=frame,"
        else:
            pre += "fade=t=in:st=0:d=0.25:alpha=1,"
        filt.append(f"[{idx}:v]{pre}fade=t=out:st={max(0, dur - 0.25)}:d=0.25:alpha=1,"
                    f"setpts=PTS+{ini}/TB[o{j}]")
        filt.append(f"[{cur}][o{j}]overlay=x={x}:y={y}:eof_action=pass[m{j}]")
        cur = f"m{j}"
    filt.append(f"[{cur}]format=yuv420p[vout]")

    cmd = ["ffmpeg", "-y"] + ent
    mapa = ["-map", "[vout]"]
    fade = f"afade=t=out:st={max(0, total - 1)}:d=1"
    if cfg.get("musica"):
        cmd += ["-i", str(base / cfg["musica"])]
        m_idx = n + len(ov)
        if com_audio:  # música mais baixa por baixo do som dos clipes
            filt.append(f"[{m_idx}:a]volume=0.3[mus];[aud][mus]amix=inputs=2:duration=first:dropout_transition=0,{fade}[aout]")
        else:
            filt.append(f"[{m_idx}:a]{fade}[aout]")
        mapa += ["-map", "[aout]"]
    elif com_audio:
        filt.append(f"[aud]{fade}[aout]")
        mapa += ["-map", "[aout]"]
    cmd += ["-filter_complex", ";".join(filt)] + mapa
    saida = base / cfg.get("saida", "video_final.mp4")
    parcial = tmp / "parcial.mp4"  # só aparece na pasta quando estiver completo
    cmd += ["-c:v", "libx264", "-c:a", "aac", "-b:a", "192k", "-preset", "medium", "-crf", "20", "-r", "30",
            "-t", str(total), "-movflags", "+faststart", str(parcial)]
    run(cmd)
    shutil.move(str(parcial), str(saida))
    shutil.rmtree(tmp, ignore_errors=True)
    print("Vídeo pronto:", saida)
    return saida, folha(saida, pasta_folha)


# ---------- folha de quadros (1 por segundo, numerada) ----------
def folha(video, pasta=None):
    video = Path(video)
    if pasta:
        Path(pasta).mkdir(exist_ok=True)
    png = Path(pasta or video.parent) / (video.stem + "_conferencia.png")
    run(["ffmpeg", "-y", "-i", str(video), "-vf", "fps=1,scale=216:384,tile=8x2",
         "-frames:v", "1", str(png)])
    img = Image.open(png).convert("RGB")
    d = ImageDraw.Draw(img)
    f = fonte(26)
    for i in range(16):
        x, y = (i % 8) * 216 + 8, (i // 8) * 384 + 8
        d.rectangle((x - 4, y - 2, x + 42, y + 32), fill="black")
        d.text((x, y), f"{i}s", font=f, fill="yellow")
    img.save(png)
    print("Folha de conferência:", png, "(lê da esquerda p/ direita = segundo 0, 1, 2...)")
    return png


# ---------- fotos limpas x com texto (OCR) ----------
def fotos(pasta):
    try:
        import pytesseract
    except ImportError:
        raise RuntimeError("Falta o pytesseract: pip install pytesseract e o Tesseract: choco install tesseract")
    exe = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
    if exe.exists():
        pytesseract.pytesseract.tesseract_cmd = str(exe)
    p = Path(pasta)
    cont = {"limpas": 0, "com_texto": 0}
    for sub in cont:
        (p / sub).mkdir(exist_ok=True)
    for f in sorted(p.iterdir()):
        if f.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        d = pytesseract.image_to_data(Image.open(f).convert("L"),
                                      output_type=pytesseract.Output.DICT)
        palavras = [t for t, c in zip(d["text"], d["conf"])
                    if float(c) > 60 and len(t.strip()) >= 3]
        destino = "com_texto" if len(palavras) >= 2 else "limpas"
        shutil.copy2(f, p / destino / f.name)  # copia, não move: o original fica intacto
        cont[destino] += 1
        print(f"{f.name} -> {destino}")
    return cont


if __name__ == "__main__":
    comandos = {"montar": montar, "folha": folha, "fotos": fotos}
    if len(sys.argv) != 3 or sys.argv[1] not in comandos:
        sys.exit(__doc__)
    comandos[sys.argv[1]](sys.argv[2])
