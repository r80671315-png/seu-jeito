"""Editor de vídeo (servidor): valida a linha do tempo e monta o comando do ffmpeg. Tudo local, sem crédito."""
import json
import re
import os
import shutil
import subprocess
import tempfile

import acabamento

# proporção -> (largura, altura) do vídeo exportado
TAMANHOS = {"1:1": (1080, 1080), "4:5": (1080, 1350), "9:16": (1080, 1920), "16:9": (1920, 1080),
            "4:3": (1440, 1080), "2:1": (2160, 1080), "3:4": (1080, 1440), "3:2": (1620, 1080),
            "2:3": (1080, 1620), "1:2": (1080, 2160), "5:4": (1350, 1080), "21:9": (2520, 1080)}
MODOS = ("borrar", "cobrir", "inteiro")
TIPOS = ("texto", "balao", "forma", "foto", "pip")
EFEITOS = ("nenhum", "fade", "zoomin", "zoomout")
# transicao que entra no trecho -> nome no filtro xfade do ffmpeg ("corte" = sem transicao)
TRANSICOES = {"fade": "fade", "deslizar": "slideleft", "zoom": "zoomin", "desfocar": "hblur", "fadeblack": "fadeblack", "fadewhite": "fadewhite", "fadegrays": "fadegrays", "fadefast": "fadefast", "fadeslow": "fadeslow", "dissolve": "dissolve", "distance": "distance", "pixelize": "pixelize", "wipeleft": "wipeleft", "wiperight": "wiperight", "wipeup": "wipeup", "wipedown": "wipedown", "wipetl": "wipetl", "wipetr": "wipetr", "wipebl": "wipebl", "wipebr": "wipebr", "slideright": "slideright", "slideup": "slideup", "slidedown": "slidedown", "smoothleft": "smoothleft", "smoothright": "smoothright", "smoothup": "smoothup", "smoothdown": "smoothdown", "coverleft": "coverleft", "coverright": "coverright", "coverup": "coverup", "coverdown": "coverdown", "revealleft": "revealleft", "revealright": "revealright", "revealup": "revealup", "revealdown": "revealdown", "circleopen": "circleopen", "circleclose": "circleclose", "circlecrop": "circlecrop", "rectcrop": "rectcrop", "radial": "radial", "vertopen": "vertopen", "vertclose": "vertclose", "horzopen": "horzopen", "horzclose": "horzclose", "squeezeh": "squeezeh", "squeezev": "squeezev", "diagtl": "diagtl", "diagtr": "diagtr", "diagbl": "diagbl", "diagbr": "diagbr", "hlslice": "hlslice", "hrslice": "hrslice", "vuslice": "vuslice", "vdslice": "vdslice", "hlwind": "hlwind", "hrwind": "hrwind", "vuwind": "vuwind", "vdwind": "vdwind"}
# qualidade da exportação -> (escala do quadro, preset do x264, crf). No PC mais fraco, use "rascunho" para testar.
QUALIDADES = {"rascunho": (0.5, "ultrafast", 30), "normal": (1.0, "veryfast", 23), "melhor": (1.0, "slow", 16), "whatsapp": (0.66, "veryfast", 26), "instagram": (1.0, "veryfast", 21), "telegram": (0.85, "veryfast", 24)}
# posição pronta -> centro do objeto, em fração do quadro (vale para qualquer proporção)
REL = {"topo": (0.5, 0.135), "centro": (0.5, 0.5), "base": (0.5, 0.8125), "esq-topo": (0.25, 0.17),
       "dir-topo": (0.75, 0.17), "esq-base": (0.25, 0.78), "dir-base": (0.75, 0.78)}
_CACHE = {}


def info(caminho):
    """Duração, tamanho e se tem áudio (usa o ffprobe, que vem com o ffmpeg)."""
    chave = (caminho, os.path.getmtime(caminho))
    if chave in _CACHE:
        return _CACHE[chave]
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,channels:format=duration",
                        "-of", "json", caminho], capture_output=True, text=True, stdin=subprocess.DEVNULL,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    d = json.loads(r.stdout or "{}")
    video = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    resultado = {"dur": round(float(d.get("format", {}).get("duration", 0) or 0), 3),
                 "w": video.get("width", 0), "h": video.get("height", 0),
                 "codec": video.get("codec_name", ""),
                 "audio": any(s.get("codec_type") == "audio" for s in d.get("streams", [])),
                 "canais": next((s.get("channels", 0) for s in d.get("streams", []) if s.get("codec_type") == "audio"), 0)}
    _CACHE[chave] = resultado
    return resultado


def _num(v, a, b, padrao):
    try:
        return max(a, min(b, float(v)))
    except (TypeError, ValueError):
        return padrao


def _cor(v, padrao):
    v = str(v or "")
    return v if len(v) == 7 and v[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in v[1:]) else padrao


def normalizar_camada(c, W, H, resolver_foto, pasta, total=None):
    """Valida uma camada (texto, balão, forma, foto ou PiP) e converte os tamanhos para o quadro de saída."""
    if not isinstance(c, dict) or c.get("tipo") not in TIPOS:
        return None
    s = min(W, H) / 1080  # os tamanhos da tela são relativos ao lado menor do quadro
    t0, dur = _num(c.get("t0"), 0, 600, 0), _num(c.get("dur"), 0.3, 600, 3)
    if total is not None:
        if t0 >= total - 0.05:
            return None
        dur = min(dur, total - t0)
    pos = c.get("pos") if c.get("pos") in REL or c.get("pos") == "personalizado" else "centro"
    r = {"tipo": c["tipo"], "t0": t0, "dur": dur, "pos": pos,
         "faixa": c.get("faixa") if c.get("faixa") in ("v2", "v3") else "camadas",
         "sem_fundo": bool(c.get("sem_fundo")),
         "fundo_cor": _cor(c.get("fundo_cor"), "#00FF00"),
         "fundo_tol": _num(c.get("fundo_tol"), 0.01, 0.6, 0.18), "x": _num(c.get("x"), 0, 100, 50), "y": _num(c.get("y"), 0, 100, 50),
         "entrada": c.get("entrada") if c.get("entrada") in ("nenhuma", "fade", "pop") else "fade",
         "saida": "nenhuma" if c.get("saida") == "nenhuma" else "fade", "opac": int(_num(c.get("opac"), 5, 100, 100))}
    kf = []
    for p in (c.get("kf") if isinstance(c.get("kf"), list) else [])[:40]:
        if isinstance(p, dict):
            kf.append({"t": round(_num(p.get("t"), 0, dur, 0), 3),
                       "opac": round(_num(p.get("opac"), 0, 100, 100), 1),
                       "x": round(_num(p.get("x"), 0, 100, 50), 2),
                       "y": round(_num(p.get("y"), 0, 100, 50), 2)})
    kf.sort(key=lambda p: p["t"])
    r["kf"] = kf
    esp, red, tam = int(_num(c.get("espessura"), 0, 30, 4)), int(_num(c.get("redondo"), 0, 300, 32)), int(_num(c.get("tam"), 20, 2600, 200))
    if c["tipo"] == "pip":
        nome = os.path.basename(str(c.get("clip", "")))
        caminho = os.path.join(pasta, nome)
        if not nome.lower().endswith((".mp4", ".webm")) or not os.path.isfile(caminho):
            return None
        meta = info(caminho)
        if meta["dur"] < 0.3 or not meta["w"]:
            return None
        ini = _num(c.get("ini"), 0, meta["dur"] - 0.2, 0)
        vel = _num(c.get("vel"), 0.25, 4, 1)
        fim = _num(c.get("fim"), ini + 0.2, meta["dur"], meta["dur"])
        r["dur"] = min(r["dur"], (fim - ini) / vel)
        r.update(clip=caminho, codec=meta.get("codec", ""), ini=ini, fim=ini + r["dur"] * vel, vel=vel, w=meta["w"], h=meta["h"],
                 pw=max(40, round(tam * s / 2) * 2), redondo=round(red * s), espessura=round(esp * s),
                 contorno=_cor(c.get("contorno"), "#FFFFFF"), som=bool(c.get("som")), vol=_num(c.get("vol"), 0, 200, 100))
        return r
    o = {"tipo": c["tipo"], "texto": str(c.get("texto", ""))[:80],
         "fonte": c.get("fonte") if c.get("fonte") in acabamento.FONTES_BIB else "arial",
         "quadro_w": W,
         "forma": c.get("forma") if c.get("forma") in ("retangulo", "arredondado", "circulo", "pentagono", "estrela", "linha") + acabamento.FORMAS_NOVAS else "retangulo",
         "tam": max(10, round(tam * s)), "cor_texto": _cor(c.get("cor_texto"), "#FFFFFF"), "enche": _cor(c.get("enche"), ""),
         "contorno": _cor(c.get("contorno"), "#000000"), "espessura": round(esp * s), "redondo": round(red * s),
         "opac": r["opac"], "ponta": c.get("ponta") if c.get("ponta") in ("baixo-esq", "baixo-dir", "cima-esq", "cima-dir", "sem") else "baixo-esq"}
    if c["tipo"] == "foto":
        o["foto"] = resolver_foto(c.get("foto", "")) if resolver_foto else ""
        if not o["foto"]:
            return None
    r["obj"] = o
    return r


