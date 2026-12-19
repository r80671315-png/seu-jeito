"""Lote 91 (Etapa 5): distribuicao — um video, varios formatos.

Pega um video JA PRONTO (o que saiu do Compartilhar/Acabamento do Editor,
com os presets que ja existem) e gera um pacote organizado por produto/data:
Shopee Videos, Instagram Reels e Status/WhatsApp, cada um com tamanho,
limite de duracao, legenda editavel em .txt e area segura respeitada se ele
quiser. Fila local com horario sugerido nos picos 9h/18h/21h e lembrete
dentro do Painel. NADA e postado sozinho: postar continua sendo ele, no
app; ele marca "postado" e, se quiser, isso alimenta o historico da
Etapa 4 (vendas90). Originais nunca sao movidos nem apagados.
"""
import datetime
import json
import os
import re
import subprocess
import unicodedata
import uuid

ARQUIVO = "distribuicao-memoria.json"
PASTA_PACOTES = "prontos-para-postar"
PICOS = (9, 18, 21)  # picos do publico dele (18h maior, depois 21h, depois 9h)

# Reusa a ideia dos presets que ja existem no Compartilhar (whatsapp leve,
# instagram nitido); aqui so ganha nome/tamanho/limite por plataforma.
PLATAFORMAS = {
    "shopee": {"nome": "Shopee Vídeos", "largura": 1080, "altura": 1920,
               "max_seg": 60, "crf": 23, "audio_k": 128,
               "segura": "botões e preço embaixo, título em cima: deixe o produto no meio",
               "arquivo": "01-shopee-videos"},
    "instagram": {"nome": "Instagram Reels", "largura": 1080, "altura": 1920,
                  "max_seg": 90, "crf": 21, "audio_k": 160,
                  "segura": "legenda e botões embaixo, perfil em cima: texto importante no meio",
                  "arquivo": "02-instagram-reels"},
    "whatsapp": {"nome": "Status / WhatsApp", "largura": 720, "altura": 1280,
                 "max_seg": 30, "crf": 28, "audio_k": 96,
                 "segura": "nome e resposta embaixo: deixe a parte importante no meio",
                 "arquivo": "03-status-whatsapp"},
}
ORDEM = ("shopee", "instagram", "whatsapp")


def _limpo(s, limite=300):
    return re.sub(r"\s+", " ", str(s or "")).strip()[:limite]


def slug(s):
    s = "".join(c for c in unicodedata.normalize("NFD", str(s or ""))
                if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return (s or "video")[:48].strip("-") or "video"


# ---------------- legenda sugerida (editavel, ele confere) ----------------
def legenda_sugerida(plataforma, produto, gancho="", com_ia=True, publi=True):
    produto = _limpo(produto, 120) or "esse produto"
    gancho = _limpo(gancho, 160)
    linhas = []
    if gancho:
        linhas.append(gancho)
    if plataforma == "shopee":
        linhas.append("%s — veja com calma antes de comprar, do jeitinho que está na foto." % produto)
        linhas.append("Confira as avaliações na Shopee e lembre: você tem 7 dias para devolver se não servir.")
    elif plataforma == "instagram":
        linhas.append("%s, com calma e sem pressa. Link na bio / nos stories." % produto)
        linhas.append("Veja as avaliações antes de comprar e tire suas dúvidas nos comentários.")
    else:
        linhas.append("%s — quer o link? Me chama aqui que eu mando." % produto)
    if com_ia:
        linhas.append("Vídeo feito com IA para você ver melhor o produto; confira sempre a foto e as avaliações do anúncio.")
    if publi:
        linhas.append("#publi")
    if plataforma == "instagram":
        linhas.append("#ofertas #conforto #dica")
    return "\n".join(linhas)


# ---------------- fila local / agenda nos picos ----------------
def _caminho(base):
    return os.path.join(base, ARQUIVO)


def carregar(base):
    try:
        with open(_caminho(base), encoding="utf-8-sig") as f:
            dados = json.load(f)
        itens = dados.get("fila") if isinstance(dados, dict) else None
        return [i for i in (itens or []) if isinstance(i, dict)]
    except Exception:
        return []


def _gravar(base, fila):
    destino = _caminho(base)
    tmp = destino + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"fila": fila}, f, ensure_ascii=False, indent=1)
    os.replace(tmp, destino)


