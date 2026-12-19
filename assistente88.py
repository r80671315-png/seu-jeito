"""Lote 88 (Etapa 2): Minha chave de IA + assistente criativo.

Cada pessoa cola a propria chave; ela fica so neste PC, em chaves.json
(fora do Git), mascarada na tela, e nunca sai do servidor. Provedores:
PixVerse (video, como ja era) e Google Gemini (texto do assistente;
chave gratuita no Google AI Studio, chamada REST simples).

Sem chave do Gemini: as funcoes geram uma proposta SIMULADA LOCAL,
claramente rotulada "exemplo sem IA externa" -- nada finge ser IA.
Com chave: a chamada real so acontece quando a pessoa clica em gerar;
a tela avisa antes que pode usar a cota/cobranca da conta dela.
"""
import base64, datetime, json, os, re, shutil, time, urllib.error, urllib.request

PROVEDORES = {
    "gemini": {"nome": "Google Gemini", "env": "GEMINI_API_KEY",
               "uso": "assistente", "uso_rotulo": "Assistente criativo (texto)"},
    "claude": {"nome": "Claude (Anthropic)", "env": "ANTHROPIC_API_KEY",
               "uso": "assistente", "uso_rotulo": "Assistente/pesquisa (texto)"},
    "pixverse": {"nome": "PixVerse", "env": "PIXVERSE_API_KEY",
                 "uso": "video", "uso_rotulo": "Geração de vídeo"},
}
MODELO_GEMINI = "gemini-2.5-flash"
MODELO_CLAUDE = "claude-sonnet-4-5"
# Doc oficial Google (conferido 19/12/2026): Nano Banana 3 e o modelo
# de imagem atual na Gemini API, via Interactions API.
MODELO_NANO_BANANA = "gemini-nano-banana-3"
ROTULO_LOCAL = "exemplo sem IA externa"


def _arquivo(base):
    return os.path.join(base, "chaves.json")


def _ler_dados(base):
    try:
        with open(_arquivo(base), encoding="utf-8-sig") as f:
            dados = json.load(f)
        return dados if isinstance(dados, dict) else {}
    except Exception:
        return {}