def png_previa(c, aspecto, resolver_foto, pasta, destino_dir):
    """Desenha a camada como PNG (o mesmo desenho do vídeo final) para a prévia do navegador."""
    import hashlib
    W, H = TAMANHOS.get(aspecto, TAMANHOS["9:16"])
    r = normalizar_camada(c, W, H, resolver_foto, pasta)
    if not r or r["tipo"] == "pip":
        raise ValueError("camada invalida para a previa")
    chave = hashlib.sha1(json.dumps(r["obj"], sort_keys=True).encode()).hexdigest()[:16]
    nome = f"_cam_{chave}.png"
    destino = os.path.join(destino_dir, nome)
    if not os.path.isfile(destino):
        acabamento.png_objeto(r["obj"], destino)
    return nome


def _kf_vol(s):
    """Keyframes de volume do trecho: [{t (s no trecho), vol (%)}]."""
    out = []
    for p in (s.get("kfVol") if isinstance(s.get("kfVol"), list) else [])[:40]:
        if isinstance(p, dict):
            out.append({"t": round(_num(p.get("t"), 0, 600, 0), 3),
                        "vol": round(_num(p.get("vol"), 0, 200, 100), 1)})
    out.sort(key=lambda p: p["t"])
    return out


def _expr_kf(pontos, chave, escala=1.0):
    """Expressao ffmpeg (t em segundos) interpolando os pontos."""
    p = pontos
    if len(p) == 1:
        return f"{p[0][chave] * escala:.4f}"
    expr = f"{p[-1][chave] * escala:.4f}"
    for k in range(len(p) - 2, -1, -1):
        t0, t1 = p[k]["t"], p[k + 1]["t"]
        v0, v1 = p[k][chave] * escala, p[k + 1][chave] * escala
        if t1 - t0 < 0.001:
            trecho = f"{v1:.4f}"
        else:
            trecho = f"({v0:.4f}+({v1 - v0:.4f})*(t-{t0:.3f})/{t1 - t0:.3f})"
        expr = f"if(lt(t,{t1:.3f}),{trecho},{expr})"
    return f"if(lt(t,{p[0]['t']:.3f}),{p[0][chave] * escala:.4f},{expr})"


def _visual_seg(s):
    """Filtros, efeito e volume de um trecho."""
    return {"brilho": _num(s.get("brilho"), -0.5, 0.5, 0), "contraste": _num(s.get("contraste"), 0.5, 2, 1),
            "sat": _num(s.get("sat"), 0, 3, 1), "blur": _num(s.get("blur"), 0, 20, 0), "nitidez": _num(s.get("nitidez"), 0, 2, 0), "contraluz": _num(s.get("contraluz"), 0, 1, 0),
            "pb": bool(s.get("pb")), "sepia": bool(s.get("sepia")), "vinheta": bool(s.get("vinheta")),
            "negativo": _num(s.get("negativo"), 0, 1, 0), "verde": _num(s.get("verde"), 0, 1, 0),
            "magenta": _num(s.get("magenta"), 0, 1, 0), "rose": _num(s.get("rose"), 0, 1, 0),
            "vermelho": _num(s.get("vermelho"), 0, 1, 0), "pixel": _num(s.get("pixel"), 0, 30, 0),
            "efeito": s.get("efeito") if s.get("efeito") in EFEITOS else "nenhum", "vol": _num(s.get("vol"), 0, 200, 100),
            "preto": bool(s.get("preto")), "lut": os.path.basename(str(s.get("lut") or "")),
            "kf_vol": _kf_vol(s)}


def _audio_cfg(a):
    """Tratamentos de audio selecionaveis na gaveta Audio (tudo desligado por padrao)."""
    a = a if isinstance(a, dict) else {}
    return {"alvo": a.get("alvo") if a.get("alvo") in ("voz", "escolhido", "ambos") else "voz",
            "ruido": bool(a.get("ruido")), "ruido_nivel": a.get("ruido_nivel") if a.get("ruido_nivel") in ("leve", "medio", "forte") else "medio",
            "silencio": bool(a.get("silencio")), "silencio_de": _num(a.get("silencio_de"), 0.5, 5, 1.5),
            "silencio_para": _num(a.get("silencio_para"), 0.05, 2, 0.4),
            "fades": bool(a.get("fades")), "fade_ms": int(_num(a.get("fade_ms"), 50, 1000, 250)),
            "eq": bool(a.get("eq")), "comp": bool(a.get("comp")), "deesser": bool(a.get("deesser")),
            "gate": bool(a.get("gate")), "ducking": bool(a.get("ducking")),
            "duck_nivel": a.get("duck_nivel") if a.get("duck_nivel") in ("leve", "medio", "forte") else "medio",
            "loudness": bool(a.get("loudness", True))}  # musica normalizada por padrao


def _pecas_ok(lista, total, mus_ini, mus_fim):
    """Pedacos do bloco de audio depois de dividir/ripple: [{ini, fim, fonte}] na linha
    do tempo; fonte = segundo dentro do arquivo escolhido. Sem lista valida, um pedaco so."""
    out = []
    for p in (lista if isinstance(lista, list) else [])[:40]:
        if not isinstance(p, dict):
            continue
        ini = _num(p.get("ini"), 0, max(0.0, total - 0.1), 0)
        fim = _num(p.get("fim"), ini + 0.1, total, total)
        if fim - ini >= 0.1:
            out.append({"ini": round(ini, 3), "fim": round(fim, 3), "fonte": round(_num(p.get("fonte"), 0, 3600, 0), 3)})
    out.sort(key=lambda p: p["ini"])
    limpos = []
    for p in out:  # sem sobrepor: o proximo comeca onde o anterior termina, no minimo
        if limpos and p["ini"] < limpos[-1]["fim"]:
            p["fonte"] += limpos[-1]["fim"] - p["ini"]
            p["ini"] = limpos[-1]["fim"]
        if p["fim"] - p["ini"] >= 0.1:
            limpos.append(p)
    return limpos or [{"ini": round(mus_ini, 3), "fim": round(mus_fim, 3), "fonte": 0.0}]


def _cadeia_limpeza(cfg):
    f = []
    if cfg["ruido"]:
        nr = {"leve": 6, "medio": 12, "forte": 20}[cfg["ruido_nivel"]]
        f.append(f"afftdn=nr={nr}:nf=-50")
    if cfg["gate"]:
        f.append("agate=threshold=0.02:ratio=4:attack=10:release=250:range=0.05")
    return f


def _cadeia_voz_resto(cfg):
    f = []
    if cfg["eq"]:
        f.append("highpass=f=90")
        f.append("equalizer=f=3000:width_type=o:width=1:g=3")
        f.append("equalizer=f=200:width_type=o:width=1:g=-2")
    if cfg["deesser"]:
        f.append("deesser=i=0.5:m=0.5:f=0.5")
    if cfg["comp"]:
        f.append("acompressor=threshold=0.125:ratio=3:attack=20:release=250:makeup=1.5")
    return f