def sugerir_horario(fila, agora=None):
    """Proximo pico livre (9h/18h/21h), pulando horarios ja ocupados na fila."""
    agora = agora or datetime.datetime.now()
    ocupados = {(i.get("data"), i.get("hora")) for i in fila
                if i.get("status") != "postado"}
    for dia in range(0, 30):
        data = (agora + datetime.timedelta(days=dia)).date()
        for hora in PICOS:
            quando = datetime.datetime.combine(data, datetime.time(hora, 0))
            if quando <= agora + datetime.timedelta(minutes=20):
                continue
            if (data.isoformat(), "%02d:00" % hora) in ocupados:
                continue
            return data.isoformat(), "%02d:00" % hora
    data = (agora + datetime.timedelta(days=1)).date()
    return data.isoformat(), "18:00"


def listar(base, agora=None):
    agora = agora or datetime.datetime.now()
    fila = sorted(carregar(base),
                  key=lambda i: (i.get("status") == "postado",
                                 i.get("data", ""), i.get("hora", "")))
    lembretes = []
    for i in fila:
        if i.get("status") == "postado":
            continue
        try:
            quando = datetime.datetime.strptime(
                (i.get("data") or "") + " " + (i.get("hora") or "18:00"),
                "%Y-%m-%d %H:%M")
        except ValueError:
            continue
        if quando.date() == agora.date():
            lembretes.append({"id": i["id"], "tipo": "hoje",
                              "texto": "Hoje às %s: postar %s (você posta no app; aqui só lembra)."
                                       % (i.get("hora"), i.get("produto"))})
        elif quando < agora:
            lembretes.append({"id": i["id"], "tipo": "atrasado",
                              "texto": "Passou do horário (%s %s): %s ainda está na fila."
                                       % (i.get("data"), i.get("hora"), i.get("produto"))})
    data, hora = sugerir_horario(fila, agora)
    return {"ok": True, "fila": fila, "lembretes": lembretes,
            "sugestao_horario": {"data": data, "hora": hora},
            "plataformas": {k: dict(PLATAFORMAS[k]) for k in ORDEM}}


def salvar_fila(base, dados):
    dados = dados or {}
    produto = _limpo(dados.get("produto"), 160)
    if not produto:
        return {"erro": "escreva o nome do produto"}
    fila = carregar(base)
    rid = _limpo(dados.get("id"), 40)
    data = _limpo(dados.get("data"), 10)
    hora = _limpo(dados.get("hora"), 5)
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", data) or not re.match(r"^\d{2}:\d{2}$", hora):
        data, hora = sugerir_horario(fila)
    plats = [p for p in ORDEM if p in (dados.get("plataformas") or [])] or list(ORDEM)
    item = {"id": rid or uuid.uuid4().hex[:12], "produto": produto,
            "video": _limpo(dados.get("video"), 200),
            "pasta": _limpo(dados.get("pasta"), 300),
            "gancho": _limpo(dados.get("gancho"), 200),
            "publico": _limpo(dados.get("publico"), 20) or "geral",
            "plataformas": plats,
            "legendas": {p: str((dados.get("legendas") or {}).get(p) or "")[:2000]
                         for p in plats},
            "data": data, "hora": hora,
            "status": "postado" if dados.get("status") == "postado" else "pronto",
            "criado": _limpo(dados.get("criado"), 30)
                      or datetime.datetime.now().isoformat(timespec="seconds")}
    for i, antigo in enumerate(fila):
        if antigo.get("id") == item["id"]:
            item["criado"] = antigo.get("criado") or item["criado"]
            if antigo.get("postado_em"):
                item["postado_em"] = antigo["postado_em"]
            fila[i] = item
            _gravar(base, fila)
            return {"ok": True, "item": item, "editado": True}
    fila.append(item)
    _gravar(base, fila)
    return {"ok": True, "item": item, "editado": False}


