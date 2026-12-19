"""Lote 99 — vídeo longo em pedaços (Seu Jeito).

Monta vídeos de 10 a 120 segundos dividindo o total em pedaços de 5–10s,
cada um com papel próprio (gancho, identificação, detalhe, uso, confiança e
fechamento calmo). Dois modos: "fotos" (foto real com zoom/pan suave no
ffmpeg, sem custo) e "pixverse" (1 geração PixVerse por pedaço, só depois da
confirmação do total). Os pedaços são unidos com fade de 0,4s e sai também o
arquivo .srt com as legendas.

O painel.py liga as rotas e passa P (o próprio módulo painel). Todas as
funções públicas recebem (P, d) e devolvem dict JSON-serializável; erro de
uso volta como {"erro": "..."}, sem exceção.
"""
import hashlib, shutil, json
import os
import re
import secrets
import shutil
import subprocess
import threading
import time

DURACOES = [10, 15, 30, 60, 90, 120]
FADE = 0.4
LARGURA, ALTURA, FPS = 720, 1280, 30
QUALIDADES = ("360p", "540p", "720p", "1080p")
_EXT_FOTO = (".jpg", ".jpeg", ".png", ".webp")

# Parâmetros internos de teste (NÃO vão para a tela): o teste local pode
# reduzir resolução/fps/preset para rodar rápido fora do PC do Rafael.
_TAMANHO_TESTE = None      # ex.: (360, 640)
_FPS_TESTE = None          # ex.: 15
_PRESET = "veryfast"
_CRF = 20

_JOBS = {}
_TRAVA = threading.RLock()

_FIDELIDADE = ("Fidelidade absoluta à foto de referência: o mesmo produto, com a mesma forma, "
               "a mesma cor, o mesmo material, a mesma quantidade e os mesmos detalhes; "
               "nada inventado, nenhum acessório ou item a mais, nenhuma cor trocada.")
_CAMERA = ("Vida de verdade: o produto em uso real, com movimento natural e visível "
           "(andar, girar devagar, mão usando, tecido se mexendo); câmera firme, sem giro "
           "rápido e sem zoom brusco. Nada de imagem parada. Sem texto, legenda, logotipo "
           "ou marca d'água gerados na tela.")

_PAPEIS_MEIO = ["identificacao", "detalhe", "uso", "confianca"]
_INSTRUCAO = {
    "gancho": ("Gancho: nos primeiros 4 segundos o produto aparece bem grande e nítido no "
               "centro, reconhecível de imediato; depois, um movimento bem simples."),
    "gancho_fechamento": ("Gancho e fechamento: nos primeiros 4 segundos o produto aparece bem "
                          "grande e nítido no centro; no fim, fechar com calma e convidar a "
                          "conferir as avaliações antes de comprar, sem urgência falsa."),
    "identificacao": ("Identificação: mostrar o produto inteiro, como na foto, para a pessoa "
                      "reconhecer exatamente o que vai receber."),
    "detalhe": ("Detalhe: aproximar devagar de um detalhe real e visível na foto, sem "
                "inventar nada."),
    "uso": "Uso: mostrar o uso simples e real do produto, com movimento curto e natural.",
    "confianca": ("Confiança: mostrar o produto com calma, inteiro e bem iluminado, para "
                  "conferir a forma e o acabamento reais."),
    "fechamento": ("Fechamento calmo: produto inteiro e tranquilo no centro; convidar a "
                   "conferir as avaliações antes de comprar, sem urgência falsa e sem "
                   "promessa exagerada."),
}
_LEGENDA = {
    "gancho": "Veja de perto, com calma.",
    "gancho_fechamento": "Veja de perto e confira as avaliações.",
    "identificacao": "É este aqui, do jeitinho da foto.",
    "detalhe": "Repare nos detalhes, sem pressa.",
    "uso": "No uso do dia a dia, simples assim.",
    "confianca": "Confira as avaliações antes de decidir.",
    "fechamento": "Se fizer sentido pra você, confira a avaliação.",
}


# ---------------------------------------------------------------- utilidades
def _texto(v, limite):
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", str(v or ""))
    return re.sub(r"[ \t]+", " ", s).strip()[:limite]


def _total_valido(v):
    try:
        t = int(round(float(v)))
    except (TypeError, ValueError):
        return None
    return t if t in DURACOES else None


def _modo_valido(v):
    m = _texto(v, 20).lower() or "fotos"
    return m if m in ("fotos", "pixverse") else None


def _qualidade_valida(v):
    q = _texto(v, 10).lower()
    return q if q in QUALIDADES else "720p"


def _audio_ligado(v):
    # Padrão desligado: pedaços com som gerado um a um viram ruído desencontrado.
    # A tela pode pedir audio="sim" (ou True) quando quiser o som do PixVerse.
    return v is True or _texto(v, 10).lower() in ("sim", "s", "true", "1")


def _confirmou(v):
    return v is True or _texto(v, 10).lower() in ("sim", "true", "1")


