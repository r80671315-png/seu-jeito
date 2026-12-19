"""Passo 3+4 do 3D: importar elemento 3D ja renderizado e (se houver)
gerar cena simples no Blender, sem prometer o que a GeForce 210 nao faz.

O fluxo e o do brief: cena 3D vira PNG com alpha (Three.js, Blender ou
qualquer programa) -> aqui valida e vira um WebM com alpha guardado na
pasta de clipes -> o Editor coloca como camada V2/V3 sincronizada e o
export compoe com overlay do ffmpeg (xfade continua nas transicoes dos
trechos, como ja era). WebM com alpha de fora entra pelo mesmo caminho.

Validacao antes de aceitar: numeracao seguida (sem buraco nem repetido),
todos os quadros do mesmo tamanho e transparencia de verdade (alpha que
deixa o video de baixo aparecer). Sem isso o elemento taparia o produto.

Blender: so detecta. Se nao estiver instalado, NADA e instalado aqui -
devolve a instrucao e o limite honesto. Se um dia estiver, gera cena
simples (texto ou objeto + particulas leves) em processo separado, com
prioridade baixa, aviso de tempo e botao de cancelar; a tela nao trava.
Fisica de tecido/fluido e ray tracing pesado nao sao prometidos neste PC.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import threading
import time
import unicodedata
import zipfile

SEM_JANELA = getattr(subprocess, "CREATE_NO_WINDOW", 0)
ABAIXO_NORMAL = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0x00004000) \
    if os.name == "nt" else 0
FPS_OK = (12, 15, 24, 25, 30, 60)
MAX_QUADROS = 1800          # 60 s a 30 fps: elemento 3D, nao filme inteiro
MAX_LADO = 3840
MAX_ZIP_BYTES = 800 * 1024 * 1024
_JOBS = {}
_TRAVA = threading.Lock()


def _slug(nome, padrao="elemento-3d"):
    s = unicodedata.normalize("NFKD", str(nome or ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()[:48]
    return s or padrao


def _nome_livre(pasta, nome):
    base, ext = os.path.splitext(nome)
    cand, n = nome, 2
    while os.path.exists(os.path.join(pasta, cand)):
        cand = "%s-%d%s" % (base, n, ext)
        n += 1
    return cand


def _fps(v):
    try:
        v = int(round(float(v)))
    except (TypeError, ValueError):
        v = 30
    return v if v in FPS_OK else 30


def _numero(nome):
    """Ultimo numero do nome: 'fogo_0042.png' -> 42. Sem numero, None."""
    achados = re.findall(r"\d+", os.path.splitext(os.path.basename(nome))[0])
    return int(achados[-1]) if achados else None


def _prefixo(nome):
    return re.sub(r"\d+(?=\.[^.]+$)", "#", os.path.basename(nome).lower())


# ---------------- validacao da sequencia ----------------

def validar_quadros(caminhos):
    """[(caminho,...)] -> (ordenados, info) ou levanta ValueError em PT."""
    from PIL import Image
    pngs = [c for c in caminhos if str(c).lower().endswith(".png")]
    if len(pngs) < 2:
        raise ValueError("achei menos de 2 quadros PNG — sequência 3D precisa "
                         "de vários quadros numerados (ex.: fogo_0001.png, "
                         "fogo_0002.png…).")
    if len(pngs) > MAX_QUADROS:
        raise ValueError("são %d quadros; o limite aqui é %d (elemento curto, "
                         "até 60 s). Corte a sequência e tente de novo."
                         % (len(pngs), MAX_QUADROS))
    grupos = {}
    for c in pngs:
        grupos.setdefault(_prefixo(c), []).append(c)
    if len(grupos) > 1:
        maior = max(grupos.values(), key=len)
        if len(maior) < len(pngs) * 0.8:
            raise ValueError("misturou sequências diferentes na mesma pasta "
                             "(%s). Deixe só uma sequência por vez."
                             % ", ".join(sorted(grupos)[:4]))
        pngs = maior
    sem_num = [os.path.basename(c) for c in pngs if _numero(c) is None]
    if sem_num:
        raise ValueError("quadro sem número no nome: %s. Numere todos "
                         "(…_0001, …_0002) pra ordem ficar certa." % sem_num[0])
    pngs.sort(key=lambda c: _numero(c))
    nums = [_numero(c) for c in pngs]
    repetidos = sorted({n for n in nums if nums.count(n) > 1})
    if repetidos:
        raise ValueError("número repetido na sequência: %s. Cada quadro tem "
                         "que ter um número só dele."
                         % ", ".join(str(n) for n in repetidos[:6]))
    faltando = [n for n in range(nums[0], nums[-1] + 1) if n not in set(nums)]
    if faltando:
        raise ValueError("falta quadro na sequência: %s%s. Renderize de novo "
                         "sem buraco, senão o movimento pula."
                         % (", ".join(str(n) for n in faltando[:8]),
                            "…" if len(faltando) > 8 else ""))
    tamanhos, com_alpha, amostras = set(), 0, []
    passo = max(1, len(pngs) // 9)
    for i, c in enumerate(pngs):
        try:
            with Image.open(c) as im:
                tamanhos.add(im.size)
                if i % passo == 0 or i == len(pngs) - 1:
                    amostras.append(im.convert("RGBA").copy()
                                    if "A" in im.getbands() or
                                    im.mode in ("RGBA", "LA", "PA") else None)
        except Exception:
            raise ValueError("quadro ilegível: %s" % os.path.basename(c))
    if len(tamanhos) > 1:
        raise ValueError("quadros de tamanhos diferentes (%s). Todos têm que "
                         "ter o mesmo tamanho."
                         % ", ".join("%dx%d" % t for t in sorted(tamanhos)[:4]))
    (larg, alt), = tamanhos
    if larg > MAX_LADO or alt > MAX_LADO or larg < 8 or alt < 8:
        raise ValueError("tamanho %dx%d fora do aceito (de 8 até %d por lado)."
                         % (larg, alt, MAX_LADO))
    for im in amostras:
        if im is None:
            continue
        minimo, _maximo = im.getchannel("A").getextrema()
        if minimo < 250:
            com_alpha += 1
    if not com_alpha:
        raise ValueError("esses PNG não têm transparência de verdade (fundo "
                         "fechado). Renderize com fundo transparente/alpha, "
                         "senão o elemento tapa o vídeo inteiro.")
    avisos = []
    if larg % 2 or alt % 2:
        avisos.append("lado ímpar (%dx%d): ajusto pra par na conversão."
                      % (larg, alt))
    return pngs, {"quadros": len(pngs), "largura": larg, "altura": alt,
                  "primeiro": nums[0], "ultimo": nums[-1], "avisos": avisos}


def _previa_xadrez(im_rgba, destino):
    """Quadro do meio sobre xadrez: da pra ver onde e transparente."""
    from PIL import Image, ImageDraw
    im = im_rgba.copy()
    im.thumbnail((480, 480))
    fundo = Image.new("RGB", im.size, (235, 235, 235))
    d = ImageDraw.Draw(fundo)
    lado = 16
    for y in range(0, im.height, lado):
        for x in range(0, im.width, lado):
            if (x // lado + y // lado) % 2:
                d.rectangle([x, y, x + lado - 1, y + lado - 1],
                            fill=(185, 185, 195))
    fundo.paste(im, (0, 0), im)
    fundo.save(destino, "PNG")


def _converter_pngs(pngs, info, fps, pasta_clipes, nome):
    """Sequencia validada -> WebM VP9 com alpha na pasta de clipes."""
    from PIL import Image
    ff = shutil.which("ffmpeg")
    if not ff:
        raise ValueError("ffmpeg não encontrado neste PC.")
    os.makedirs(pasta_clipes, exist_ok=True)
    final = _nome_livre(pasta_clipes, _slug(nome) + "-3d-alpha.webm")
    destino = os.path.join(pasta_clipes, final)
    lista = destino + ".lista.txt"
    with open(lista, "w", encoding="utf-8") as f:
        for c in pngs:
            f.write("file '%s'\nduration %.6f\n"
                    % (os.path.abspath(c).replace("'", "'\\''"), 1.0 / fps))
        f.write("file '%s'\n" % os.path.abspath(pngs[-1]).replace("'", "'\\''"))
    larg = info["largura"] - info["largura"] % 2
    alt = info["altura"] - info["altura"] % 2
    cmd = [ff, "-y", "-f", "concat", "-safe", "0", "-i", lista,
           "-vf", "scale=%d:%d,format=yuva420p" % (larg, alt), "-pix_fmt", "yuva420p",
           "-r", str(fps), "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "26",
           "-auto-alt-ref", "0", "-an", destino]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, timeout=1800,
                           creationflags=SEM_JANELA | ABAIXO_NORMAL)
    finally:
        try:
            os.remove(lista)
        except OSError:
            pass
    if r.returncode != 0 or not os.path.isfile(destino):
        raise ValueError("o ffmpeg não conseguiu converter a sequência: %s"
                         % (r.stderr or "")[-240:])
    previa = os.path.splitext(final)[0] + "-previa.png"
    with Image.open(pngs[len(pngs) // 2]) as im:
        _previa_xadrez(im.convert("RGBA"), os.path.join(pasta_clipes, previa))
    return {"ok": True, "nome": final, "previa": previa, "fps": fps,
            "dur": round(info["quadros"] / fps, 3),
            "quadros": info["quadros"], "largura": larg, "altura": alt,
            "avisos": info["avisos"]}


def importar_pasta(caminho, pasta_clipes, nome="", fps=30):
    caminho = os.path.normpath(str(caminho or "").strip().strip('"'))
    if not caminho or not os.path.isdir(caminho):
        return {"erro": "não achei essa pasta neste PC. Confira o caminho "
                        "ou use o botão de escolher a pasta."}
    arquivos = [os.path.join(caminho, n) for n in sorted(os.listdir(caminho))
                if os.path.isfile(os.path.join(caminho, n))]
    try:
        pngs, info = validar_quadros(arquivos)
        return _converter_pngs(pngs, info, _fps(fps), pasta_clipes,
                               nome or os.path.basename(caminho))
    except ValueError as e:
        return {"erro": str(e)}


def importar_zip(dados_ou_caminho, pasta_clipes, nome="", fps=30):
    """Zip de PNGs (bytes enviados ou caminho). Protege contra zip-slip."""
    import io
    import tempfile
    try:
        zf = zipfile.ZipFile(io.BytesIO(dados_ou_caminho)
                             if isinstance(dados_ou_caminho, (bytes, bytearray))
                             else dados_ou_caminho)
    except Exception:
        return {"erro": "isso não parece um .zip válido."}
    entradas = [i for i in zf.infolist() if not i.is_dir()
                and "__MACOSX" not in i.filename]
    total = sum(i.file_size for i in entradas)
    if total > MAX_ZIP_BYTES:
        return {"erro": "zip grande demais depois de aberto (%d MB; limite "
                        "%d MB)." % (total // 1048576, MAX_ZIP_BYTES // 1048576)}
    pngs_zip = [i for i in entradas if i.filename.lower().endswith(".png")]
    if not pngs_zip:
        return {"erro": "não tem nenhum PNG dentro desse zip."}
    outros = len(entradas) - len(pngs_zip)
    tmp = tempfile.mkdtemp(prefix="painel3d-")
    try:
        caminhos = []
        for i in pngs_zip:
            seguro = os.path.basename(i.filename.replace("\\", "/"))
            if not seguro:
                continue
            destino = os.path.join(tmp, seguro)
            if os.path.exists(destino):
                return {"erro": "dois quadros com o mesmo nome no zip: %s"
                                % seguro}
            with zf.open(i) as origem, open(destino, "wb") as f:
                shutil.copyfileobj(origem, f, 1024 * 256)
            caminhos.append(destino)
        pngs, info = validar_quadros(caminhos)
        if outros:
            info["avisos"].append("%d arquivo(s) que não são PNG foram "
                                   "ignorados." % outros)
        return _converter_pngs(pngs, info, _fps(fps), pasta_clipes,
                               nome or "elemento-3d")
    except ValueError as e:
        return {"erro": str(e)}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _info_video(caminho):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_name,width,height,pix_fmt:stream_tags=alpha_mode:format=duration",
         "-of", "json", caminho], capture_output=True, text=True,
        stdin=subprocess.DEVNULL, creationflags=SEM_JANELA)
    try:
        d = json.loads(r.stdout or "{}")
    except Exception:
        return {}
    s = (d.get("streams") or [{}])[0]
    return {"codec": s.get("codec_name", ""), "largura": s.get("width", 0),
            "altura": s.get("height", 0), "pix_fmt": s.get("pix_fmt", ""),
            "alpha_mode": (s.get("tags") or {}).get("alpha_mode", ""),
            "dur": round(float((d.get("format") or {}).get("duration") or 0), 3)}


def importar_webm(dados, pasta_clipes, nome=""):
    """WebM com alpha de fora: confere o alpha num quadro e guarda como esta
    (sem recodificar, pra nao perder qualidade nem tempo)."""
    import tempfile
    from PIL import Image
    if not dados:
        return {"erro": "arquivo vazio."}
    os.makedirs(pasta_clipes, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="painel3d-webm-")
    try:
        bruto = os.path.join(tmp, "entrada.webm")
        with open(bruto, "wb") as f:
            f.write(dados)
        meta = _info_video(bruto)
        if not meta.get("largura") or meta.get("dur", 0) < 0.2:
            return {"erro": "não consegui ler esse WebM (ou ele é curto demais)."}
        quadro = os.path.join(tmp, "quadro.png")
        ff = shutil.which("ffmpeg") or "ffmpeg"
        # o decodificador padrao do ffmpeg ignora o alpha do WebM;
        # quem le de verdade e o libvpx (vp9/vp8 conforme o codec)
        dec = {"vp9": "libvpx-vp9", "vp8": "libvpx"}.get(meta.get("codec"))
        cmd_q = [ff, "-y"] + (["-c:v", dec] if dec else []) + [
            "-i", bruto, "-frames:v", "1", "-vf", "format=rgba", quadro]
        r = subprocess.run(cmd_q, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, creationflags=SEM_JANELA)
        tem_alpha = False
        if r.returncode == 0 and os.path.isfile(quadro):
            with Image.open(quadro) as im:
                im = im.convert("RGBA")
                tem_alpha = im.getchannel("A").getextrema()[0] < 250
                previa_im = im.copy()
        if not tem_alpha:
            return {"erro": "esse WebM não tem transparência (fundo fechado) — "
                            "ele taparia o vídeo. Exporte com alpha "
                            "(VP8/VP9 yuva) e tente de novo."}
        final = _nome_livre(pasta_clipes, _slug(nome or "elemento-3d")
                            + "-3d-alpha.webm")
        shutil.copyfile(bruto, os.path.join(pasta_clipes, final))
        previa = os.path.splitext(final)[0] + "-previa.png"
        _previa_xadrez(previa_im, os.path.join(pasta_clipes, previa))
        return {"ok": True, "nome": final, "previa": previa,
                "dur": meta["dur"], "largura": meta["largura"],
                "altura": meta["altura"], "quadros": 0, "fps": 0,
                "avisos": []}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------- Blender (detectar; gerar so se ja existir) ----------------

def detectar_blender():
    caminho = shutil.which("blender") or shutil.which("blender.exe")
    if not caminho and os.name == "nt":
        padroes = [r"A:\Blender\blender-*\blender.exe",
                   r"C:\Blender\blender-*\blender.exe",
                   r"D:\Blender\blender-*\blender.exe",
                   r"C:\Program Files\Blender Foundation\Blender *\blender.exe",
                   r"C:\Program Files (x86)\Blender Foundation\Blender *\blender.exe",
                   os.path.expandvars(
                       r"%LOCALAPPDATA%\Programs\Blender Foundation\Blender *\blender.exe")]
        for padrao in padroes:
            achados = sorted(glob.glob(padrao))
            if achados:
                caminho = achados[-1]
                break
    if not caminho:
        return {"instalado": False, "caminho": "", "versao": "",
                "instrucao": "Blender não está instalado neste PC — e eu não "
                             "instalei nada pesado sem você pedir. Se quiser, "
                             "baixe grátis em blender.org, instale e reabra o "
                             "Painel: aí este botão gera a cena simples aqui. "
                             "Enquanto isso, sequência PNG/WebM com alpha de "
                             "qualquer programa já entra pelo passo 1.",
                "limite": "Neste PC (GeForce 210 + i7) Blender só em cena "
                          "simples, render na CPU com aviso de tempo. Tecido, "
                          "fluido, destruição e ray tracing pesado não são "
                          "prometidos aqui — isso é pra PC com placa forte."}
    versao = ""
    try:
        r = subprocess.run([caminho, "--version"], capture_output=True,
                           text=True, timeout=20, stdin=subprocess.DEVNULL,
                           creationflags=SEM_JANELA)
        versao = (r.stdout or "").strip().splitlines()[0][:60] \
            if (r.stdout or "").strip() else ""
    except Exception:
        pass
    return {"instalado": True, "caminho": caminho, "versao": versao,
            "instrucao": "", "limite": "Cena simples na CPU, 540×960, com "
                                       "aviso de tempo e cancelar. Tecido/"
                                       "fluido/ray tracing pesado: não nesta "
                                       "placa."}


def script_cena_blender(texto, tipo, pasta_saida, quadros=60, fps=30):
    """Cena de teste leve: texto girando OU objeto emissivo + particulas
    leves, fundo transparente, PNG RGBA numerado. Cycles CPU, amostras
    baixas — a GeForce 210 nao entra nessa conta."""
    texto = (str(texto or "Ofertas Secretas")[:40]).replace('"', "'")
    tipo = tipo if tipo in ("texto", "objeto", "particulas") else "texto"
    return '''
import bpy, math, os
bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene
cena.frame_start, cena.frame_end = 1, %(quadros)d
cena.render.fps = %(fps)d
cena.render.resolution_x, cena.render.resolution_y = 540, 960
cena.render.resolution_percentage = 100
cena.render.film_transparent = True
cena.render.image_settings.file_format = "PNG"
cena.render.image_settings.color_mode = "RGBA"
cena.render.filepath = %(saida)r
try:
    cena.render.engine = "CYCLES"
    cena.cycles.samples = 16
    cena.cycles.device = "CPU"
    cena.cycles.use_denoising = False
except Exception:
    pass
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
cena.collection.objects.link(cam)
cam.location = (0, -9, 0.6)
cam.rotation_euler = (math.radians(90), 0, 0)
cena.camera = cam
luz_data = bpy.data.lights.new("Luz", "SUN")
luz = bpy.data.objects.new("Luz", luz_data)
cena.collection.objects.link(luz)
luz.rotation_euler = (math.radians(50), 0, math.radians(30))
def material(nome, cor, emissivo=0.0):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*cor, 1)
    bsdf.inputs["Metallic"].default_value = 0.6
    bsdf.inputs["Roughness"].default_value = 0.35
    for entrada in ("Emission Color", "Emission"):
        if entrada in bsdf.inputs:
            bsdf.inputs[entrada].default_value = (*cor, 1)
            break
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emissivo
    return m
tipo = %(tipo)r
if tipo == "texto":
    curva = bpy.data.curves.new("Texto", "FONT")
    curva.body = %(texto)r
    curva.align_x = "CENTER"
    curva.align_y = "CENTER"
    curva.extrude = 0.08
    obj = bpy.data.objects.new("Texto3D", curva)
    obj.data.materials.append(material("Dourado", (0.95, 0.62, 0.15), 0.25))
else:
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.5)
    obj = bpy.context.active_object
    obj.data.materials.append(material("Neon", (0.55, 0.25, 0.95), 0.8))
    if tipo == "particulas":
        try:
            bpy.ops.object.particle_system_add()
            ps = obj.particle_systems[-1].settings
            ps.count = 300
            ps.lifetime = %(quadros)d
            ps.normal_factor = 0.6
            ps.render_type = "HALO"
        except Exception:
            pass
cena.collection.objects.link(obj) if obj.name not in cena.collection.objects else None
for quadro, giro in ((1, -0.5), (%(quadros)d, 0.5)):
    cena.frame_set(quadro)
    obj.rotation_euler = (0, 0, giro)
    obj.location = (0, 0, -0.25 if quadro == 1 else 0.25)
    obj.keyframe_insert("rotation_euler", frame=quadro)
    obj.keyframe_insert("location", frame=quadro)
bpy.ops.render.render(animation=True)
print("PAINEL3D_PRONTO")
''' % {"quadros": int(quadros), "fps": int(fps), "tipo": tipo,
       "texto": texto,
       "saida": os.path.join(pasta_saida, "blender_")}


def iniciar_blender(pasta_base, pasta_clipes, dados):
    det = detectar_blender()
    if not det["instalado"]:
        return {"erro": det["instrucao"], "blender": det}
    dados = dados or {}
    quadros = max(12, min(150, int(dados.get("quadros") or 60)))
    fps = _fps(dados.get("fps") or 30)
    jid = "blender-%d" % int(time.time() * 1000)
    pasta = os.path.join(pasta_base, "blender3d", jid)
    os.makedirs(pasta, exist_ok=True)
    script = os.path.join(pasta, "cena.py")
    with open(script, "w", encoding="utf-8") as f:
        f.write(script_cena_blender(dados.get("texto"), dados.get("tipo"),
                                    pasta, quadros, fps))
    job = {"id": jid, "status": "renderizando", "pct": 0, "quadros": quadros,
           "fps": fps, "pasta": pasta, "resultado": None, "erro": "",
           "inicio": time.time(), "proc": None,
           "aviso_tempo": "Cena simples na CPU: pode levar alguns minutos "
                          "(%d quadros a 540×960). A tela não trava — roda "
                          "em processo separado, prioridade baixa — e dá pra "
                          "cancelar." % quadros}
    with _TRAVA:
        _JOBS[jid] = job

    def rodar():
        try:
            proc = subprocess.Popen(
                [det["caminho"], "-b", "--factory-startup", "-noaudio",
                 "--python", script],
                stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                creationflags=SEM_JANELA | ABAIXO_NORMAL)
            job["proc"] = proc
            proc.wait()
            if job["status"] == "cancelado":
                return
            pngs = sorted(glob.glob(os.path.join(pasta, "blender_*.png")))
            if proc.returncode != 0 or len(pngs) < 2:
                job["status"] = "erro"
                job["erro"] = ("o Blender não terminou a cena (código %s, %d "
                               "quadro(s))." % (proc.returncode, len(pngs)))
                return
            res = importar_pasta(pasta, pasta_clipes,
                                 nome=dados.get("nome") or "blender-cena",
                                 fps=fps)
            if res.get("erro"):
                job["status"] = "erro"
                job["erro"] = res["erro"]
            else:
                job["resultado"] = res
                job["status"] = "pronto"
                job["pct"] = 100
        except Exception as e:
            job["status"] = "erro"
            job["erro"] = str(e)[-240:]

    threading.Thread(target=rodar, daemon=True).start()
    return {"ok": True, "job": jid, "aviso_tempo": job["aviso_tempo"],
            "blender": det}


def status_blender(jid):
    with _TRAVA:
        job = _JOBS.get(str(jid or ""))
    if not job:
        return {"erro": "trabalho não encontrado (o Painel reabriu?)"}
    if job["status"] == "renderizando":
        feitos = len(glob.glob(os.path.join(job["pasta"], "blender_*.png")))
        job["pct"] = min(99, round(100 * feitos / max(1, job["quadros"])))
    return {"id": job["id"], "status": job["status"], "pct": job["pct"],
            "erro": job["erro"], "resultado": job["resultado"],
            "segundos": round(time.time() - job["inicio"], 1)}


def cancelar_blender(jid):
    """Cancela so o processo que este modulo abriu. Nada mais e fechado."""
    with _TRAVA:
        job = _JOBS.get(str(jid or ""))
    if not job:
        return {"erro": "trabalho não encontrado"}
    job["status"] = "cancelado"
    proc = job.get("proc")
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except Exception:
            proc.kill()
    return {"ok": True, "status": "cancelado"}