def _gravar_dados(base, dados):
    with open(_arquivo(base), "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    try:
        os.chmod(_arquivo(base), 0o600)
    except OSError:
        pass


def carregar_chaves(base):
    dados = _ler_dados(base)
    chaves = {}
    for prov, info in PROVEDORES.items():
        valor = str(dados.get(prov, "")).strip() or os.environ.get(info["env"], "").strip()
        if valor:
            chaves[prov] = valor
    return chaves


def selecionados(base):
    """Qual provedor esta em uso para cada uso (assistente/video)."""
    dados = _ler_dados(base)
    guardado = dados.get("_selecionado") if isinstance(dados.get("_selecionado"), dict) else {}
    chaves = carregar_chaves(base)
    saida = {}
    for prov, info in PROVEDORES.items():
        uso = info["uso"]
        if uso in saida:
            continue
        escolha = guardado.get(uso)
        if escolha in PROVEDORES and PROVEDORES[escolha]["uso"] == uso and escolha in chaves:
            saida[uso] = escolha
        elif prov in chaves:
            saida[uso] = prov
        else:
            saida[uso] = ""
    return saida


def carregar_chaves_selecionadas(base):
    sel = set(selecionados(base).values())
    return {p: v for p, v in carregar_chaves(base).items() if p in sel}


def estado_chaves(base):
    """So diz se ha chave guardada, mascarada. O valor nunca sai daqui."""
    chaves = carregar_chaves(base)
    dados = _ler_dados(base)
    meta = dados.get("_meta") if isinstance(dados.get("_meta"), dict) else {}
    sel = selecionados(base)
    estado = {}
    for prov, info in PROVEDORES.items():
        m = meta.get(prov) if isinstance(meta.get(prov), dict) else {}
        estado[prov] = {
            "nome": info["nome"], "uso": info["uso"], "uso_rotulo": info["uso_rotulo"],
            "tem_chave": prov in chaves,
            "mascara": ("..." + chaves[prov][-4:]) if prov in chaves else "",
            "salva_em": str(m.get("salva_em") or ""),
            "selecionado": sel.get(info["uso"]) == prov and prov in chaves,
        }
    return estado


def provedor_ativo(base):
    sel = selecionados(base).get("assistente", "")
    if not sel:
        return ""
    est = estado_chaves(base).get(sel, {})
    return "%s (%s)" % (est.get("nome", sel), est.get("mascara", ""))


def salvar_chave(base, provedor, valor):
    """Guarda (ou apaga, com valor vazio) a chave so neste PC e ja seleciona."""
    if provedor not in PROVEDORES:
        return {"erro": "Provedor desconhecido. Escolha um provedor da lista."}
    dados = _ler_dados(base)
    valor = str(valor or "").strip()
    if valor and (len(valor) < 20 or any(c.isspace() for c in valor)):
        return {"erro": "Essa chave parece incompleta. Copie a chave inteira, sem espaços, e cole de novo."}
    meta = dados.get("_meta") if isinstance(dados.get("_meta"), dict) else {}
    sel = dados.get("_selecionado") if isinstance(dados.get("_selecionado"), dict) else {}
    uso = PROVEDORES[provedor]["uso"]
    if valor:
        dados[provedor] = valor
        meta[provedor] = {"salva_em": datetime.date.today().strftime("%d/%m/%Y")}
        sel[uso] = provedor
    else:
        dados.pop(provedor, None)
        meta.pop(provedor, None)
        if sel.get(uso) == provedor:
            sel.pop(uso, None)
    dados["_meta"] = meta
    dados["_selecionado"] = sel
    _gravar_dados(base, dados)
    est = estado_chaves(base)
    return {"ok": True, "provedores": est, "selecionados": selecionados(base),
            "mascara": est[provedor]["mascara"]}


def selecionar_chave(base, provedor):
    """Marca qual chave fica em uso para o uso dela. Fica guardado neste PC."""
    if provedor not in PROVEDORES:
        return {"erro": "Provedor desconhecido."}
    if provedor not in carregar_chaves(base):
        return {"erro": "Ainda não há chave guardada para %s. Cole a chave e salve primeiro."
                % PROVEDORES[provedor]["nome"]}
    dados = _ler_dados(base)
    sel = dados.get("_selecionado") if isinstance(dados.get("_selecionado"), dict) else {}
    sel[PROVEDORES[provedor]["uso"]] = provedor
    dados["_selecionado"] = sel
    _gravar_dados(base, dados)
    return {"ok": True, "provedores": estado_chaves(base),
            "selecionados": selecionados(base)}


# ---------------- chamada real (so com chave e clique da pessoa) ----------------
def _gemini(base, instrucao, pedido, max_tokens=1200):
    chave = carregar_chaves(base).get("gemini", "")
    if not chave:
        return None, "sem chave"
    if selecionados(base).get("assistente") != "gemini":
        return None, "nao selecionada"
    corpo = json.dumps({
        "systemInstruction": {"parts": [{"text": instrucao}]},
        "contents": [{"parts": [{"text": pedido}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": max_tokens},
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODELO_GEMINI,
        data=corpo, method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": chave})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            dados = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code in (400, 401, 403):
            return None, ("O Google recusou a chave (erro %d). Confira se colou a chave "
                          "inteira do AI Studio, ou apague e cole de novo." % e.code)
        if e.code == 429:
            return None, ("Limite de uso da sua conta Google atingido por agora (erro 429). "
                          "Espere um pouco e tente de novo; nada foi cobrado pelo Painel.")
        return None, "O Google respondeu com erro %d. Tente de novo em instantes." % e.code
    except Exception:
        return None, "Sem resposta do Google (internet?). Confira a conexão e tente de novo."
    try:
        texto = "".join(p.get("text", "") for p in
                        dados["candidates"][0]["content"]["parts"]).strip()
    except Exception:
        texto = ""
    if not texto:
        return None, "O Google respondeu vazio. Tente de novo ou ajuste o pedido."
    return texto, ""


INSTRUCAO = (
    "Você ajuda um afiliado brasileiro a montar vídeos curtos de produto (9:16, até 12s). "
    "Público: gestantes/bebês, pessoas 45+ e donos de pet. Tom calmo, claro, sem pressão, "
    "sem 'achadinhos', sem urgência falsa, sem promessa de saúde. Gancho nos primeiros 4 "
    "segundos com o produto grande e idêntico à foto real (mesma forma, cor, material e "
    "quantidade; nada inventado). Sempre inclua #publi e avise que o vídeo é feito com IA "
    "quando houver legenda de post. Responda em português simples, direto ao pedido, "
    "sem inventar preço, desconto ou característica que não foi informada."
)

PUBLICOS = {
    "gestante": "gestantes e mães de bebê",
    "45mais": "pessoas com 45 anos ou mais",
    "pet": "donos de pet",
    "geral": "público geral",
}


def _limpo(s, limite=300):
    return re.sub(r"\s+", " ", str(s or "")).strip()[:limite]


# ---------------- propostas locais (simuladas, rotuladas) ----------------
def _local(funcao, d):
    produto = _limpo(d.get("produto")) or "o produto da foto"
    publico = PUBLICOS.get(d.get("publico"), PUBLICOS["geral"])
    fotos = [str(f) for f in (d.get("fotos") or [])][:10]
    if funcao == "montar":
        ordem = "\n".join("%d. %s" % (i + 1, f) for i, f in enumerate(fotos)) or \
            "1. (escolha as fotos na gaveta; a primeira é a capa)"
        texto = (
            "GANCHO (primeiros 4s, produto grande na tela):\n"
            "\"Olha com calma: %s, do jeitinho que é na foto.\"\n\n"
            "ORDEM DAS FOTOS:\n%s\n\n"
            "LEGENDAS (3 tempos):\n"
            "0–4s: %s\n4–8s: Veja os detalhes antes de comprar\n"
            "8–12s: Confira as avaliações e o prazo de troca\n\n"
            "FECHAMENTO:\n\"Se fizer sentido pra você, o link está aqui. Sem pressa.\"\n\n"
            "Público pensado: %s. Tom calmo, produto idêntico à foto real, "
            "nada inventado. #publi · vídeo feito com IA."
            % (produto, ordem, produto, publico))
    elif funcao == "capa":
        f1 = fotos[0] if fotos else "(primeira foto escolhida)"
        f2 = fotos[1] if len(fotos) > 1 else f1
        texto = (
            "Opção 1 — foto %s + texto: \"%s\"\n"
            "Opção 2 — foto %s + texto: \"Veja antes de comprar\"\n"
            "Opção 3 — foto %s + texto: \"Feito para %s\"\n\n"
            "Texto grande, poucas palavras, produto ocupando a tela. "
            "Escolha a que você pararia o dedo." % (f1, produto, f2, f1, publico))
    elif funcao == "legenda":
        texto = (
            "%s — mostro com calma, do jeito que é na foto, pra você ver antes de comprar.\n\n"
            "Confira as avaliações na loja e o prazo de troca. Se fizer sentido pra você, "
            "o link está aqui. Sem pressa.\n\n#publi · vídeo feito com IA" % produto)
    elif funcao == "resposta":
        comentario = _limpo(d.get("comentario"), 500)
        texto = (
            "Obrigado por comentar! %s\n"
            "Sobre %s: mostro no vídeo do jeito que é na foto, sem exagero. "
            "Se quiser, confira as avaliações na página do produto antes de decidir. "
            "Qualquer dúvida, me chama aqui."
            % (("Você escreveu: \"%s\"." % comentario) if comentario else "", produto))
    elif funcao == "titulo":
        titulo = _limpo(d.get("titulo"), 500) or produto
        limpo = re.sub(r"[!★☆🔥💥]+", "", titulo)
        limpo = re.sub(r"\b(promoção imperdível|últimas unidades|corre|aproveite já)\b",
                       "", limpo, flags=re.I)
        limpo = re.sub(r"\s+", " ", limpo).strip(" -|·")
        texto = ("Título limpo: %s\n\n"
                 "(Sem a chave, isto só tira exageros e símbolos. Com a chave do Gemini, "
                 "ele também traduz títulos em inglês ou chinês.)" % (limpo or produto))
    else:
        texto = ""
    return texto


PEDIDOS = {
    "montar": ("Monte a proposta do vídeo: gancho dos primeiros 4 segundos, ordem das "
               "fotos, legendas em 3 tempos (0–4s, 4–8s, 8–12s) e fechamento calmo."),
    "capa": ("Sugira 3 opções de capa que param o dedo: qual foto usar primeiro e um "
             "texto curto e grande para cada opção."),
    "legenda": "Escreva a legenda pronta do post, calma e clara, com #publi e aviso de vídeo com IA.",
    "resposta": "Sugira uma resposta calma e prestativa para o comentário abaixo, sem prometer o que não sabe.",
    "titulo": "Traduza para português (se estiver em outra língua) e limpe o título do anúncio abaixo: sem exagero, sem símbolos, mantendo só o que o produto é.",
}


# ---------------- Gemini escreve os prompts picados (lote 104) ----------------
_FIDELIDADE_PICADO = (
    " Keep exactly the same product as the reference photo: same shape, colour, "
    "material, quantity and details; invent nothing, add no accessory or extra item. "
    "Camera almost still, one simple smooth movement at a time. "
    "No generated text, caption, logo or watermark on screen.")

def prompts_picados(base, dados):
    """Gemini ESCREVE roteiro/prompts por pedaco. Nao gera video.

    Recebe os pedacos do plano (i, dur, papel, prompt, legenda) e devolve
    prompts/legendas editaveis. Sem chave selecionada: erro claro com codigo,
    sem proposta fingida. Quem gera o video continua Fotos reais/PixVerse.
    """
    if not isinstance(dados, dict):
        return {"erro": "Dados dos prompts picados não chegaram."}
    brutos = dados.get("pedacos")
    if not isinstance(brutos, list) or not (1 <= len(brutos) <= 24):
        return {"erro": "Monte os prompts picados primeiro, depois peça ao Gemini para escrever."}
    pedacos = []
    for idx, b in enumerate(brutos):
        if not isinstance(b, dict):
            return {"erro": "Um dos pedaços veio num formato estranho."}
        try:
            dur = float(b.get("dur") or b.get("duracao") or 10)
        except (TypeError, ValueError):
            dur = 10.0
        pedacos.append({"i": idx + 1, "dur": dur,
                        "papel": _limpo(b.get("papel"), 40) or "uso",
                        "prompt": _limpo(b.get("prompt"), 1200),
                        "legenda": _limpo(b.get("legenda"), 160)})
    produto = _limpo(dados.get("produto"), 160)
    publico = PUBLICOS.get(dados.get("publico"), _limpo(dados.get("publico"), 120)
                           or PUBLICOS["geral"])
    prompt_base = _limpo(dados.get("prompt_base"), 800)
    quem_gera = "PixVerse" if str(dados.get("modo") or "") == "pixverse" else "Fotos reais"
    lista = "\n".join(
        "%d. %.0fs, papel %s, prompt atual: %s | legenda atual: %s"
        % (p["i"], p["dur"], p["papel"], p["prompt"] or "(vazio)",
           p["legenda"] or "(vazia)") for p in pedacos)
    instrucao = INSTRUCAO + (
        " Agora você escreve prompts picados de vídeo longo. Você NÃO gera vídeo: "
        "quem gera é %s. Responda SOMENTE com um array JSON válido, sem markdown, "
        "com exatamente %d objetos {\"i\": numero, \"prompt\": texto, \"legenda\": texto}. "
        "Prompt de movimento em inglês simples e curto; legenda em português, curta, "
        "calma e legível para 45+. Primeiro pedaço: gancho com produto grande nos "
        "primeiros 4 segundos. Continuidade entre pedaços: mesmo produto, mesma cena, "
        "mesma luz. Último pedaço: fechamento calmo, convidar a conferir avaliações, "
        "sem urgência falsa." % (quem_gera, len(pedacos)))
    pedido = ("Produto: %s\nPúblico: %s\nPrompt base da pessoa: %s\n"
              "Quem gera o vídeo: %s (você só escreve)\nPedaços:\n%s"
              % (produto or "(não informado; use a foto de referência)", publico,
                 prompt_base or "(nenhum)", quem_gera, lista))
    texto, erro = _gemini(base, instrucao, pedido, max_tokens=4096)
    if erro == "sem chave":
        return {"erro": "⚪ Gemini não conectado ainda. Toque em Conectar chave do Gemini, "
                        "cole sua chave em Minha chave de IA e volte aqui.",
                "codigo": "sem_chave", "provedor_ativo": ""}
    if erro == "nao selecionada":
        return {"erro": "⚪ Sua chave do Gemini está guardada, mas não está selecionada. "
                        "Abra Minha chave de IA e toque em Usar esta.",
                "codigo": "nao_selecionada", "provedor_ativo": provedor_ativo(base)}
    if erro:
        return {"erro": erro, "provedor_ativo": provedor_ativo(base)}
    ini, fim = texto.find("["), texto.rfind("]")
    try:
        itens = json.loads(texto[ini:fim + 1]) if ini >= 0 and fim > ini else None
    except Exception:
        itens = None
    if not isinstance(itens, list) or not itens:
        return {"erro": "O Gemini respondeu num formato que não consegui ler. "
                        "Tente de novo; seus prompts atuais não foram mexidos.",
                "provedor_ativo": provedor_ativo(base)}
    por_i = {}
    for item in itens:
        if isinstance(item, dict):
            try:
                por_i[int(item.get("i"))] = item
            except (TypeError, ValueError):
                pass
    saida, faltou = [], 0
    for p in pedacos:
        item = por_i.get(p["i"]) or {}
        prompt = _limpo(item.get("prompt"), 1400)
        legenda = _limpo(item.get("legenda"), 90)
        if not prompt:
            prompt = p["prompt"]; faltou += 1
        if not legenda:
            legenda = p["legenda"][:90]
        if "same product as the reference photo" not in prompt:
            prompt = (prompt.rstrip(". ") + "." + _FIDELIDADE_PICADO)[:2500]
        saida.append({"i": p["i"], "prompt": prompt, "legenda": legenda})
    aviso = ("Gemini escreveu; confira e edite cada pedaço. Quem gera o vídeo continua "
             "%s." % quem_gera)
    if faltou:
        aviso += " %d pedaço(s) vieram vazios e mantiveram o prompt atual." % faltou
    return {"pedacos": saida, "origem": "Google Gemini (sua chave) — só escreveu os prompts",
            "provedor_ativo": provedor_ativo(base), "aviso": aviso}


# ---------------- Melhorar capa com Nano Banana (lote 104b) ----------------
def _erro_chave_gemini(base):
    if not carregar_chaves(base).get("gemini"):
        return {"erro": "⚪ Gemini não conectado ainda. Toque em Conectar chave do Gemini, "
                        "cole sua chave em Minha chave de IA e volte aqui.",
                "codigo": "sem_chave", "provedor_ativo": ""}
    if selecionados(base).get("assistente") != "gemini":
        return {"erro": "⚪ Sua chave do Gemini está guardada, mas não está selecionada. "
                        "Abra Minha chave de IA e toque em Usar esta.",
                "codigo": "nao_selecionada", "provedor_ativo": provedor_ativo(base)}
    return None

def _achar_imagem(obj):
    """Acha (base64, mime) da imagem na resposta, em qualquer nivel."""
    if isinstance(obj, dict):
        dados = obj.get("data")
        mime = str(obj.get("mime_type") or obj.get("mimeType") or "")
        if isinstance(dados, str) and len(dados) > 200 and mime.startswith("image/"):
            return dados, mime
        for v in obj.values():
            r = _achar_imagem(v)
            if r:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = _achar_imagem(v)
            if r:
                return r
    return None

_OBJETIVOS_CAPA = {
    "fundo": "clean, calm, uncluttered background that makes the product stand out",
    "luz": "soft natural light, clearer and brighter, true colours",
    "enquadramento": "vertical 9:16 cover framing, product large and centred, "
                     "safe margins at top and bottom for text",
}

def melhorar_capa(base, dados, pasta_fotos):
    """Nano Banana melhora fundo/luz/enquadramento da capa. Original guardado.

    Fidelidade: nao alterar produto. Resultado e arquivo NOVO na pasta de
    fotos, para antes/depois e aprovacao da pessoa. Custo confirmado antes.
    """
    if not isinstance(dados, dict):
        return {"erro": "Dados da capa não chegaram."}
    erro = _erro_chave_gemini(base)
    if erro:
        return erro
    if dados.get("confirmou_custo") is not True:
        return {"erro": "Confirme o custo antes: cada capa pode usar sua cota do Google "
                        "ou gerar cobrança se sua conta tiver cobrança ativa.",
                "codigo": "confirmar_custo", "provedor_ativo": provedor_ativo(base)}
    nome = os.path.basename(str(dados.get("foto") or ""))
    ext = os.path.splitext(nome)[1].lower()
    mimes = {".jpg": "image/jpeg", ".jpeg": "image/jpeg",
             ".png": "image/png", ".webp": "image/webp"}
    if ext not in mimes:
        return {"erro": "Escolha primeiro a foto do produto (jpg, png ou webp)."}
    caminho = os.path.join(pasta_fotos, nome)
    if not os.path.isfile(caminho):
        return {"erro": "Não achei a foto '%s' na pasta de fotos." % nome}
    if os.path.getsize(caminho) > 15 * 1024 * 1024:
        return {"erro": "Essa foto passa de 15 MB. Use uma versão menor para a capa."}
    objetivo = _OBJETIVOS_CAPA.get(str(dados.get("objetivo") or "enquadramento"),
                                   _OBJETIVOS_CAPA["enquadramento"])
    extra = _limpo(dados.get("instrucao"), 300)
    prompt = (
        "Improve this product cover photo: %s. "
        "FIDELITY RULE, absolute: do not change the product itself — same shape, "
        "same colour, same material, same quantity, same details, same text or logo "
        "on the product if any. Add no accessory, no extra item, no person, no "
        "generated text, caption or watermark. Only background, light and framing "
        "may improve. Calm, honest, commercial look for a 45+ audience." % objetivo)
    if extra:
        prompt += " Person's request (only if it does not break fidelity): " + extra
    with open(caminho, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    corpo = json.dumps({
        "model": MODELO_NANO_BANANA,
        "input": [{"type": "text", "text": prompt},
                  {"type": "image", "data": b64, "mime_type": mimes[ext]}],
        "response_format": {"type": "image", "mime_type": "image/jpeg",
                            "aspect_ratio": "9:16", "image_size": "1K"},
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/interactions",
        data=corpo, method="POST",
        headers={"Content-Type": "application/json",
                 "x-goog-api-key": carregar_chaves(base)["gemini"],
                 "Api-Revision": "2026-05-20"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            resposta = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code in (400, 401, 403):
            return {"erro": "O Google recusou (erro %d). Pode ser chave incompleta ou "
                            "modelo de imagem sem acesso nesta chave/conta. Confira a "
                            "chave em Minha chave de IA; nada foi alterado." % e.code,
                    "provedor_ativo": provedor_ativo(base)}
        if e.code == 429:
            return {"erro": "Limite de uso da sua conta Google atingido por agora (429). "
                            "Espere um pouco; nada foi alterado.",
                    "provedor_ativo": provedor_ativo(base)}
        return {"erro": "O Google respondeu com erro %d. Nada foi alterado." % e.code,
                "provedor_ativo": provedor_ativo(base)}
    except Exception:
        return {"erro": "Sem resposta do Google (internet?). Nada foi alterado.",
                "provedor_ativo": provedor_ativo(base)}
    achado = _achar_imagem(resposta)
    if not achado:
        detalhe = ""
        try:
            detalhe = json.dumps(resposta)[:220]
        except Exception:
            pass
        return {"erro": "O Nano Banana respondeu sem imagem (nada foi salvo). "
                        "Pode ser modelo sem acesso nesta chave ou pedido recusado. "
                        "Sua foto original continua guardada. Detalhe: " + detalhe,
                "provedor_ativo": provedor_ativo(base)}
    try:
        bytes_img = base64.b64decode(achado[0])
    except Exception:
        return {"erro": "A imagem voltou quebrada. Nada foi alterado."}
    if len(bytes_img) < 2000:
        return {"erro": "A imagem voltou vazia. Nada foi alterado."}
    try:  # valida de verdade antes de salvar: antes/depois quebrado nunca mais
        from PIL import Image
        import io as _io
        _im = Image.open(_io.BytesIO(bytes_img)); _im.load()
        if _im.width < 200 or _im.height < 200:
            return {"erro": "A imagem voltou pequena demais (%dx%d). Nada foi salvo."
                            % _im.size, "provedor_ativo": provedor_ativo(base)}
    except Exception:
        return {"erro": "A imagem voltou quebrada (não abre). Nada foi salvo; "
                        "sua foto original continua guardada.",
                "provedor_ativo": provedor_ativo(base)}
    os.makedirs(pasta_fotos, exist_ok=True)
    tronco = re.sub(r"[^A-Za-z0-9_-]+", "_", os.path.splitext(nome)[0])[:40] or "capa"
    novo = "capa-nanobanana-%s-%s.jpg" % (tronco, time.strftime("%H%M%S"))
    destino = os.path.join(pasta_fotos, novo)
    with open(destino, "wb") as f:
        f.write(bytes_img)
    return {"antes": nome, "depois": novo, "modelo": MODELO_NANO_BANANA,
            "origem": "Nano Banana (sua chave Google) — imagem feita com IA",
            "provedor_ativo": provedor_ativo(base),
            "aviso": "Compare com a foto real: cor, formato, quantidade e detalhes "
                     "precisam ser os mesmos. Se mudou o produto, não use. "
                     "Ao postar, rotule como imagem feita com IA. "
                     "A foto original continua guardada."}

# ---------------- Vigia de Downloads do Flow (lote 104b) ----------------
_EXT_VIDEO = (".mp4", ".webm", ".mov", ".m4v", ".mkv")

def listar_downloads(pasta_downloads, horas=24):
    """Videos recentes na pasta Downloads. So lista; nao mexe em nada."""
    agora = time.time()
    itens = []
    try:
        nomes = os.listdir(pasta_downloads)
    except OSError:
        return {"pasta": pasta_downloads, "itens": [],
                "aviso": "Não achei a pasta Downloads neste PC."}
    for nome in nomes:
        if not nome.lower().endswith(_EXT_VIDEO):
            continue
        caminho = os.path.join(pasta_downloads, nome)
        try:
            st = os.stat(caminho)
        except OSError:
            continue
        if not os.path.isfile(caminho) or agora - st.st_mtime > horas * 3600:
            continue
        itens.append({"nome": nome, "bytes": st.st_size,
                      "quando": time.strftime("%d/%m %H:%M", time.localtime(st.st_mtime)),
                      "mtime": int(st.st_mtime)})
    itens.sort(key=lambda x: -x["mtime"])
    return {"pasta": pasta_downloads, "itens": itens[:20]}

def importar_download(pasta_downloads, pasta_clipes, nome):
    """Copia (nunca move/apaga) o video baixado para a pasta de clipes."""
    nome = os.path.basename(str(nome or ""))
    if not nome.lower().endswith(_EXT_VIDEO):
        return {"erro": "Só importo arquivo de vídeo da pasta Downloads."}
    origem = os.path.join(pasta_downloads, nome)
    if not os.path.isfile(origem):
        return {"erro": "Não achei '%s' na pasta Downloads." % nome}
    if time.time() - os.path.getmtime(origem) > 24 * 3600:
        return {"erro": "Esse arquivo não é recente (mais de 24h). Baixe de novo ou "
                        "importe pelo Escolher arquivo."}
    os.makedirs(pasta_clipes, exist_ok=True)
    destino = os.path.join(pasta_clipes, nome)
    if os.path.abspath(origem) != os.path.abspath(destino):
        tronco, ext = os.path.splitext(nome)
        n = 1
        while os.path.exists(destino) and os.path.getsize(destino) != os.path.getsize(origem):
            n += 1
            destino = os.path.join(pasta_clipes, "%s-%d%s" % (tronco, n, ext))
        if not os.path.exists(destino):
            shutil.copy2(origem, destino)
    return {"ok": True, "nome": os.path.basename(destino), "tipo": "video",
            "aviso": "Importado sem apagar o original dos Downloads. "
                     "Confira a fidelidade com a foto real e rotule como IA ao postar."}


def gerar(base, dados):
    """funcao + campos -> proposta editavel. Nunca aplica nada sozinho."""
    funcao = str(dados.get("funcao") or "")
    if funcao not in PEDIDOS:
        return {"erro": "função desconhecida"}
    produto = _limpo(dados.get("produto"))
    publico = PUBLICOS.get(dados.get("publico"), PUBLICOS["geral"])
    fotos = [os.path.basename(str(f)) for f in (dados.get("fotos") or [])][:10]
    pedido = ("Produto: %s\nPúblico: %s\nFotos escolhidas (nesta ordem): %s\n"
              % (produto or "(não informado)", publico, ", ".join(fotos) or "(nenhuma)"))
    if funcao == "resposta":
        pedido += "Comentário recebido: %s\n" % _limpo(dados.get("comentario"), 500)
    if funcao == "titulo":
        pedido += "Título do anúncio: %s\n" % _limpo(dados.get("titulo"), 500)
    pedido += "\n" + PEDIDOS[funcao]
    if dados.get("usar_ia"):
        texto, erro = _gemini(base, INSTRUCAO, pedido)
        if erro == "sem chave":
            return {"texto": _local(funcao, dados), "origem": ROTULO_LOCAL,
                    "provedor_ativo": "",
                    "aviso": "Nenhuma chave do Gemini guardada ainda — isto é um " + ROTULO_LOCAL + "."}
        if erro == "nao selecionada":
            return {"texto": _local(funcao, dados), "origem": ROTULO_LOCAL,
                    "provedor_ativo": provedor_ativo(base),
                    "aviso": "Sua chave do Gemini está guardada, mas não está selecionada. "
                             "Abra Minha chave de IA e toque em Usar esta."}
        if erro:
            return {"erro": erro, "provedor_ativo": provedor_ativo(base)}
        return {"texto": texto, "origem": "Google Gemini (sua chave)",
                "provedor_ativo": provedor_ativo(base)}
    return {"texto": _local(funcao, dados), "origem": ROTULO_LOCAL,
            "provedor_ativo": provedor_ativo(base)}


def provedores_pesquisa(base):
    """Quais IAs de pesquisa estao disponiveis DE VERDADE neste PC.

    So entra quem tem chave propria conectada.
    nao no Painel; Copilot nao oferece chave pessoal de API para isto --
    os dois aparecem rotulados, sem promessa e sem login automatizado."""
    est = estado_chaves(base)
    lista = []
    for prov in ("gemini", "claude"):
        e = est.get(prov, {})
        lista.append({"id": prov, "nome": e.get("nome", prov),
                      "disponivel": bool(e.get("tem_chave") and e.get("selecionado")),
                      "mascara": e.get("mascara", ""),
                      "passo": "Minha chave de IA -> colar a chave -> Usar esta"})
    lista.append({"id": "chat-externo", "nome": "Assistente de chat externo", "disponivel": False,
                  "mascara": "", "passo": "mora no chat com voce, nao usa chave no Painel"})
    lista.append({"id": "copilot", "nome": "Copilot", "disponivel": False,
                  "mascara": "", "passo": "sem chave pessoal de API para o Painel; nada de login automatizado"})
    return lista


def _claude(base, instrucao, pedido, max_tokens=1500):
    chave = carregar_chaves(base).get("claude", "")
    if not chave:
        return None, "sem chave"
    if selecionados(base).get("assistente") != "claude":
        return None, "nao selecionada"
    corpo = json.dumps({"model": MODELO_CLAUDE, "max_tokens": max_tokens,
                        "system": instrucao,
                        "messages": [{"role": "user", "content": pedido}]}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=corpo, method="POST",
        headers={"Content-Type": "application/json", "x-api-key": chave,
                 "anthropic-version": "2023-06-01"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            dados = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return None, "A Anthropic respondeu com erro %d. Confira a chave/cota." % e.code
    except Exception:
        return None, "Sem resposta da Anthropic (internet?)."
    texto = "".join(b.get("text", "") for b in dados.get("content", [])
                    if b.get("type") == "text").strip()
    return (texto, "") if texto else (None, "A Anthropic respondeu vazio.")


def pesquisar(base, pergunta):
    """Gotas de milagre: pesquisa com o provedor conectado, chave dele.

    Devolve resposta + provedor usado; fontes so se o provedor der.
    Quem chama guarda na memoria local. Custo/cota: da conta dele."""
    pergunta = _limpo(pergunta, 600)
    if not pergunta:
        return {"erro": "Escreva a pergunta da pesquisa."}
    sel = selecionados(base).get("assistente", "")
    instrucao = ("Pesquise e responda em portugues simples para um afiliado "
                 "brasileiro (produto, publico 45+/gestantes/pet, tecnica de "
                 "video curto, tendencia). Seja honesto sobre o que nao sabe; "
                 "cite fontes/links apenas se tiver certeza deles, nunca "
                 "invente fonte, preco ou numero. Termine com 1 passo pratico.")
    if sel == "gemini":
        texto, erro = _gemini(base, instrucao, pergunta, max_tokens=1500)
        nome = "Google Gemini"
    elif sel == "claude":
        texto, erro = _claude(base, instrucao, pergunta)
        nome = "Claude (Anthropic)"
    else:
        return {"erro": "Nenhuma IA de pesquisa conectada. Passo: Minha chave "
                        "de IA -> cole a chave do Gemini (gratis no AI Studio) "
                        "ou do Claude -> Usar esta. "
                        "Copilot nao tem chave pessoal para o Painel."}
    if erro:
        return {"erro": erro, "provedor": nome}
    return {"ok": True, "provedor": nome, "pergunta": pergunta,
            "resposta": texto[:6000]}