def dividir(total):
    """Pedaços de 5–10s somando exatamente o total, o mais iguais possível.

    10→[10], 15→[8,7], 30→[10,10,10], 120→12×10.
    """
    total = int(total)
    n = max(1, -(-total // 10))          # teto de total/10
    while n > 1 and total / n < 5:       # nunca abaixo de 5s por pedaço
        n -= 1
    base, resto = divmod(total, n)
    return [base + (1 if i < resto else 0) for i in range(n)]


def _papeis(n):
    if n == 1:
        return ["gancho_fechamento"]
    papeis = ["gancho"]
    for i in range(n - 2):
        papeis.append(_PAPEIS_MEIO[i % len(_PAPEIS_MEIO)])
    papeis.append("fechamento")
    return papeis


def _montar_pedacos(total, prompt_base, produto, publico):
    durs = dividir(total)
    papeis = _papeis(len(durs))
    base = prompt_base or "Mostrar o produto da foto de referência com calma e clareza."
    pedacos, ini = [], 0.0
    for idx, (dur, papel) in enumerate(zip(durs, papeis)):
        partes = [base]
        if produto:
            partes.append("Produto: %s." % produto)
        if publico:
            partes.append("Público: %s — linguagem simples, calma e sem pressão." % publico)
        partes.append(_INSTRUCAO[papel])
        if idx == 0:
            partes.append("Começar exatamente a partir da foto de referência.")
        else:
            partes.append("Continuidade: continuar do pedaço anterior — mesmo produto, "
                          "mesma cena, mesma luz e mesmo fundo, sem salto brusco.")
        partes.append(_FIDELIDADE)
        partes.append(_CAMERA)
        legenda = _LEGENDA[papel]
        if papel == "gancho" and produto:
            legenda = ("Veja de perto: %s." % produto)[:90]
        pedacos.append({"i": idx + 1, "ini": round(ini, 2), "fim": round(ini + dur, 2),
                        "dur": float(dur), "papel": papel,
                        "prompt": _texto(" ".join(partes), 2500), "legenda": legenda})
        ini += dur
    return pedacos


# --------------------------------------------------------------------- plano
def _saldo_texto(P):
    try:
        r = P.creditos_porcentagem()
        if r.get("restante") is not None:
            return "Saldo agora: %d%% restantes. " % r["restante"]
    except Exception:
        pass
    return "Saldo não consultado agora (botão Ver créditos). "


def plano(P, d):
    """Plano editável na tela: pedaços, prompts, legendas e estimativa honesta."""
    if not isinstance(d, dict):
        return {"erro": "Dados do plano não chegaram."}
    total = _total_valido(d.get("total"))
    if total is None:
        return {"erro": "Escolha uma duração válida: %s segundos."
                % ", ".join(str(x) for x in DURACOES)}
    modo = _modo_valido(d.get("modo"))
    if modo is None:
        return {"erro": "Modo inválido: use 'fotos' ou 'pixverse'."}
    prompt_base = _texto(d.get("prompt_base"), 1200)
    produto = _texto(d.get("produto"), 120)
    publico = _texto(d.get("publico"), 120)
    pedacos = _montar_pedacos(total, prompt_base, produto, publico)
    n = len(pedacos)
    if modo == "pixverse":
        estimativa = {
            "geracoes_pixverse": n,
            "tempo_texto": ("%d gerações, uma por pedaço, uma depois da outra; costuma levar "
                            "alguns minutos por pedaço e pode variar conforme a fila do "
                            "PixVerse." % n),
            "custo_texto": (("Cada pedaço é 1 geração PixVerse (%d no total). " % n)
                            + _saldo_texto(P)
                            + ("Os créditos por geração dependem da qualidade (%s), da duração "
                               "de cada pedaço e do seu plano — nenhum número de créditos é "
                               "prometido aqui." % _qualidade_valida(d.get("qualidade")))),
        }
        aviso_extra = ""
        if re.search(r"parad|static|still|sem movimento|produto parado", prompt_base, re.I):
            aviso_extra = ("AVISO: seu prompt pede produto parado — isso gera vídeo sem vida e "
                           "gasta crédito à toa. O padrão vivo (uso real, movimento natural) "
                           "já entrou em cada pedaço. ")
        aviso = (aviso_extra + "Confira cada pedaço contra a foto real antes de postar: se o produto mudar "
                 "de forma, cor ou quantidade, regenere só aquele pedaço. Avise no vídeo/"
                 "legenda que as imagens foram geradas com IA.")
    else:
        estimativa = {
            "geracoes_pixverse": 0,
            "tempo_texto": ("Alguns minutos no seu PC (%d pedaços montados da foto real); "
                            "depende da força do computador." % n),
            "custo_texto": "Sem custo de geração: usa a sua foto real, montado no seu PC.",
        }
        aviso = ("Modo fotos: o produto é a foto real, sem IA — os prompts servem de roteiro "
                 "e as legendas vão queimadas no vídeo e no arquivo .srt.")
    return {"total": total, "modo": modo, "pedacos": pedacos,
            "estimativa": estimativa, "aviso": aviso}


# ------------------------------------------------------------- job: arquivos
def _pasta_jobs(P):
    pasta = os.path.join(str(getattr(P, "BASE", ".")), "projetos", "video-longo")
    os.makedirs(pasta, exist_ok=True)
    return pasta


def _id_valido(v):
    s = _texto(v, 40)
    return s if re.fullmatch(r"[A-Za-z0-9_-]{4,40}", s) else None


def _novo_id(P):
    while True:
        cand = time.strftime("%d%H%M%S") + "-" + secrets.token_hex(2)
        if not os.path.exists(os.path.join(_pasta_jobs(P), cand + ".json")):
            return cand


def _salvar(P, job):
    job["atualizado"] = int(time.time())
    try:
        destino = os.path.join(_pasta_jobs(P), job["id"] + ".json")
        tmp = destino + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(job, f, ensure_ascii=False, indent=1)
        os.replace(tmp, destino)
    except OSError:
        pass  # o job em memória continua valendo; o JSON é a cópia de segurança


def _obter(P, jid):
    """Job da memória ou do JSON salvo. Devolve (job, veio_do_disco)."""
    with _TRAVA:
        if jid in _JOBS:
            return _JOBS[jid], False
    caminho = os.path.join(_pasta_jobs(P), jid + ".json")
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            job = json.load(f)
    except (OSError, ValueError):
        return None, False
    if not isinstance(job, dict) or job.get("id") != jid:
        return None, False
    with _TRAVA:
        _JOBS.setdefault(jid, job)
        return _JOBS[jid], True


def _resolver_foto(P, nome):
    nome = os.path.basename(_texto(nome, 200))
    if not nome or not nome.lower().endswith(_EXT_FOTO):
        return ""
    try:
        caminho = P.achar_foto(nome)
    except Exception:
        caminho = None
    if caminho and os.path.isfile(str(caminho)):
        return str(caminho)
    reserva = os.path.join(str(P.PASTAS.get("fotos", "")), nome)
    return reserva if os.path.isfile(reserva) else ""


def _clipes(P):
    pasta = str(P.PASTAS.get("clipes", ""))
    os.makedirs(pasta, exist_ok=True)
    return pasta


def _nome_pedaco(jid, i):
    return "longo-%s-p%02d.mp4" % (jid, i)


# ------------------------------------------------------------------- iniciar
def _pedacos_da_tela(d, total):
    """Valida os pedaços editados; devolve (lista, erro)."""
    brutos = d.get("pedacos")
    if brutos is None:
        return None, None
    if not isinstance(brutos, list) or not (1 <= len(brutos) <= 24):
        return None, "A lista de pedaços veio vazia ou grande demais."
    pedacos = []
    for idx, b in enumerate(brutos):
        if not isinstance(b, dict):
            return None, "Um dos pedaços veio num formato estranho."
        try:
            dur = float(b.get("dur", b.get("duracao")))
        except (TypeError, ValueError):
            return None, "O pedaço %d está sem duração válida." % (idx + 1)
        if not (4.0 <= dur <= 11.0):
            return None, ("O pedaço %d tem %.1fs; cada pedaço precisa ter entre 5 e 10s "
                          "(aceito 4 a 11s no ajuste fino)." % (idx + 1, dur))
        papel = _texto(b.get("papel"), 30)
        if papel not in _INSTRUCAO:
            papel = _papeis(len(brutos))[idx]
        pedacos.append({"i": idx + 1, "dur": round(dur, 2), "papel": papel,
                        "prompt": _texto(b.get("prompt"), 2500),
                        "legenda": _texto(b.get("legenda"), 160)})
    soma = sum(p["dur"] for p in pedacos)
    if abs(soma - total) > 0.6:
        return None, ("Os pedaços somam %.1fs, mas o total escolhido é %ds. Ajuste as "
                      "durações para fechar a conta." % (soma, total))
    # Fecha a conta exata no último pedaço (diferença de até 0,6s).
    pedacos[-1]["dur"] = round(pedacos[-1]["dur"] + (total - soma), 2)
    if not (3.0 <= pedacos[-1]["dur"] <= 12.0):
        return None, "O ajuste do último pedaço saiu do limite; confira as durações."
    ini = 0.0
    for p in pedacos:
        p["ini"], p["fim"] = round(ini, 2), round(ini + p["dur"], 2)
        ini += p["dur"]
        if not p["prompt"]:
            return None, "O pedaço %d está sem prompt." % p["i"]
    return pedacos, None


def iniciar(P, d):
    if not isinstance(d, dict):
        return {"erro": "Dados do vídeo longo não chegaram."}
    total = _total_valido(d.get("total"))
    if total is None:
        return {"erro": "Escolha uma duração válida: %s segundos."
                % ", ".join(str(x) for x in DURACOES)}
    modo = _modo_valido(d.get("modo"))
    if modo is None:
        return {"erro": "Modo inválido: use 'fotos' ou 'pixverse'."}

    # Fotos: d.fotos (lista) ou d.foto (nome único), sempre só o nome do arquivo.
    nomes = d.get("fotos")
    if not isinstance(nomes, list) or not nomes:
        nomes = [d.get("foto")] if d.get("foto") else []
    nomes = [os.path.basename(_texto(n, 200)) for n in nomes[:24]]
    nomes = [n for n in nomes if n]
    if not nomes:
        return {"erro": "Escolha pelo menos uma foto do produto."}
    for nome in nomes:
        if not _resolver_foto(P, nome):
            return {"erro": "Não achei a foto '%s' na pasta de fotos." % nome}

    pedacos, erro = _pedacos_da_tela(d, total)
    if erro:
        return {"erro": erro}
    if pedacos is None:
        pedacos = _montar_pedacos(total, _texto(d.get("prompt_base"), 1200),
                                  _texto(d.get("produto"), 120),
                                  _texto(d.get("publico"), 120))
    n = len(pedacos)

    if modo == "pixverse":
        if not _confirmou(d.get("confirmou_total")):
            return {"erro": ("Confirme o total antes de gerar: serão %d gerações PixVerse, "
                             "1 por pedaço. Nada foi gerado ainda." % n)}
        if not getattr(P, "PIX", None):
            return {"erro": "O PixVerse (pixverse CLI) não foi encontrado neste PC."}
    if not shutil.which("ffmpeg"):
        return {"erro": "O ffmpeg não foi encontrado neste PC; ele monta os pedaços."}

    jid = _novo_id(P)
    largura, altura = _TAMANHO_TESTE or (LARGURA, ALTURA)
    job = {
        "id": jid, "total": total, "modo": modo,
        "qualidade": _qualidade_valida(d.get("qualidade")),
        "audio": _audio_ligado(d.get("audio")),
        "fotos": nomes, "estado": "rodando", "cancelar": False,
        "final": "", "srt": "", "msg": "começando…",
        "criado": int(time.time()), "atualizado": int(time.time()),
        "tamanho": [int(largura), int(altura)],
        "fps": int(_FPS_TESTE or FPS),
        "pedacos": [dict(p, estado="pendente", arquivo="", erro="",
                         foto=nomes[idx % len(nomes)])
                    for idx, p in enumerate(pedacos)],
    }
    with _TRAVA:
        _JOBS[jid] = job
    _salvar(P, job)
    threading.Thread(target=_rodar, args=(P, job, None), daemon=True).start()
    return {"id": jid, "total": total, "pedacos": n}


# ------------------------------------------------------------- status/cancelar
def status(P, d):
    if not isinstance(d, dict):
        return {"erro": "Faltou o id do vídeo longo."}
    jid = _id_valido(d.get("id"))
    if not jid:
        return {"erro": "Id do vídeo longo inválido."}
    job, do_disco = _obter(P, jid)
    if job is None:
        return {"erro": "Não achei esse vídeo longo (%s)." % jid}
    with _TRAVA:
        copia = json.loads(json.dumps(job))
    estado, msg = copia.get("estado", "erro"), copia.get("msg", "")
    if do_disco and estado == "rodando":
        # Veio do JSON e não há thread viva: o Painel fechou no meio.
        estado = "erro"
        msg = ("A geração foi interrompida (o Painel fechou no meio). "
               "Regenere o pedaço que faltou para continuar.")
    pedacos = [{"i": p["i"], "estado": p.get("estado", "pendente"),
                "arquivo": os.path.basename(p.get("arquivo", "") or ""),
                "dur": p["dur"], "prompt": p.get("prompt", ""),
                "legenda": p.get("legenda", ""), "erro": p.get("erro", "")}
               for p in copia.get("pedacos", [])]
    return {"id": jid, "estado": estado, "modo": copia.get("modo", ""),
            "total": copia.get("total", 0),
            "feito": sum(1 for p in pedacos if p["estado"] == "pronto"),
            "total_pedacos": len(pedacos), "pedacos": pedacos,
            "final": os.path.basename(copia.get("final", "") or ""),
            "srt": os.path.basename(copia.get("srt", "") or ""), "msg": msg}


def cancelar(P, d):
    if not isinstance(d, dict):
        return {"erro": "Faltou o id do vídeo longo."}
    jid = _id_valido(d.get("id"))
    if not jid:
        return {"erro": "Id do vídeo longo inválido."}
    job, _ = _obter(P, jid)
    if job is None:
        return {"erro": "Não achei esse vídeo longo (%s)." % jid}
    with _TRAVA:
        if job.get("estado") == "rodando":
            job["cancelar"] = True
            job["estado"] = "cancelado"
            job["msg"] = ("Cancelado. Os pedaços prontos ficam guardados; se uma geração "
                          "PixVerse já tinha sido enviada, ela não cancela no provedor "
                          "(pode gastar o crédito mesmo assim).")
            _salvar(P, job)
    return status(P, {"id": jid})


def regenerar(P, d):
    if not isinstance(d, dict):
        return {"erro": "Faltou o id do vídeo longo."}
    jid = _id_valido(d.get("id"))
    if not jid:
        return {"erro": "Id do vídeo longo inválido."}
    job, _ = _obter(P, jid)
    if job is None:
        return {"erro": "Não achei esse vídeo longo (%s)." % jid}
    try:
        i = int(d.get("i"))
    except (TypeError, ValueError):
        return {"erro": "Diga qual pedaço regenerar (número a partir de 1)."}
    with _TRAVA:
        if job.get("estado") == "rodando" and not job.get("cancelar"):
            # Só barra se há thread viva de verdade neste processo.
            if any(p.get("estado") == "rodando" for p in job["pedacos"]):
                return {"erro": "Esse vídeo já está gerando; espere terminar ou cancele."}
        if not (1 <= i <= len(job["pedacos"])):
            return {"erro": "Esse vídeo tem %d pedaços; o %d não existe."
                    % (len(job["pedacos"]), i)}
        if job.get("modo") == "pixverse":
            if not _confirmou(d.get("confirmou_total")):
                return {"erro": ("Confirme: regenerar o pedaço %d é 1 geração PixVerse nova. "
                                 "Nada foi gerado ainda." % i)}
            if not getattr(P, "PIX", None):
                return {"erro": "O PixVerse (pixverse CLI) não foi encontrado neste PC."}
        if not shutil.which("ffmpeg"):
            return {"erro": "O ffmpeg não foi encontrado neste PC; ele monta os pedaços."}
        pedaco = job["pedacos"][i - 1]
        if d.get("prompt") is not None:
            novo = _texto(d.get("prompt"), 2500)
            if not novo:
                return {"erro": "O prompt do pedaço não pode ficar vazio."}
            pedaco["prompt"] = novo
        if d.get("legenda") is not None:
            pedaco["legenda"] = _texto(d.get("legenda"), 160)
        pedaco["estado"], pedaco["erro"] = "pendente", ""
        job["cancelar"] = False
        job["estado"] = "rodando"
        job["msg"] = "regenerando o pedaço %d…" % i
        _salvar(P, job)
    threading.Thread(target=_rodar, args=(P, job, [i - 1]), daemon=True).start()
    return {"id": jid, "ok": True, "i": i}


# ------------------------------------------------------------------- ffmpeg
def _rodar_ffmpeg(P, args, timeout):
    """ffmpeg sem shell, com timeout e sem janela no Windows. (ok, erro_curto)"""
    ff = shutil.which("ffmpeg")
    if not ff:
        return False, "ffmpeg não encontrado neste PC."
    flags = int(getattr(P, "SEM_JANELA", 0) or 0) if os.name == "nt" else 0
    try:
        r = subprocess.run([ff, "-y", "-v", "error"] + args, capture_output=True,
                           text=True, encoding="utf-8", errors="replace",
                           stdin=subprocess.DEVNULL, creationflags=flags, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, "O ffmpeg demorou demais e foi interrompido."
    except OSError as e:
        return False, "Não consegui chamar o ffmpeg: %s" % _texto(e, 160)
    if r.returncode != 0:
        linhas = [l.strip() for l in (r.stderr or "").splitlines() if l.strip()]
        return False, _texto(linhas[-1] if linhas else "o ffmpeg falhou.", 300)
    return True, ""


def _fonte_arial():
    """Arial do Windows, se existir; senão None (sem queimar, o .srt continua)."""
    candidatos = []
    windir = os.environ.get("WINDIR") or os.environ.get("SystemRoot")
    if windir:
        candidatos.append(os.path.join(windir, "Fonts", "arialbd.ttf"))
        candidatos.append(os.path.join(windir, "Fonts", "arial.ttf"))
    candidatos += [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf"]
    return next((c for c in candidatos if os.path.isfile(c)), None)


def _esc_caminho_filtro(caminho):
    return (str(caminho).replace("\\", "/").replace(":", "\\:")
            .replace("'", "\\'").replace("[", "\\[").replace("]", "\\]"))


def _quebrar_legenda(texto, largura_chars=26, max_linhas=3):
    palavras, linhas, atual = texto.split(), [], ""
    for palavra in palavras:
        if atual and len(atual) + 1 + len(palavra) > largura_chars:
            linhas.append(atual)
            atual = palavra
            if len(linhas) == max_linhas:
                break
        else:
            atual = (atual + " " + palavra).strip()
    if atual and len(linhas) < max_linhas:
        linhas.append(atual)
    return "\n".join(linhas)


def _filtro_legenda(P, job, pedaco, largura, altura):
    """drawtext em área segura (acima dos botões de baixo) ou '' sem Arial/legenda."""
    legenda = _texto(pedaco.get("legenda"), 160)
    fonte = _fonte_arial()
    if not legenda or not fonte:
        return ""
    pasta = os.path.join(_pasta_jobs(P), "legendas")
    os.makedirs(pasta, exist_ok=True)
    arquivo = os.path.join(pasta, "%s-p%02d.txt" % (job["id"], pedaco["i"]))
    with open(arquivo, "w", encoding="utf-8") as f:
        f.write(_quebrar_legenda(legenda))
    tamanho = max(20, int(largura * 0.052))
    return (",drawtext=fontfile='%s':textfile='%s':fontsize=%d:fontcolor=white:"
            "box=1:boxcolor=black@0.55:boxborderw=%d:line_spacing=6:"
            "x=(w-text_w)/2:y=h*0.74-text_h/2"
            % (_esc_caminho_filtro(fonte), _esc_caminho_filtro(arquivo),
               tamanho, max(8, largura // 45)))


def _dur_alvo(job, pedaco):
    """Duração do arquivo do pedaço: dur + fade (menos no último), p/ o xfade."""
    ultimo = pedaco["i"] == len(job["pedacos"])
    return pedaco["dur"] if ultimo or len(job["pedacos"]) == 1 else pedaco["dur"] + FADE


def _gerar_fotos(P, job, pedaco, destino):
    foto = _resolver_foto(P, pedaco.get("foto", ""))
    if not foto:
        return "Não achei a foto '%s'." % pedaco.get("foto", "")
    largura, altura = job["tamanho"]
    fps = job["fps"]
    alvo = _dur_alvo(job, pedaco)
    quadros = max(1, int(round(alvo * fps)))
    # Compõe fundo desfocado + foto inteira em 1,5x e depois zoom/pan suave,
    # variando o movimento a cada pedaço (aproxima, afasta, desliza…).
    cw, ch = int(largura * 1.5) // 2 * 2, int(altura * 1.5) // 2 * 2
    raio = max(8, min(40, cw // 24))
    variante = (pedaco["i"] - 1) % 5
    passo = "on/%d" % max(1, quadros - 1)
    if variante == 0:
        zoom = "z='1+0.10*%s':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'" % passo
    elif variante == 1:
        zoom = "z='1.10-0.10*%s':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'" % passo
    elif variante == 2:
        zoom = "z='1.08':x='(iw-iw/zoom)*%s':y='ih/2-(ih/zoom/2)'" % passo
    elif variante == 3:
        zoom = "z='1.08':x='(iw-iw/zoom)*(1-%s)':y='ih/2-(ih/zoom/2)'" % passo
    else:
        zoom = "z='1.08':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(0.25+0.5*%s)'" % passo
    filtro = (
        "[0:v]split=2[bg0][fg0];"
        "[bg0]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,"
        "boxblur=luma_radius=%d:luma_power=2:chroma_radius=%d:chroma_power=2,"
        "eq=brightness=-0.08:saturation=0.9[bg];"
        "[fg0]scale=%d:%d:force_original_aspect_ratio=decrease,"
        "unsharp=5:5:0.5:5:5:0.0[fg];"
        "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,"
        "zoompan=%s:d=%d:s=%dx%d:fps=%d,"
        "trim=duration=%.3f,setpts=PTS-STARTPTS,format=yuv420p%s[v]"
        % (cw, ch, cw, ch, raio, max(4, raio // 2), cw, ch,
           zoom, quadros, largura, altura, fps, alvo,
           _filtro_legenda(P, job, pedaco, largura, altura)))
    tmp = destino + ".tmp.mp4"
    ok, erro = _rodar_ffmpeg(P, [
        "-i", foto,
        "-f", "lavfi", "-t", "%.3f" % alvo,
        "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
        "-filter_complex", filtro, "-map", "[v]", "-map", "1:a",
        "-t", "%.3f" % alvo,
        "-c:v", "libx264", "-preset", _PRESET, "-crf", str(_CRF),
        "-pix_fmt", "yuv420p", "-r", str(fps),
        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2", tmp], timeout=900)
    if not ok:
        _apagar(tmp)
        return "Não consegui montar o pedaço da foto: " + erro
    os.replace(tmp, destino)
    return ""


def _tem_audio(caminho):
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return None
    flags = 0x08000000 if os.name == "nt" else 0
    try:
        r = subprocess.run([ffprobe, "-v", "error", "-select_streams", "a",
                            "-show_entries", "stream=codec_type", "-of", "csv=p=0", caminho],
                           capture_output=True, text=True, stdin=subprocess.DEVNULL,
                           creationflags=flags, timeout=60)
        return "audio" in (r.stdout or "")
    except (OSError, subprocess.TimeoutExpired):
        return None


def _guardar_cru(origem, destino):
    """Clipe cru, sem legenda queimada, para reaproveitar no Editor."""
    try:
        cru = destino.rsplit(".", 1)[0] + "-cru.mp4"
        if os.path.isfile(origem) and not os.path.isfile(cru):
            shutil.copy2(origem, cru)
        return cru
    except OSError:
        return ""


def _normalizar(P, job, pedaco, origem, destino):
    """Deixa o pedaço PixVerse em 720x1280/30fps com a duração alvo (+fade)."""
    _guardar_cru(origem, destino)
    largura, altura = job["tamanho"]
    fps = job["fps"]
    alvo = _dur_alvo(job, pedaco)
    legenda = _filtro_legenda(P, job, pedaco, largura, altura)
    video = ("[0:v]trim=duration=%.3f,setpts=PTS-STARTPTS,"
             "tpad=stop_mode=clone:stop_duration=%.3f,trim=duration=%.3f,"
             "setpts=PTS-STARTPTS,fps=%d,"
             "scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1,"
             "format=yuv420p%s[v]"
             % (alvo, alvo, alvo, fps, largura, altura, largura, altura, legenda))
    tem_audio = _tem_audio(origem)
    tentativas = []
    if tem_audio is not False:
        tentativas.append((video + ";[0:a]atrim=0:%.3f,asetpts=PTS-STARTPTS,"
                           "aresample=48000,apad,atrim=0:%.3f[a]" % (alvo, alvo),
                           ["-map", "[v]", "-map", "[a]"], []))
    tentativas.append((video, ["-map", "[v]", "-map", "1:a"],
                       ["-f", "lavfi", "-t", "%.3f" % alvo,
                        "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]))
    tmp = destino + ".tmp.mp4"
    ultimo_erro = ""
    for filtro, mapas, extra in tentativas:
        ok, erro = _rodar_ffmpeg(P, ["-i", origem] + extra +
                                 ["-filter_complex", filtro] + mapas +
                                 ["-t", "%.3f" % alvo,
                                  "-c:v", "libx264", "-preset", _PRESET,
                                  "-crf", str(_CRF), "-pix_fmt", "yuv420p",
                                  "-r", str(fps), "-c:a", "aac", "-b:a", "128k",
                                  "-ar", "48000", "-ac", "2", tmp], timeout=900)
        if ok and os.path.isfile(tmp):
            os.replace(tmp, destino)
            return ""
        ultimo_erro = erro
        _apagar(tmp)
    return "Não consegui normalizar o pedaço baixado: " + ultimo_erro


def _apagar(caminho):
    try:
        os.remove(caminho)
    except OSError:
        pass


# ------------------------------------------------------------------ pixverse
def _extrair_video_id(saida):
    try:
        dados = json.loads(saida)
        pilha = [dados]
        while pilha:
            atual = pilha.pop()
            if isinstance(atual, dict):
                for chave in ("video_id", "id", "task_id"):
                    if atual.get(chave) not in (None, ""):
                        return str(atual[chave])
                pilha.extend(atual.values())
            elif isinstance(atual, list):
                pilha.extend(atual)
    except (ValueError, TypeError):
        pass
    m = (re.search(r'"video_id"\s*:\s*"?([\w-]+)', saida or "")
         or re.search(r'"id"\s*:\s*"?(\d+)', saida or ""))
    return m.group(1) if m else ""


def _gerar_pixverse(P, job, pedaco, destino, tratadas):
    foto = _resolver_foto(P, pedaco.get("foto", ""))
    if not foto:
        return "Não achei a foto '%s'." % pedaco.get("foto", "")
    # Foto tratada 9:16 (fundo desfocado) quando o painel oferece; senão a original.
    if foto not in tratadas:
        tratadas[foto] = foto
        tratar = getattr(P, "tratar", None)
        if callable(tratar):
            try:
                nova = tratar(foto, "caber")
            except Exception:
                nova = None
            if nova and os.path.isfile(str(nova)):
                tratadas[foto] = str(nova)
    comando = ["create", "video", "--image", tratadas[foto],
               "--prompt", pedaco["prompt"], "-m", "v6",
               "-q", job["qualidade"], "-d", str(int(round(pedaco["dur"]))),
               "--aspect-ratio", "9:16",
               "--audio" if job.get("audio") else "--no-audio",
               "--no-wait", "--json"]
    try:
        saida = P.run(comando)
    except Exception as e:
        return "O PixVerse não respondeu ao enviar o pedaço: %s" % _texto(e, 200)
    vid = _extrair_video_id(str(saida or ""))
    if not vid:
        return "O PixVerse não devolveu o id da geração: %s" % _texto(saida, 250)
    pedaco["video_id"] = vid
    _salvar(P, job)
    try:
        P.run(["task", "wait", vid, "--json"])
    except Exception as e:
        return "A espera da geração %s falhou: %s" % (vid, _texto(e, 200))
    pasta = _clipes(P)
    antes = {}
    for nome in os.listdir(pasta):
        try:
            antes[nome] = os.path.getmtime(os.path.join(pasta, nome))
        except OSError:
            pass
    try:
        saida = P.run(["asset", "download", vid, "--dest", pasta])
    except Exception as e:
        return "O download da geração %s falhou: %s" % (vid, _texto(e, 200))
    candidatos = []
    for nome in os.listdir(pasta):
        if not nome.lower().endswith((".mp4", ".mov", ".webm", ".mkv")):
            continue
        caminho = os.path.join(pasta, nome)
        try:
            mtime = os.path.getmtime(caminho)
        except OSError:
            continue
        if nome not in antes or mtime > antes[nome] + 0.001:
            candidatos.append((mtime, caminho))
    if not candidatos:
        return "Nada foi baixado da geração %s. %s" % (vid, _texto(saida, 200))
    baixado = max(candidatos)[1]
    return _normalizar(P, job, pedaco, baixado, destino)


# ---------------------------------------------------------------------- unir
def _tempo_srt(segundos):
    ms = int(round(segundos * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def _escrever_srt(P, job):
    nome = "longo-%s.srt" % job["id"]
    destino = os.path.join(_clipes(P), nome)
    linhas, ini = [], 0.0
    numero = 1
    for p in job["pedacos"]:
        fim = ini + p["dur"]
        legenda = _texto(p.get("legenda"), 160)
        if legenda:
            linhas += [str(numero), "%s --> %s" % (_tempo_srt(ini), _tempo_srt(fim)),
                       legenda, ""]
            numero += 1
        ini = fim
    tmp = destino + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))
    os.replace(tmp, destino)
    return nome


def _unir(P, job):
    """Junta os pedaços com xfade/acrossfade de 0,4s. Devolve erro ou ''."""
    pasta = _clipes(P)
    pedacos = job["pedacos"]
    caminhos = [os.path.join(pasta, os.path.basename(p.get("arquivo", "") or ""))
                for p in pedacos]
    faltando = [str(p["i"]) for p, c in zip(pedacos, caminhos)
                if p.get("estado") != "pronto" or not os.path.isfile(c)]
    if faltando:
        return ("Faltam os pedaços %s; regenere um por um para completar o vídeo."
                % ", ".join(faltando))
    nome_final = "longo-%s-final.mp4" % job["id"]
    destino = os.path.join(pasta, nome_final)
    if len(pedacos) == 1:
        tmp = destino + ".tmp.mp4"
        shutil.copy2(caminhos[0], tmp)
        os.replace(tmp, destino)
    else:
        fps = job["fps"]
        partes = []
        for idx in range(len(pedacos)):
            partes.append("[%d:v]settb=AVTB,fps=%d,format=yuv420p[v%d]" % (idx, fps, idx))
            partes.append("[%d:a]aresample=48000,"
                          "aformat=sample_fmts=fltp:channel_layouts=stereo[a%d]" % (idx, idx))
        v_atual, a_atual, ini = "v0", "a0", 0.0
        for idx in range(1, len(pedacos)):
            ini += pedacos[idx - 1]["dur"]   # o fade começa onde o pedaço seguinte entra
            v_novo = "vx%d" % idx
            a_novo = "ax%d" % idx
            partes.append("[%s][v%d]xfade=transition=fade:duration=%.2f:offset=%.3f[%s]"
                          % (v_atual, idx, FADE, ini, v_novo))
            partes.append("[%s][a%d]acrossfade=d=%.2f[%s]" % (a_atual, idx, FADE, a_novo))
            v_atual, a_atual = v_novo, a_novo
        entradas = []
        for caminho in caminhos:
            entradas += ["-i", caminho]
        tmp = destino + ".tmp.mp4"
        ok, erro = _rodar_ffmpeg(P, entradas + [
            "-filter_complex", ";".join(partes),
            "-map", "[%s]" % v_atual, "-map", "[%s]" % a_atual,
            "-t", "%.3f" % job["total"],
            "-c:v", "libx264", "-preset", _PRESET, "-crf", str(max(18, _CRF - 1)),
            "-pix_fmt", "yuv420p", "-r", str(fps),
            "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", tmp], timeout=1800)
        if not ok:
            _apagar(tmp)
            return "Não consegui unir os pedaços: " + erro
        os.replace(tmp, destino)
    job["final"] = nome_final
    job["srt"] = _escrever_srt(P, job)
    return ""


# -------------------------------------------------------------------- worker
def _rodar(P, job, indices):
    tratadas = {}
    try:
        alvo = indices if indices is not None else range(len(job["pedacos"]))
        for idx in alvo:
            with _TRAVA:
                if job.get("cancelar"):
                    job["estado"] = "cancelado"
                    _salvar(P, job)
                    return
                pedaco = job["pedacos"][idx]
                pedaco["estado"], pedaco["erro"] = "rodando", ""
                job["msg"] = "gerando o pedaço %d de %d…" % (pedaco["i"],
                                                             len(job["pedacos"]))
                _salvar(P, job)
            destino = os.path.join(_clipes(P), _nome_pedaco(job["id"], pedaco["i"]))
            # cache de trechos: pedaco igual nao renderiza nem gera de novo
            chave = hashlib.sha1(json.dumps(
                [job["modo"], pedaco.get("foto"), pedaco.get("prompt"),
                 pedaco.get("legenda"), pedaco.get("dur"), job.get("qualidade")],
                ensure_ascii=False).encode("utf-8")).hexdigest()[:16]
            pasta_cache = os.path.join(_pasta_jobs(P), "cache-trechos")
            os.makedirs(pasta_cache, exist_ok=True)
            cache = os.path.join(pasta_cache, chave + ".mp4")
            if os.path.isfile(cache) and os.path.getsize(cache) > 10000:
                shutil.copy2(cache, destino)
                erro = ""
                pedaco["cache"] = True
            elif job["modo"] == "pixverse":
                erro = _gerar_pixverse(P, job, pedaco, destino, tratadas)
                if not erro and os.path.isfile(destino):
                    shutil.copy2(destino, cache)
            else:
                erro = _gerar_fotos(P, job, pedaco, destino)
                if not erro and os.path.isfile(destino):
                    shutil.copy2(destino, cache)
            with _TRAVA:
                if erro:
                    pedaco["estado"], pedaco["erro"] = "erro", erro
                else:
                    pedaco["estado"] = "pronto"
                    pedaco["arquivo"] = os.path.basename(destino)
                _salvar(P, job)
        with _TRAVA:
            if job.get("cancelar"):
                job["estado"] = "cancelado"
                _salvar(P, job)
                return
            job["msg"] = "unindo os pedaços…"
            _salvar(P, job)
        erro = _unir(P, job)
        with _TRAVA:
            if job.get("cancelar"):
                job["estado"] = "cancelado"
            elif erro:
                job["estado"] = "erro"
                job["msg"] = erro
            else:
                job["estado"] = "pronto"
                job["msg"] = ("Pronto: %s (%ds, %d pedaços). Confira o produto contra a "
                              "foto antes de postar."
                              % (job["final"], job["total"], len(job["pedacos"])))
            _salvar(P, job)
    except Exception as e:  # nunca deixa a thread morrer sem registrar
        with _TRAVA:
            if not job.get("cancelar"):
                job["estado"] = "erro"
                job["msg"] = "Algo falhou no vídeo longo: %s" % _texto(e, 250)
            _salvar(P, job)