def apagar(base, rid):
    fila = carregar(base)
    novos = [i for i in fila if i.get("id") != rid]
    if len(novos) == len(fila):
        return {"erro": "item não encontrado na fila"}
    _gravar(base, novos)
    return {"ok": True}


def marcar_postado(base, dados):
    """Ele postou no app e marca aqui. Se ele quiser, alimenta a Etapa 4."""
    dados = dados or {}
    fila = carregar(base)
    item = next((i for i in fila if i.get("id") == dados.get("id")), None)
    if not item:
        return {"erro": "item não encontrado na fila"}
    agora = datetime.datetime.now()
    item["status"] = "postado"
    item["postado_em"] = agora.isoformat(timespec="seconds")
    _gravar(base, fila)
    alimentou, aviso = 0, ""
    if dados.get("alimentar_etapa4"):
        try:
            import vendas90
            nomes = {"shopee": "Shopee Vídeos", "instagram": "Instagram",
                     "whatsapp": "Outra"}
            for p in item.get("plataformas") or ["shopee"]:
                r = vendas90.salvar(base, {
                    "produto": item["produto"], "video": item.get("video", ""),
                    "data": agora.date().isoformat(),
                    "hora": agora.strftime("%H:%M"),
                    "publico": item.get("publico", "geral"),
                    "gancho": item.get("gancho", ""),
                    "plataforma": nomes.get(p, "Outra"),
                    "observacao": "postado pela fila de distribuição (cliques/vendas preencher depois)"})
                if r.get("ok"):
                    alimentou += 1
            aviso = ("Registro criado em “O que vende” (%d plataforma(s)); "
                     "preencha cliques e vendas quando voltarem." % alimentou)
        except Exception:
            aviso = ("Marcado como postado. A Etapa 4 (O que vende) ainda não "
                     "está nesta instalação, então nada foi registrado lá.")
    return {"ok": True, "item": item, "alimentou_etapa4": alimentou, "aviso": aviso}


# ---------------- pacote de formatos (ffmpeg local) ----------------
def _duracao(caminho):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", caminho], capture_output=True, text=True,
        stdin=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    try:
        return float((r.stdout or "0").strip())
    except ValueError:
        return 0.0


def _pasta_livre(raiz, nome):
    destino = os.path.join(raiz, nome)
    n = 2
    while os.path.exists(destino):
        destino = os.path.join(raiz, "%s-%d" % (nome, n))
        n += 1
    os.makedirs(destino)
    return destino