def _cadeia_voz(cfg):
    """Ordem combinada: limpeza (ruido -> gate) -> voz (EQ -> de-esser -> compressao).
    O encurtar silencios entra no meio, so no audio escolhido (ver _trechos_sem_pausa_longa):
    encurtar a voz dos clipes tiraria a fala do lugar do video."""
    return _cadeia_limpeza(cfg) + _cadeia_voz_resto(cfg)


def _trechos_sem_pausa_longa(caminho, fonte, dur, de, para, limpeza=None):
    """Acha as pausas maiores que `de` no pedaco e devolve os trechos a manter
    (relativos ao pedaco), com cada pausa longa virando `para`. Pausa curta fica.
    O silenceremove sozinho cortaria toda pausa, por isso a deteccao e aqui."""
    try:
        filtro = ",".join(list(limpeza or []) + [f"silencedetect=noise=-40dB:d={de:.2f}"])
        r = subprocess.run(["ffmpeg", "-ss", f"{fonte:.3f}", "-t", f"{dur:.3f}", "-i", caminho,
                            "-vn", "-af", filtro, "-f", "null", "-"],
                           capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except Exception:
        return [(0.0, dur)]
    inicios = [float(x) for x in re.findall(r"silence_start:\s*([\d.]+)", r.stderr)]
    fins = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", r.stderr)]
    trechos, cursor = [], 0.0
    for i, ini_sil in enumerate(inicios):
        fim_sil = fins[i] if i < len(fins) else dur
        if fim_sil - ini_sil <= de:
            continue
        manter_ate = min(dur, ini_sil + para)
        if manter_ate > cursor + 0.05:
            trechos.append((cursor, manter_ate))
        cursor = max(cursor, fim_sil)
    if cursor < dur - 0.02:
        trechos.append((cursor, dur))
    return trechos or [(0.0, dur)]


def _achar_audio(pastas, nome):
    """Acha o audio na pasta de musicas ou na das seguras (lote 80)."""
    if not nome or not nome.lower().endswith((".mp3", ".m4a", ".wav")):
        return ""
    for pasta in ([pastas] if isinstance(pastas, str) else (pastas or [])):
        caminho = os.path.join(pasta, nome)
        if os.path.isfile(caminho):
            return caminho
    return ""


def validar(proj, pasta, resolver_foto=None, pasta_musicas=None, pasta_luts=None):
    """Confere o projeto vindo do navegador. Levanta ValueError com uma mensagem clara."""
    segs = proj.get("segmentos") if isinstance(proj, dict) else None
    if not isinstance(segs, list) or not segs:
        raise ValueError("a linha do tempo esta vazia")
    out, total = [], 0.0
    for s in segs[:80]:
        if isinstance(s, dict) and s.get("buraco"):
            gap = round(_num(s.get("durGap"), 0.2, 600, 1), 3)
            out.append({"clip": "", "buraco": True, "ini": 0.0, "fim": gap, "vel": 1.0,
                        "trans": "corte", "trans_dur": 0.0, **_visual_seg(s), "vol": 0})
            continue
        nome = os.path.basename(str(s.get("clip", ""))) if isinstance(s, dict) else ""
        caminho = os.path.join(pasta, nome)
        if not nome.lower().endswith(".mp4") or not os.path.isfile(caminho):
            raise ValueError("clipe nao encontrado: " + nome)
        dur = info(caminho)["dur"]
        if dur < 0.2:
            raise ValueError("clipe invalido: " + nome)
        ini = _num(s.get("ini"), 0, dur - 0.1, 0)
        fim = _num(s.get("fim"), ini + 0.1, dur, dur)
        vel = _num(s.get("vel"), 0.25, 4, 1)
        trans = s.get("trans") if s.get("trans") in TRANSICOES else "corte"
        seg = {"clip": caminho, "ini": ini, "fim": fim, "vel": vel, "trans": trans,
               "trans_dur": _num(s.get("trans_dur"), 0.1, 2, 0.5), **_visual_seg(s)}
        if seg["lut"] and pasta_luts:
            caminho_lut = os.path.join(pasta_luts, seg["lut"])
            seg["lut"] = caminho_lut if (seg["lut"].lower().endswith(".cube")
                                         and os.path.isfile(caminho_lut)) else ""
        else:
            seg["lut"] = ""
        out.append(seg)
    # a transicao sobrepoe o fim de um trecho com o comeco do seguinte: o total encolhe esse tanto
    total = 0.0
    for i, s in enumerate(out):
        d = (s["fim"] - s["ini"]) / s["vel"]
        total += d
        if i == 0 or s["trans"] == "corte":
            s["trans_dur"] = 0.0
            continue
        anterior = (out[i - 1]["fim"] - out[i - 1]["ini"]) / out[i - 1]["vel"]
        limite = min(anterior, d) * 0.9
        s["trans_dur"] = round(min(s["trans_dur"], limite), 3) if limite >= 0.15 else 0.0
        if s["trans_dur"] < 0.1:
            s["trans"], s["trans_dur"] = "corte", 0.0
        total -= s["trans_dur"]
    if total > 600:
        raise ValueError("o video final passa de 10 minutos")
    aspecto = proj.get("aspecto") if proj.get("aspecto") in TAMANHOS else "9:16"
    modo = proj.get("modo") if proj.get("modo") in MODOS else "borrar"
    qualidade = proj.get("qualidade") if proj.get("qualidade") in QUALIDADES else "normal"
    W, H = _tam(aspecto, qualidade)
    camadas = [normalizar_camada(c, W, H, resolver_foto, pasta, total) for c in (proj.get("camadas") or [])[:40]]
    # empilhamento: V2 embaixo, V3 no meio, camadas (texto/foto/PiP) por cima
    ordem_faixa = {"v2": 0, "v3": 1, "camadas": 2}
    camadas = sorted([c for c in camadas if c], key=lambda c: ordem_faixa.get(c.get("faixa"), 2))
    audios_extra = []
    for a in (proj.get("audios_extra") or [])[:20]:
        if not isinstance(a, dict):
            continue
        nome_a = os.path.basename(str(a.get("arquivo") or ""))
        caminho_a = _achar_audio(pasta_musicas, nome_a)
        if not caminho_a:
            continue
        ini_a = _num(a.get("ini"), 0, max(0.0, total - 0.1), 0)
        fim_a = _num(a.get("fim"), ini_a + 0.1, total, total)
        if fim_a - ini_a >= 0.1:
            audios_extra.append({"arquivo": caminho_a,
                                 "ini": round(ini_a, 3), "fim": round(fim_a, 3),
                                 "fonte": round(_num(a.get("fonte"), 0, 3600, 0), 3),
                                 "vol": _num(a.get("vol"), 0, 200, 80)})
    musica = ""
    nome_m = os.path.basename(str(proj.get("musica") or ""))
    musica = _achar_audio(pasta_musicas, nome_m)
    mus_ini = _num(proj.get("musica_ini"), 0, max(0.0, total - 0.1), 0)
    mus_fim_bruto = proj.get("musica_fim")
    mus_fim = total if mus_fim_bruto is None else _num(mus_fim_bruto, mus_ini + 0.1, total, total)
    return {"segmentos": out, "aspecto": aspecto, "modo": modo, "total": round(total, 1), "qualidade": qualidade,
            "musica": musica, "mus_ini": round(mus_ini, 3), "mus_fim": round(mus_fim, 3),
            "mus_pecas": _pecas_ok(proj.get("musica_pecas"), total, mus_ini, mus_fim) if musica else [],
            "audio": _audio_cfg(proj.get("audio")),
            "mvol": _num(proj.get("mvol"), 0, 200, 40), "camadas": camadas,
            "audios_extra": audios_extra,
            "legendas": _legendas_ok(proj.get("legendas"), total), "estilo_leg": _estilo_leg(proj.get("estilo_leg"))}


def _atempo(vel):
    """O filtro atempo só aceita 0,5 a 2 por vez; encadeia para chegar a 0,25x ou 4x."""
    if vel > 2:
        return f"atempo=2.0,atempo={vel / 2:.4f}"
    if vel < 0.5:
        return f"atempo=0.5,atempo={vel / 0.5:.4f}"
    return f"atempo={vel:.4f}"


# ---------- legendas (manuais ou importadas de .srt) ----------
POS_LEG = {"topo": 0.16, "meio": 0.5, "base": 0.70}  # centro da legenda, em fração da altura do quadro
_FONTES = {True: [r"C:\Windows\Fonts\arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
           False: [r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]}


def _estilo_leg(e):
    """Estilo único das legendas. Padrão: letra grande, contorno e caixa escura, para quem lê de longe."""
    e = e if isinstance(e, dict) else {}
    return {"tam": int(_num(e.get("tam"), 30, 160, 80)), "cor": _cor(e.get("cor"), "#FFFFFF"),
            "contorno": _cor(e.get("contorno"), "#000000"), "esp": int(_num(e.get("esp"), 0, 14, 6)),
            "caixa": bool(e.get("caixa", True)), "cor_caixa": _cor(e.get("cor_caixa"), "#000000"),
            "op_caixa": int(_num(e.get("op_caixa"), 0, 100, 55)), "pos": e.get("pos") if e.get("pos") in POS_LEG else "base",
            "dy": _num(e.get("dy"), -30, 30, 0), "larg": int(_num(e.get("larg"), 50, 95, 84)),
            "negrito": bool(e.get("negrito", True)), "anim": "fade" if e.get("anim") == "fade" else "nenhuma",
            "fonte": e.get("fonte") if e.get("fonte") in acabamento.FONTES_BIB else "arial"}


def _fonte_leg(tam, negrito, nome=None):
    from PIL import ImageFont
    if nome and nome != "arial":
        return acabamento.fonte(tam, nome, bool(negrito))
    for f in _FONTES[bool(negrito)]:
        if os.path.isfile(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def _quebrar(texto, fonte, maxw):
    """Quebra o texto em linhas que cabem na largura (respeita as quebras que a pessoa digitou)."""
    linhas = []
    for par in str(texto).split("\n"):
        atual = ""
        for palavra in par.split():
            teste = (atual + " " + palavra).strip()
            if fonte.getlength(teste) <= maxw or not atual:
                atual = teste
            else:
                linhas.append(atual)
                atual = palavra
        linhas.append(atual)
    return [l for l in linhas if l] or [" "]


def png_legenda(texto, est, W, H, caminho):
    """Desenha uma legenda (texto com contorno e caixa) como PNG com fundo transparente."""
    from PIL import Image, ImageDraw
    s = min(W, H) / 1080
    tam, esp, maxw = max(14, round(est["tam"] * s)), round(est["esp"] * s), int(W * est["larg"] / 100)
    minimo = max(14, tam // 2)
    while True:  # se passar de 3 linhas, diminui a letra um pouco (nunca abaixo da metade)
        fonte = _fonte_leg(tam, est["negrito"], est.get("fonte"))
        linhas = _quebrar(texto, fonte, maxw - 2 * round(tam * 0.45))
        if len(linhas) <= 3 or tam <= minimo:
            break
        tam -= 4
    alt_linha = round(tam * 1.2)
    px, py = round(tam * 0.45), round(tam * 0.25)
    largura = max(round(fonte.getlength(l)) for l in linhas)
    w, h = largura + 2 * px + 2 * esp, alt_linha * len(linhas) + 2 * py + 2 * esp
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if est["caixa"] and est["op_caixa"] > 0:
        r, g, b = (int(est["cor_caixa"][i:i + 2], 16) for i in (1, 3, 5))
        d.rounded_rectangle((0, 0, w - 1, h - 1), round(tam * 0.3), fill=(r, g, b, round(255 * est["op_caixa"] / 100)))
    for i, linha in enumerate(linhas):
        x = (w - fonte.getlength(linha)) / 2
        d.text((x, esp + py + i * alt_linha), linha, font=fonte, fill=est["cor"],
               stroke_width=esp, stroke_fill=est["contorno"])
    img.save(caminho)
    return w, h


def png_legenda_previa(texto, est, aspecto, destino_dir):
    """Prévia no navegador: o mesmo desenho do vídeo final."""
    import hashlib
    W, H = TAMANHOS.get(aspecto, TAMANHOS["9:16"])
    est = _estilo_leg(est)
    texto = str(texto or "")[:200]
    chave = hashlib.sha1(json.dumps([texto, est, W, H], sort_keys=True).encode()).hexdigest()[:16]
    nome = f"_leg_{chave}.png"
    destino = os.path.join(destino_dir, nome)
    if not os.path.isfile(destino):
        png_legenda(texto, est, W, H, destino)
    return nome


def _legendas_ok(lista, total):
    """Confere as legendas: tempo dentro do vídeo, texto limpo, no máximo 80."""
    out = []
    for c in (lista if isinstance(lista, list) else [])[:200]:
        if not isinstance(c, dict):
            continue
        texto = "\n".join(l.strip() for l in str(c.get("texto", "")).replace("\r", "").split("\n"))[:200].strip()
        ini = _num(c.get("ini"), 0, 3600, 0)
        fim = min(_num(c.get("fim"), 0, 3600, 0), total)
        if texto and fim - ini >= 0.3 and ini < total:
            out.append({"ini": ini, "fim": fim, "texto": texto})
    out.sort(key=lambda c: c["ini"])
    for a, b in zip(out, out[1:]):  # a legenda mais nova vale; a anterior termina onde a nova começa
        if a["fim"] > b["ini"]:
            a["fim"] = b["ini"]
    return [c for c in out if c["fim"] - c["ini"] >= 0.3][:80]


def _tam(aspecto, qualidade):
    """Tamanho do quadro de saída (o rascunho usa metade, para exportar bem mais rápido)."""
    f = QUALIDADES[qualidade][0]
    W, H = TAMANHOS[aspecto]
    return max(2, round(W * f / 2) * 2), max(2, round(H * f / 2) * 2)


def _visual(s, k):
    """Filtros do trecho; k = escala do quadro (para o desfoque acompanhar o tamanho)."""
    f = []
    cl = s.get("contraluz", 0)
    if s["brilho"] or s["contraste"] != 1 or s["sat"] != 1 or cl:
        f.append(f"eq=brightness={s['brilho'] + 0.35 * cl:.3f}:contrast={s['contraste'] * (1 - 0.15 * cl):.3f}:saturation={s['sat']:.3f}")
    if s["pb"]:
        f.append("hue=s=0")
    if s["sepia"]:
        f.append("colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131:0")
    # lote 93: ganhos de cor identicos aos da previa (ganhosCor93)
    verde, magenta, rose, vermelho = (s.get("verde", 0), s.get("magenta", 0),
                                      s.get("rose", 0), s.get("vermelho", 0))
    if verde or magenta or rose or vermelho:
        gr = (1 + 0.45 * vermelho) * (1 + 0.35 * magenta) * (1 + 0.30 * rose) * (1 - 0.45 * verde)
        gg = (1 + 0.35 * verde) * (1 - 0.45 * magenta) * (1 - 0.15 * rose) * (1 - 0.35 * vermelho)
        gb = (1 + 0.35 * magenta) * (1 + 0.10 * rose) * (1 - 0.45 * verde) * (1 - 0.35 * vermelho)
        f.append(f"colorchannelmixer={gr:.4f}:0:0:0:0:{gg:.4f}:0:0:0:0:{gb:.4f}:0")
    if s.get("negativo"):
        a = s["negativo"]  # mistura com o invertido: val*(1-2a)+255a
        expr = f"val*{1 - 2 * a:.4f}+{255 * a:.2f}"
        f.append(f"lutrgb=r={expr}:g={expr}:b={expr}")
    if s["blur"] > 0:
        f.append(f"gblur=sigma={s['blur'] * k:.2f}")
    if s.get("pixel"):
        bloco = max(2, round(s["pixel"] * k))
        f.append(f"pixelize=w={bloco}:h={bloco}")
    if s["nitidez"] > 0:
        f.append(f"unsharp=5:5:{s['nitidez']:.2f}")
    if s["vinheta"]:
        f.append("vignette=PI/4")
    if s.get("lut"):
        caminho = s["lut"].replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        f.append(f"lut3d=file='{caminho}':interp=tetrahedral")
    if s.get("preto"):
        f.append("drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill")
    return ",".join(f)


def _efeito(s, W, H, D):
    """Efeito do trecho: fade (entra e sai do preto) ou zoom lento para dentro/fora."""
    if s["efeito"] == "fade" and D >= 1:
        return f"fade=t=in:st=0:d=0.4,fade=t=out:st={D - 0.4:.3f}:d=0.4"
    if s["efeito"] in ("zoomin", "zoomout"):
        z = f"(1+0.15*t/{D:.3f})" if s["efeito"] == "zoomin" else f"(1.15-0.15*t/{D:.3f})"
        return f"scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame,crop={W}:{H}"
    return ""


def _centro(c, W, H):
    fx, fy = REL.get(c["pos"], (c["x"] / 100, c["y"] / 100))
    return round(fx * W), round(fy * H)


def _fx(c, pop_ok):
    """Entrada e saída da camada: 'pop' cresce de 0 a 100%, 'fade' aparece/some suavemente."""
    pre = "scale=w='max(2,iw*min(1,t/0.25))':h=-1:eval=frame," if c["entrada"] == "pop" and pop_ok else ""
    fx = pre + f"setpts=PTS+{c['t0']:.3f}/TB"
    if c["entrada"] == "fade" or (c["entrada"] == "pop" and not pop_ok):
        fx += f",fade=t=in:st={c['t0']:.3f}:d=0.25:alpha=1"
    if c["saida"] == "fade":
        fx += f",fade=t=out:st={max(c['t0'], c['t0'] + c['dur'] - 0.25):.3f}:d=0.25:alpha=1"
    return fx


def _png_pip(c, tmp, k):
    """Máscara (cantos redondos) e moldura do PiP, desenhadas com o Pillow."""
    from PIL import Image, ImageDraw
    pw = c["pw"]
    ph = max(40, round(pw * c["h"] / c["w"] / 2) * 2)
    mascara = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, pw - 1, ph - 1), min(c["redondo"], pw // 2, ph // 2), fill=255)
    caminho_m = os.path.join(tmp, f"pipm{k}.png")
    mascara.save(caminho_m)
    caminho_f = None
    e = c["espessura"]
    if e:
        moldura = Image.new("RGBA", (pw + 2 * e, ph + 2 * e), (0, 0, 0, 0))
        ImageDraw.Draw(moldura).rounded_rectangle((0, 0, pw + 2 * e - 1, ph + 2 * e - 1), c["redondo"] + e, fill=c["contorno"])
        caminho_f = os.path.join(tmp, f"pipf{k}.png")
        moldura.save(caminho_f)
    return ph, caminho_m, caminho_f


def _kf_em(c, u, chave, padrao):
    p = c.get("kf") or []
    if not p:
        return padrao
    if u <= p[0]["t"]:
        return p[0][chave]
    if u >= p[-1]["t"]:
        return p[-1][chave]
    for a, b in zip(p, p[1:]):
        if a["t"] <= u <= b["t"]:
            f = (u - a["t"]) / max(0.001, b["t"] - a["t"])
            return a[chave] + (b[chave] - a[chave]) * f
    return padrao


def _camadas(proj, ent, filt, n, W, H, tmp):
    """Coloca texto, balão, forma, foto e PiP por cima do vídeo, nos segundos escolhidos."""
    cur, idx, audios = "vv", n, []
    for k, c in enumerate(proj.get("camadas", [])):
        cx, cy = _centro(c, W, H)
        pos = f"x={cx}-w/2:y={cy}-h/2:eof_action=pass:repeatlast=0"
        if c.get("kf") and c["tipo"] == "pip":
            # posicao animada por expressao (t = segundo do video final)
            px = [{"t": round(c["t0"] + p["t"], 3), "v": p["x"] / 100 * W} for p in c["kf"]]
            py = [{"t": round(c["t0"] + p["t"], 3), "v": p["y"] / 100 * H} for p in c["kf"]]
            pos = f"x='{_expr_kf(px, 'v')}-w/2':y='{_expr_kf(py, 'v')}-h/2':eof_action=pass:repeatlast=0"
        if c["tipo"] == "pip":
            if c.get("sem_fundo") or c["clip"].lower().endswith(".webm"):
                # remover fundo: chroma key na cor guardada; o que sobra e
                # transparente e o video de baixo aparece (V2/V3 empilhados)
                ph = max(40, round(c["pw"] * c["h"] / c["w"] / 2) * 2)
                dec = {"vp9": "libvpx-vp9", "vp8": "libvpx"}.get(c.get("codec"))
                ent += (["-c:v", dec] if dec else []) + ["-i", c["clip"]]
                if c.get("som") and acabamento.tem_audio(c["clip"]):
                    atraso = int(c["t0"] * 1000)
                    filt.append(f"[{idx}:a]atrim=start={c['ini']:.3f}:end={c['fim']:.3f},asetpts=PTS-STARTPTS,{_atempo(c['vel'])},"
                                f"volume={c['vol'] / 100:.2f},aresample=44100,aformat=channel_layouts=stereo,adelay={atraso}|{atraso}[pa{k}]")
                    audios.append(f"pa{k}")
                cor = "0x" + c["fundo_cor"].lstrip("#").upper()
                chave = f"chromakey={cor}:{c['fundo_tol']:.2f}:0.08," if c.get("sem_fundo") else ""
                filt.append(f"[{idx}:v]trim=start={c['ini']:.3f}:end={c['fim']:.3f},setpts=(PTS-STARTPTS)/{c['vel']:.4f},"
                            f"fps=30,scale={c['pw']}:{ph},setsar=1,format=rgba,"
                            f"{chave}"
                            f"colorchannelmixer=aa={c['opac'] / 100:.2f},{_fx(c, False)}[pp{k}]")
                filt.append(f"[{cur}][pp{k}]overlay={pos}[m{k}]")
                idx += 1
                cur = f"m{k}"
                continue
            ph, mascara, moldura = _png_pip(c, tmp, k)
            if moldura:
                ent += ["-loop", "1", "-framerate", "30", "-t", f"{c['dur'] + 0.1:.3f}", "-i", moldura]
                filt.append(f"[{idx}:v]format=rgba,{_fx(c, False)}[f{k}]")
                filt.append(f"[{cur}][f{k}]overlay={pos}[mf{k}]")
                cur, idx = f"mf{k}", idx + 1
            ent += ["-i", c["clip"], "-loop", "1", "-framerate", "30", "-t", f"{c['dur'] + 0.2:.3f}", "-i", mascara]
            if c.get("som") and acabamento.tem_audio(c["clip"]):  # som do PiP, começando quando ele aparece
                atraso = int(c["t0"] * 1000)
                filt.append(f"[{idx}:a]atrim=start={c['ini']:.3f}:end={c['fim']:.3f},asetpts=PTS-STARTPTS,{_atempo(c['vel'])},"
                            f"volume={c['vol'] / 100:.2f},aresample=44100,aformat=channel_layouts=stereo,adelay={atraso}|{atraso}[pa{k}]")
                audios.append(f"pa{k}")
            filt.append(f"[{idx}:v]trim=start={c['ini']:.3f}:end={c['fim']:.3f},setpts=(PTS-STARTPTS)/{c['vel']:.4f},"
                        f"fps=30,scale={c['pw']}:{ph},setsar=1,format=rgba[pv{k}]")
            filt.append(f"[{idx + 1}:v]format=gray,scale={c['pw']}:{ph}[mk{k}]")
            filt.append(f"[pv{k}][mk{k}]alphamerge,colorchannelmixer=aa={c['opac'] / 100:.2f},{_fx(c, False)}[pp{k}]")
            filt.append(f"[{cur}][pp{k}]overlay={pos}[m{k}]")
            idx += 2
        elif c.get("kf"):
            # keyframes: fatias de 0,25 s, cada uma com posicao/opacidade do meio
            arquivo = os.path.join(tmp, f"cam{k}.png")
            acabamento.png_objeto(c["obj"], arquivo)
            fatias = max(1, min(48, int(c["dur"] / 0.25) + 1))
            passo = c["dur"] / fatias
            for j in range(fatias):
                meio = (j + 0.5) * passo
                alfa = _kf_em(c, meio, "opac", 100) / 100
                if c["entrada"] == "fade":
                    alfa *= min(1.0, meio / 0.25)
                if c["saida"] == "fade":
                    alfa *= max(0.0, min(1.0, (c["dur"] - meio) / 0.25))
                cxk = round(_kf_em(c, meio, "x", c["x"]) / 100 * W)
                cyk = round(_kf_em(c, meio, "y", c["y"]) / 100 * H)
                ent += ["-loop", "1", "-framerate", "30", "-t", f"{passo + 0.05:.3f}", "-i", arquivo]
                filt.append(f"[{idx}:v]format=rgba,colorchannelmixer=aa={alfa:.3f},"
                            f"setpts=PTS+{c['t0'] + j * passo:.3f}/TB[o{k}_{j}]")
                filt.append(f"[{cur}][o{k}_{j}]overlay=x={cxk}-w/2:y={cyk}-h/2:eof_action=pass:repeatlast=0[m{k}_{j}]")
                cur, idx = f"m{k}_{j}", idx + 1
            continue
        else:
            arquivo = os.path.join(tmp, f"cam{k}.png")
            acabamento.png_objeto(c["obj"], arquivo)
            ent += ["-loop", "1", "-framerate", "30", "-t", f"{c['dur'] + 0.1:.3f}", "-i", arquivo]
            filt.append(f"[{idx}:v]format=rgba,{_fx(c, True)}[o{k}]")
            filt.append(f"[{cur}][o{k}]overlay={pos}[m{k}]")
            idx += 1
        cur = f"m{k}"
    return cur, audios


def _legendas(proj, ent, filt, cur, W, H, tmp):
    """Coloca as legendas por cima de tudo, cada uma só durante o seu tempo."""
    est = proj["estilo_leg"]
    idx = sum(1 for x in ent if x == "-i")
    cy_base = (POS_LEG[est["pos"]] + est["dy"] / 100) * H
    for k, c in enumerate(proj["legendas"]):
        arquivo = os.path.join(tmp, f"leg{k}.png")
        w, h = png_legenda(c["texto"], est, W, H, arquivo)
        dur = c["fim"] - c["ini"]
        cy = round(min(max(cy_base, h / 2), H - h / 2))  # nunca sai do quadro
        ent += ["-loop", "1", "-framerate", "30", "-t", f"{dur + 0.1:.3f}", "-i", arquivo]
        fx = f"setpts=PTS+{c['ini']:.3f}/TB"
        if est["anim"] == "fade" and dur >= 0.8:
            fx += f",fade=t=in:st={c['ini']:.3f}:d=0.15:alpha=1,fade=t=out:st={c['fim'] - 0.15:.3f}:d=0.15:alpha=1"
        filt.append(f"[{idx}:v]format=rgba,{fx}[lg{k}]")
        filt.append(f"[{cur}][lg{k}]overlay=x=(W-w)/2:y={cy}-h/2:eof_action=pass:repeatlast=0[ml{k}]")
        cur, idx = f"ml{k}", idx + 1
    return cur


def _finaliza_audio(proj, ent, filt, voz, pips, total, so_escolhido=False, mono=False):
    """Monta o som final a partir da voz dos clipes (rotulo voz ou None), dos PiPs e do
    bloco de audio escolhido (pedacos). Devolve o rotulo final ou None.
    Tratamentos: limpeza/voz no alvo escolhido -> fades nas pontas do bloco ->
    auto-ducking da trilha -> loudness por ultimo (-16 LUFS estereo, -19 mono)."""
    cfg = proj.get("audio") or _audio_cfg(None)
    mix = []
    if voz and not so_escolhido:
        if cfg["alvo"] in ("voz", "ambos") and _cadeia_voz(cfg):
            filt.append(f"[{voz}]" + ",".join(_cadeia_voz(cfg)) +
                        ",aresample=44100,aformat=channel_layouts=stereo[voztrat]")
            voz = "voztrat"
        mix.append(voz)
    if not so_escolhido:
        mix += list(pips or [])
    mus = None
    if proj.get("musica"):
        pecas = proj.get("mus_pecas") or [{"ini": proj.get("mus_ini", 0) or 0,
                                           "fim": proj.get("mus_fim") or total, "fonte": 0.0}]
        precisa = max(p["fonte"] + max(0.1, p["fim"] - p["ini"]) for p in pecas) + 1
        ent += ["-stream_loop", "-1", "-t", f"{precisa:.3f}", "-i", proj["musica"]]
        idx_m = sum(1 for x in ent if x == "-i") - 1
        rotulos = []
        for k, p in enumerate(pecas):
            dur = max(0.1, p["fim"] - p["ini"])
            cadeia = [f"atrim=start={p['fonte']:.3f}:end={p['fonte'] + dur:.3f}", "asetpts=PTS-STARTPTS",
                      f"volume={proj['mvol'] / 100:.2f}", "aresample=44100"]
            if not mono:
                cadeia.append("aformat=channel_layouts=stereo")
            tratar = cfg["alvo"] in ("escolhido", "ambos")
            if tratar:
                cadeia += _cadeia_limpeza(cfg)
            if cfg["silencio"]:
                # pausa longa vira curtinha cortando trechos e puxando o resto;
                # o bloco mantem o tamanho (apad no fim), o video nao dessincroniza
                trechos = _trechos_sem_pausa_longa(proj["musica"], p["fonte"], dur,
                                                   cfg["silencio_de"], cfg["silencio_para"],
                                                   _cadeia_limpeza(cfg) if tratar else None)
                if len(trechos) > 1 or trechos[0][1] < dur - 0.02:
                    filt.append(f"[{idx_m}:a]" + ",".join(cadeia) + f"[muspre{k}]")
                    filt.append(f"[muspre{k}]asplit={len(trechos)}" +
                                "".join(f"[muspre{k}_{j}]" for j in range(len(trechos))))
                    for j, (a, b) in enumerate(trechos):
                        filt.append(f"[muspre{k}_{j}]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS[must{k}_{j}]")
                    filt.append("".join(f"[must{k}_{j}]" for j in range(len(trechos))) +
                                f"concat=n={len(trechos)}:v=0:a=1[muspos{k}]")
                    cadeia = [f"anull"]  # continua do rotulo muspos, nao da entrada
                    entrada = f"[muspos{k}]"
                else:
                    entrada = f"[{idx_m}:a]"
            else:
                entrada = f"[{idx_m}:a]"
            if tratar:
                cadeia += _cadeia_voz_resto(cfg)
            # fades so nas pontas de fora do bloco (o corte do meio nao mergulha)
            if cfg["fades"]:
                fd = min(cfg["fade_ms"] / 1000.0, dur / 2)
                if k == 0:
                    cadeia.append(f"afade=t=in:st=0:d={fd:.3f}")
                if k == len(pecas) - 1:
                    cadeia.append(f"afade=t=out:st={max(0, dur - fd):.3f}:d={fd:.3f}")
            elif k == len(pecas) - 1:  # comportamento de sempre: some suave no fim
                fade_d = min(1.0, dur)
                cadeia.append(f"afade=t=out:st={max(0, dur - fade_d):.3f}:d={fade_d:.3f}")
            atraso = int(round(p["ini"] * 1000))
            cadeia += [f"apad=whole_dur={dur:.3f}", f"atrim=0:{dur:.3f}", "asetpts=PTS-STARTPTS",
                       f"adelay={atraso}" if mono else f"adelay={atraso}|{atraso}"]
            filt.append(entrada + ",".join(cadeia) + f"[musp{k}]")
            rotulos.append(f"musp{k}")
        if len(rotulos) > 1:
            filt.append("".join(f"[{r}]" for r in rotulos) +
                        f"amix=inputs={len(rotulos)}:duration=longest:normalize=0[mus]")
            mus = "mus"
        else:
            mus = rotulos[0]
    if not so_escolhido:
        for k, a in enumerate(proj.get("audios_extra") or []):
            ent += ["-stream_loop", "-1", "-t", f"{a['fonte'] + max(0.1, a['fim'] - a['ini']) + 1:.3f}",
                    "-i", a["arquivo"]]
            idx_a = sum(1 for x in ent if x == "-i") - 1
            dur_a = max(0.1, a["fim"] - a["ini"])
            atraso = int(round(a["ini"] * 1000))
            cadeia = [f"atrim=start={a['fonte']:.3f}:end={a['fonte'] + dur_a:.3f}",
                      "asetpts=PTS-STARTPTS", f"volume={a['vol'] / 100:.2f}",
                      "aresample=44100"]
            if not mono:
                cadeia.append("aformat=channel_layouts=stereo")
            cadeia += [f"apad=whole_dur={dur_a:.3f}", f"atrim=0:{dur_a:.3f}",
                       "asetpts=PTS-STARTPTS",
                       f"adelay={atraso}" if mono else f"adelay={atraso}|{atraso}"]
            filt.append(f"[{idx_a}:a]" + ",".join(cadeia) + f"[a3_{k}]")
            mix.append(f"a3_{k}")
    if mus and cfg["ducking"] and voz and not so_escolhido:
        ratio = {"leve": 4, "medio": 8, "forte": 14}[cfg["duck_nivel"]]
        filt.append(f"[{voz}]asplit=2[vozmix][vozchave]")
        filt.append(f"[{mus}][vozchave]sidechaincompress=threshold=0.02:ratio={ratio}:"
                    "attack=20:release=300[musduck]")
        mix = ["vozmix" if m == voz else m for m in mix] + ["musduck"]
    elif mus:
        mix.append(mus)
    if not mix:
        return None
    if len(mix) > 1:
        filt.append("".join(f"[{x}]" for x in mix) +
                    f"amix=inputs={len(mix)}:duration=longest:normalize=0[amixfinal]")
        final = "amixfinal"
    else:
        final = mix[0]
    if cfg["loudness"]:
        alvo = -19 if mono else -16
        filt.append(f"[{final}]loudnorm=I={alvo}:TP=-1.5:LRA=11,aresample=44100[aout]")
        final = "aout"
    return final



def _fila_entradas(ent):
    """Fila maior por entrada: sem isso o ffmpeg as vezes trava (deadlock)
    com varias entradas + overlay + amix - visto no teste das faixas 77."""
    saida = []
    for item in ent:
        if item == "-i":
            saida += ["-thread_queue_size", "4096"]
        saida.append(item)
    return saida

def comando(proj, saida, tmp):
    """Monta o comando do ffmpeg para a linha do tempo (trecho a trecho, com velocidade e proporção)."""
    preset, crf = QUALIDADES[proj["qualidade"]][1:]
    W, H = _tam(proj["aspecto"], proj["qualidade"])
    k = min(W, H) / 1080
    segs = proj["segmentos"]
    n = len(segs)
    audios = [True if s.get("buraco") else acabamento.tem_audio(s["clip"]) for s in segs]
    com_audio = any(audios)
    tem_trans = any(s.get("trans") in TRANSICOES and s.get("trans_dur", 0) > 0 for s in segs[1:])
    ent, filt, entrada_de = [], [], []
    for i, s in enumerate(segs):
        entrada_de.append(sum(1 for x in ent if x == "-i"))
        if s.get("buraco"):
            ent += ["-f", "lavfi", "-i",
                    f"color=c=black:size={W}x{H}:rate=30:duration={s['fim']:.3f}",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        else:
            ent += ["-i", s["clip"]]
        dur_saida = (s["fim"] - s["ini"]) / s["vel"]
        v = f"[{entrada_de[i]}:v]trim=start={s['ini']:.3f}:end={s['fim']:.3f},setpts=(PTS-STARTPTS)/{s['vel']:.4f},fps=30,"
        if proj["modo"] == "borrar":
            v += (f"split[a{i}][b{i}];[a{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:5[bg{i}];"
                  f"[b{i}]scale={W}:{H}:force_original_aspect_ratio=decrease[fg{i}];"
                  f"[bg{i}][fg{i}]overlay=(W-w)/2:(H-h)/2,setsar=1[f{i}]")
        elif proj["modo"] == "cobrir":
            v += f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[f{i}]"
        else:
            v += f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black,setsar=1[f{i}]"
        filt.append(v)
        extra = ",".join(x for x in (_visual(s, k), _efeito(s, W, H, dur_saida)) if x)
        norm = ",format=yuv420p,fps=30,settb=1/30,setsar=1" if tem_trans else ""  # o xfade pede formato igual dos dois lados
        filt.append(f"[f{i}]{extra or 'null'}{norm}[v{i}]")
        if com_audio:  # trecho sem som ganha silêncio, para o concat fechar
            if audios[i]:
                ai = entrada_de[i] + (1 if s.get("buraco") else 0)
                if s.get("kf_vol"):
                    vol = f"volume='{_expr_kf(s['kf_vol'], 'vol', 0.01)}':eval=frame"
                else:
                    vol = f"volume={s['vol'] / 100:.2f}"
                filt.append(f"[{ai}:a]atrim=start={s['ini']:.3f}:end={s['fim']:.3f},asetpts=PTS-STARTPTS,{_atempo(s['vel'])},"
                            f"{vol},aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur={dur_saida:.3f}[a{i}]")
            else:
                filt.append(f"anullsrc=r=44100:cl=stereo,atrim=0:{dur_saida:.3f},asetpts=PTS-STARTPTS[a{i}]")
    if not tem_trans:
        if com_audio:
            filt.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vv][aa]")
        else:
            filt.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[vv]")
    else:
        # junta um trecho de cada vez: onde ha transicao, o xfade sobrepoe os dois
        # e o acrossfade cruza o som no mesmo tempo, para nao estalar
        cur_v, cur_a = "v0", "a0"
        acc = (segs[0]["fim"] - segs[0]["ini"]) / segs[0]["vel"]
        for i in range(1, n):
            s = segs[i]
            d = (s["fim"] - s["ini"]) / s["vel"]
            td = s.get("trans_dur", 0) if s.get("trans") in TRANSICOES else 0
            if td > 0:
                filt.append(f"[{cur_v}][v{i}]xfade=transition={TRANSICOES[s['trans']]}:duration={td:.3f}:offset={acc - td:.3f}[xv{i}]")
                if com_audio:
                    filt.append(f"[{cur_a}][a{i}]acrossfade=d={td:.3f}:c1=tri:c2=tri[xa{i}]")
                    cur_a = f"xa{i}"
                acc += d - td
            else:
                filt.append(f"[{cur_v}][v{i}]concat=n=2:v=1:a=0,fps=30,settb=1/30,format=yuv420p,setsar=1[xv{i}]")
                if com_audio:
                    filt.append(f"[{cur_a}][a{i}]concat=n=2:v=0:a=1,aresample=44100,aformat=channel_layouts=stereo[xa{i}]")
                    cur_a = f"xa{i}"
                acc += d
            cur_v = f"xv{i}"
        filt.append(f"[{cur_v}]null[vv]")
        if com_audio:
            filt.append(f"[{cur_a}]anull[aa]")
    final, audios_pip = _camadas(proj, ent, filt, sum(1 for x in ent if x == "-i"), W, H, tmp)
    final = _legendas(proj, ent, filt, final, W, H, tmp)
    total = sum((s["fim"] - s["ini"]) / s["vel"] for s in segs) - sum(s.get("trans_dur", 0) for s in segs[1:])
    rotulo_audio = _finaliza_audio(proj, ent, filt, "aa" if com_audio else None, audios_pip, total)
    cmd = ["ffmpeg", "-y"] + _fila_entradas(ent) + ["-filter_complex", ";".join(filt), "-map", f"[{final}]"]
    if rotulo_audio:
        cmd += ["-map", f"[{rotulo_audio}]", "-c:a", "aac", "-b:a", "192k"]
    return cmd + ["-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p", "-r", "30",
                  "-t", f"{max(0.1, total):.3f}", "-movflags", "+faststart", saida]



def _rodar_export(cmd, total):
    """Roda o ffmpeg do export. O grafo com varias entradas + overlay + amix
    as vezes trava sem erro (deadlock intermitente, visto no teste 77): se
    passar do tempo razoavel, mata e tenta de novo, ate 3 vezes."""
    limite = min(1800, max(90, total * 15 + 60))
    ultimo = None
    for tentativa in range(3):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                               timeout=limite,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except subprocess.TimeoutExpired:
            ultimo = "o ffmpeg travou e foi reiniciado"
            continue
        if r.returncode == 0:
            return
        raise RuntimeError("Erro no ffmpeg: " + (r.stderr or "")[-600:])
    raise RuntimeError("Erro no ffmpeg: " + (ultimo or "travou 3 vezes seguidas"))

def exportar(proj, destino):
    """Roda o ffmpeg num arquivo temporário e só coloca o vídeo na pasta quando estiver completo."""
    tmp = tempfile.mkdtemp(prefix="editor_")
    try:
        parcial = os.path.join(tmp, "parcial.mp4")
        segs = proj["segmentos"]
        total = sum((s["fim"] - s["ini"]) / s["vel"] for s in segs)
        _rodar_export(comando(proj, parcial, tmp), total)
        shutil.move(parcial, destino)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def exportar_mp3(dados, pasta, resolver_foto, pasta_musicas, pasta_luts=None):
    """Gera o MP3 na pasta musicas/exports, sem sobrescrever: audio final do video
    (mesma mistura do Compartilhar) ou so o audio escolhido ja tratado."""
    import datetime
    proj = validar(dados, pasta, resolver_foto, pasta_musicas, pasta_luts)
    kbps = 128 if int(_num(dados.get("mp3_kbps"), 0, 999, 192)) == 128 else 192
    so_escolhido = dados.get("mp3_fonte") == "escolhido"
    if so_escolhido and not proj.get("musica"):
        raise ValueError("escolha uma musica ou narracao primeiro")
    segs = proj["segmentos"]
    total = sum((s["fim"] - s["ini"]) / s["vel"] for s in segs) - sum(s.get("trans_dur", 0) for s in segs[1:])
    ent, filt, voz, pips = [], [], None, []
    if not so_escolhido:
        audios = [True if s.get("buraco") else acabamento.tem_audio(s["clip"]) for s in segs]
        com_audio = any(audios)
        tem_trans = any(s.get("trans") in TRANSICOES and s.get("trans_dur", 0) > 0 for s in segs[1:])
        for i, s in enumerate(segs):
            ent += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"] if s.get("buraco") else ["-i", s["clip"]]
            if com_audio:
                dur_saida = (s["fim"] - s["ini"]) / s["vel"]
                if audios[i]:
                    vol = (f"volume='{_expr_kf(s['kf_vol'], 'vol', 0.01)}':eval=frame"
                           if s.get("kf_vol") else f"volume={s['vol'] / 100:.2f}")
                    filt.append(f"[{i}:a]atrim=start={s['ini']:.3f}:end={s['fim']:.3f},asetpts=PTS-STARTPTS,{_atempo(s['vel'])},"
                                f"{vol},aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur={dur_saida:.3f}[a{i}]")
                else:
                    filt.append(f"anullsrc=r=44100:cl=stereo,atrim=0:{dur_saida:.3f},asetpts=PTS-STARTPTS[a{i}]")
        if com_audio:
            if not tem_trans:
                filt.append("".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[aa]")
            else:
                cur_a = "a0"
                for i in range(1, len(segs)):
                    s = segs[i]
                    td = s.get("trans_dur", 0) if s.get("trans") in TRANSICOES else 0
                    if td > 0:
                        filt.append(f"[{cur_a}][a{i}]acrossfade=d={td:.3f}:c1=tri:c2=tri[xa{i}]")
                    else:
                        filt.append(f"[{cur_a}][a{i}]concat=n=2:v=0:a=1,aresample=44100,aformat=channel_layouts=stereo[xa{i}]")
                    cur_a = f"xa{i}"
                filt.append(f"[{cur_a}]anull[aa]")
            voz = "aa"
        for k, c in enumerate(proj.get("camadas", [])):
            if c["tipo"] == "pip" and c.get("som") and acabamento.tem_audio(c["clip"]):
                ent += ["-i", c["clip"]]
                idx = sum(1 for x in ent if x == "-i") - 1
                atraso = int(c["t0"] * 1000)
                filt.append(f"[{idx}:a]atrim=start={c['ini']:.3f}:end={c['fim']:.3f},asetpts=PTS-STARTPTS,{_atempo(c['vel'])},"
                            f"volume={c['vol'] / 100:.2f},aresample=44100,aformat=channel_layouts=stereo,adelay={atraso}|{atraso}[pa{k}]")
                pips.append(f"pa{k}")
    mono = bool(so_escolhido and proj.get("musica") and info(proj["musica"]).get("canais") == 1)
    rotulo = _finaliza_audio(proj, ent, filt, voz, pips, total, so_escolhido=so_escolhido, mono=mono)
    if not rotulo:
        raise ValueError("esse video nao tem audio para exportar")
    destino_dir = os.path.join(pasta_musicas[0] if isinstance(pasta_musicas, list) else pasta_musicas, "exports")
    os.makedirs(destino_dir, exist_ok=True)
    base = ("audio-escolhido-" if so_escolhido else "audio-final-") + \
        datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + f"-{kbps}kbps"
    nome, n = base + ".mp3", 2
    while os.path.exists(os.path.join(destino_dir, nome)):
        nome = f"{base}-{n}.mp3"
        n += 1
    destino = os.path.join(destino_dir, nome)
    tmp = destino + ".tmp.mp3"
    cmd = ["ffmpeg", "-y"] + _fila_entradas(ent) + ["-filter_complex", ";".join(filt), "-map", f"[{rotulo}]",
                                    "-t", f"{max(0.1, total):.3f}", "-codec:a", "libmp3lame",
                                    "-b:a", f"{kbps}k", tmp]
    try:
        _rodar_export(cmd, total)
        os.replace(tmp, destino)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise
    return {"nome": nome, "pasta": "musicas/exports", "kbps": kbps}


# ---------- projetos salvos (um arquivo .json por projeto, na pasta "projetos") ----------
_RESERVADOS = {"con", "prn", "aux", "nul", "com1", "com2", "com3", "com4", "lpt1", "lpt2", "lpt3"}
AUTO = "_automatico"  # cópia de segurança do último trabalho; não aparece na lista


def _nome_projeto(nome):
    import re
    nome = re.sub(r"[^\w\- ]+", "", str(nome or "")).strip().lstrip("_").strip()[:60].strip()
    if nome.lower() in _RESERVADOS:
        nome += " (projeto)"
    return nome


def salvar_projeto(pasta, nome, dados, auto=False):
    """Grava o projeto inteiro ou nada (escreve num arquivo temporário e troca no final)."""
    nome = AUTO if auto else _nome_projeto(nome)
    if not nome:
        raise ValueError("de um nome ao projeto")
    if not isinstance(dados, dict) or not isinstance(dados.get("segs"), list):
        raise ValueError("projeto invalido")
    texto = json.dumps(dados, ensure_ascii=False)
    if len(texto) > 2_000_000:
        raise ValueError("projeto grande demais")
    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, nome + ".json")
    with open(caminho + ".tmp", "w", encoding="utf-8") as f:
        f.write(texto)
    os.replace(caminho + ".tmp", caminho)
    return nome


def _caminho_projeto(pasta, nome):
    nome = AUTO if nome == AUTO else _nome_projeto(nome)
    return os.path.join(pasta, nome + ".json") if nome else ""


def listar_projetos(pasta):
    try:
        nomes = [n[:-5] for n in os.listdir(pasta) if n.endswith(".json") and not n.startswith("_")]
    except OSError:
        return []
    itens = [{"nome": n, "quando": os.path.getmtime(os.path.join(pasta, n + ".json"))} for n in nomes]
    return sorted(itens, key=lambda i: i["quando"], reverse=True)


def ler_projeto(pasta, nome):
    caminho = _caminho_projeto(pasta, nome)
    if not caminho or not os.path.isfile(caminho):
        return None
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def apagar_projeto(pasta, nome):
    caminho = _caminho_projeto(pasta, nome)
    if caminho and os.path.isfile(caminho):
        os.remove(caminho)
        return True
    return False