def gerar_pacote(base, pasta_clipes, dados):
    """Gera os formatos escolhidos numa pasta produto/data. Sincrono e local.

    O video de origem e um arquivo ja pronto da pasta de clipes (saiu do
    Compartilhar/Acabamento). Ele nunca e movido, apagado ou sobrescrito.
    """
    dados = dados or {}
    produto = _limpo(dados.get("produto"), 160)
    if not produto:
        return {"erro": "escreva o nome do produto"}
    nome_video = os.path.basename(str(dados.get("video") or ""))
    origem = os.path.join(pasta_clipes, nome_video)
    if not nome_video or not os.path.isfile(origem):
        return {"erro": "escolha um vídeo pronto da lista (exporte antes no Compartilhar, se precisar)"}
    plats = [p for p in ORDEM if p in (dados.get("plataformas") or [])]
    if not plats:
        return {"erro": "marque pelo menos uma plataforma"}
    dur_origem = _duracao(origem)
    if dur_origem <= 0:
        return {"erro": "não consegui ler esse vídeo"}
    area_segura = bool(dados.get("area_segura"))
    hoje = datetime.date.today().isoformat()
    raiz = os.path.join(base, PASTA_PACOTES)
    os.makedirs(raiz, exist_ok=True)
    pasta = _pasta_livre(raiz, "%s_%s" % (hoje, slug(produto)))
    gerados, avisos = [], []
    for p in plats:
        cfg = PLATAFORMAS[p]
        W, H = cfg["largura"], cfg["altura"]
        dur = min(dur_origem, cfg["max_seg"])
        if dur_origem > cfg["max_seg"]:
            avisos.append("%s: vídeo tinha %.0fs e foi cortado em %ds (limite do formato)."
                          % (cfg["nome"], dur_origem, cfg["max_seg"]))
        if area_segura:
            # encolhe o video p/ dentro da area segura e completa com fundo desfocado
            filtro = ("split[a][b];[a]scale=%d:%d:force_original_aspect_ratio=increase,"
                      "crop=%d:%d,gblur=sigma=28[bg];"
                      "[b]scale=%d:%d:force_original_aspect_ratio=decrease[fg];"
                      "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1"
                      % (W, H, W, H, int(W * 0.92), int(H * 0.86)))
        else:
            filtro = ("scale=%d:%d:force_original_aspect_ratio=increase,"
                      "crop=%d:%d,setsar=1" % (W, H, W, H))
        arquivo = "%s_%dx%d.mp4" % (cfg["arquivo"], W, H)
        destino = os.path.join(pasta, arquivo)
        cmd = ["ffmpeg", "-y", "-i", origem, "-t", "%.3f" % dur,
               "-filter_complex", filtro, "-r", "30",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", str(cfg["crf"]),
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "%dk" % cfg["audio_k"],
               "-movflags", "+faststart", destino]
        r = subprocess.run(cmd, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if r.returncode != 0 or not os.path.isfile(destino):
            return {"erro": "ffmpeg falhou no formato %s: %s"
                    % (cfg["nome"], (r.stderr or "")[-300:]),
                    "pasta": pasta}
        legenda = str((dados.get("legendas") or {}).get(p) or "").strip() or \
            legenda_sugerida(p, produto, dados.get("gancho"),
                             dados.get("com_ia", True), dados.get("publi", True))
        nome_legenda = "legenda-%s.txt" % p
        with open(os.path.join(pasta, nome_legenda), "w", encoding="utf-8") as f:
            f.write(legenda + "\n")
        gerados.append({"plataforma": p, "nome": cfg["nome"], "arquivo": arquivo,
                        "legenda": nome_legenda, "largura": W, "altura": H,
                        "duracao": round(dur, 1),
                        "tamanho_mb": round(os.path.getsize(destino) / 1048576.0, 2),
                        "area_segura": cfg["segura"]})
    resumo = ["Pacote para postar — %s (%s)" % (produto, hoje),
              "Vídeo de origem: %s (%.0fs) — original intacto, nada foi movido." % (nome_video, dur_origem),
              ""]
    for g in gerados:
        resumo.append("- %s: %s (%dx%d, %.0fs, %.2f MB) + %s"
                      % (g["nome"], g["arquivo"], g["largura"], g["altura"],
                         g["duracao"], g["tamanho_mb"], g["legenda"]))
        resumo.append("  Área segura: %s." % g["area_segura"])
    resumo += ["", "Postar continua sendo você, no app de cada plataforma.",
               "Depois de postar, volte no Painel (Distribuir) e marque “postado”."]
    if avisos:
        resumo += ["", "Avisos:"] + ["- " + a for a in avisos]
    with open(os.path.join(pasta, "LEIA-ME.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(resumo) + "\n")
    return {"ok": True, "pasta": pasta, "gerados": gerados, "avisos": avisos,
            "duracao_origem": round(dur_origem, 1)}
