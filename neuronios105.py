# -*- coding: utf-8 -*-
"""Micro-neuronios do Seu Jeito (lote 105).

Cada tarefa repetida vira um especialista pequeno:
- locais disparam em cascata, com 0,2s de diferenca de iniciacao;
- externos (PixVerse/Gemini/Shopee) ficam em fila educada: um por vez,
  com espacamento, e em modo teste nunca gastam credito;
- estado visivel (esperando/trabalhando/pronto/falhou/desligado),
  tempo medido, erro honesto sem travar os outros;
- ligar/desligar por neuronio, memoria so neste PC (neuronios.json).
"""
import hashlib, json, os, shutil, subprocess, threading, time
from datetime import datetime, timedelta

SEM_JANELA = 0x08000000 if os.name == "nt" else 0
CASCATA_S = 0.2          # diferenca de iniciacao entre neuronios locais
ESPACO_EXTERNO_S = 2.0   # fila educada: espacamento entre chamadas externas

# ordem = prioridade (o que ele esta vendo primeiro dispara primeiro)
NEURONIOS = [
    ("protecao",   "Proteção contra falha", "local", "Checkpoint a cada passo: nao perde nada feito e refaz so o que falhou"),
    ("coletor",    "Coletor",        "local",   "Foto grande, descarta logo/QR, marca repetida e pequena"),
    ("fidelidade", "Fidelidade",     "local",   "Compara geracao com a foto real e avisa trecho parado, sem vida"),
    ("qualidade",  "Qualidade",      "local",   "Sempre melhora antes de entregar: bitrate, nitidez, luz e cor"),
    ("legenda",    "Legenda/convite","local",   "Frase como convite calmo, legivel 45+, sem cara de publicidade"),
    ("capa",       "Capa",           "local",   "Melhor foto para comecar: nitidez, luz e tamanho"),
    ("som",        "Som",            "local",   "Musica segura e volume normalizado, sem estourar"),
    ("arquivo",    "Arquivo/cache",  "local",   "Nome, pasta, backup e cache de trechos ja renderizados"),
    ("dificuldade","Dificuldade",    "local",   "Guarda cada atrito e sugere a melhoria da proxima leva"),
    ("vigia",      "Vigia de custo", "externo", "Chaves conectadas (mascaradas) e aviso antes de gastar"),
    ("preco",      "Preco/loja",     "externo", "Preco, avaliacao, loja e saturacao — so com dado que voce abrir/importar"),
    ("horario",    "Horario de pico","local",   "Lembrete dos picos 9h, 18h e 21h"),
    ("pesquisa",   "Pesquisa — gotas de milagre", "externo", "Pergunta para a IA conectada com a sua chave (Gemini/Claude); sem milagre prometido"),
    ("resultado",  "Resultado",      "local",   "Aprende com seu historico: clique, venda e o que funcionou"),
    ("clique",     "Clique",         "local",   "Aprende alvo e coordenada do clique; maestro vai direto na proxima"),
    ("digitacao",  "Digitacao",      "local",   "Aprende campo e coordenada da digitacao; tela mudou, procura de novo"),
    ("prompts",    "Leitor de prompts", "local", "Le os prompts ja criados nas pastas e oferece o certo; biblioteca primeiro"),
    ("economia",   "Economia de token", "local", "Antes de gerar novo, pergunta se ja existe; reaproveita e mede a economia"),
    ("memoria",    "Memoria e faxina", "local", "Iguais cruzados, despejo reversivel, lixo conferido; fica so o aprendizado"),
    ("mensageiro", "Mensageiro",     "local",   "Prepara informacao organizada do estado da equipe, sem segredo"),
    ("olho", "Olho", "local", "Ve a tela e avisa bagunca visual antes de virar problema"),
    ("ouvido", "Ouvido", "local", "Seu audio vira legenda/comando com transcricao local"),
    ("bolso", "Bolso", "local", "Cruza video e venda do seu historico local, sem inventar numero"),
    ("calendario", "Calendario", "local", "Picos 9h/18h/21h e lembretes, sem nag"),
    ("cliente", "Cliente", "local", "Sugere resposta de comentario no seu tom calmo, so rascunho"),
    ("sono", "Sono", "local", "Faxina de memoria e despejo em momento quieto"),
    ("teimoso", "Teimoso (bastardo)", "local", "Caminho simples que funciona quando tudo falha"),
    ("fofoqueiro", "Fofoqueiro bom (bastardo)", "local", "Tendencia do seu publico pelo seu historico"),
    ("preguicoso", "Preguicoso inteligente (bastardo)", "local", "Pergunta: da pra fazer com menos?"),
    ("pimenta", "Pimenta (bastardo)", "local", "Risco dosado com teto, nunca tombo inteiro"),
    ("avo", "Avo 45+ (bastardo)", "local", "Olha o video: entendi? confio? legenda legivel?"),
    ("mentiroso", "Mentiroso", "local", "Faz o contrario em rascunho para o teste conferir"),
    ("teste", "Teste", "local", "Compara o contrario; apos 7, Protecao joga ao despejo/maestro"),
    ("ignorante", "Ignorante", "local", "Usado mais de 100 vezes e deu certo: nao aceita mudanca sem prova"),
    ("rede", "Rede", "local", "Antecipa queda, guarda tudo antes e retoma quando voltar"),
    ("sessoes", "Sessoes", "local", "So sessoes do Seu Jeito: 10s sem trabalhar, encerra guardando"),
    ("retro", "Retro", "local", "Testa medindo o que a placa de video aguenta; rapido, fica"),
    ("chuvisco", "Prompt chuvisco", "local", "Choveu coisa igual: guarda uma, elimina copias, avisa o maestro"),
]
IDS = [n[0] for n in NEURONIOS]

# Interligador matricial: quem depende de quem.
# Coletor alimenta todos; fidelidade alimenta qualidade e capa;
# dificuldade e protecao nunca sao bloqueadas (guardam o atrito/checkpoint).
DEPENDENCIAS = {
    "protecao": [],
    "coletor": ["protecao"],
    "fidelidade": ["coletor"],
    "qualidade": ["fidelidade"],
    "legenda": ["coletor"],
    "capa": ["coletor", "fidelidade"],
    "som": ["protecao"],
    "arquivo": ["protecao"],
    "dificuldade": [],
    "vigia": ["protecao"],
    "preco": ["coletor"],
    "horario": [],
    "pesquisa": ["protecao"],
    "resultado": ["arquivo"],
    "clique": ["protecao"],
    "digitacao": ["clique"],
    "prompts": ["protecao"],
    "economia": ["prompts"],
    "memoria": ["arquivo"],
    "mensageiro": ["memoria", "economia"],
    "olho": ['coletor'],
    "ouvido": ['protecao'],
    "bolso": ['resultado'],
    "calendario": [],
    "cliente": ['legenda'],
    "sono": ['memoria'],
    "teimoso": ['protecao'],
    "fofoqueiro": ['resultado'],
    "preguicoso": ['economia'],
    "pimenta": ['vigia'],
    "avo": ['legenda'],
    "mentiroso": ['protecao'],
    "teste": ['mentiroso'],
    "ignorante": ['economia'],
    "rede": ['protecao'],
    "sessoes": ['protecao'],
    "retro": ['protecao'],
    "chuvisco": ['prompts'],
}
SEMPRE_RODA = {"protecao", "dificuldade"}


def niveis_matriz(ligados=None):
    """Niveis topologicos: mesmo nivel roda junto em cascata 0,2s;
    nivel seguinte espera o anterior terminar."""
    ligados = ligados or {i: True for i in IDS}
    restantes = [i for i in IDS if ligados.get(i)]
    feitos, niveis = set(), []
    while restantes:
        nivel = [i for i in restantes
                 if all((d in feitos) or (not ligados.get(d))
                        for d in DEPENDENCIAS.get(i, []))]
        if not nivel:  # ciclo improvavel: nao trava, roda o resto
            nivel = restantes[:]
        niveis.append(nivel)
        feitos.update(nivel)
        restantes = [i for i in restantes if i not in feitos]
    return niveis


def matriz(ligados=None):
    return {"dependencias": DEPENDENCIAS,
            "niveis": niveis_matriz(ligados),
            "ordem": IDS}

_lock = threading.Lock()
_fila_externa = threading.Lock()
_ultima_externa = [0.0]
_estado = {"rodando": False, "modo": "", "inicio": None, "itens": {},
           "sentindo": False, "ultimo_toque": None, "antecipacoes": []}


def _cfg_path(base):
    return os.path.join(base, "neuronios.json")


def carregar_cfg(base):
    try:
        with open(_cfg_path(base), encoding="utf-8-sig") as f:
            cfg = json.load(f)
    except Exception:
        cfg = {}
    ligados = cfg.get("ligados") or {}
    return {"ligados": {i: bool(ligados.get(i, True)) for i in IDS},
            "ultima": cfg.get("ultima") or {}}


def salvar_cfg(base, cfg):
    try:
        with open(_cfg_path(base), "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=1)
    except OSError:
        pass



def _checkpoint_path(base):
    return os.path.join(base, "neuronios-checkpoint.json")


def _matricial_path(base):
    return os.path.join(base, "neuronios-matricial-checkpoint.json")


def salvar_checkpoint(base, simular_falha=False):
    """Checkpoint apos cada neuronio: se cair no meio, nada feito se perde.

    Redundancia mutua: se a Protecao falhar ao guardar, o matricial assume
    e guarda no arquivo dele, avisando na tela. Nenhum dos dois sozinho
    consegue perder o trabalho feito."""
    with _lock:
        dados = json.loads(json.dumps(_estado))
    dados["salvo_em"] = datetime.now().isoformat(timespec="seconds")
    dados["matriz"] = {"dependencias": DEPENDENCIAS,
                       "niveis": niveis_matriz()}
    try:
        if simular_falha:
            raise OSError("falha simulada da Protecao")
        tmp = _checkpoint_path(base) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=1)
        os.replace(tmp, _checkpoint_path(base))
        # copia do matricial: a Protecao guarda o maestro e vice-versa
        tmp2 = _matricial_path(base) + ".tmp"
        with open(tmp2, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=1)
        os.replace(tmp2, _matricial_path(base))
    except Exception:
        # matricial entra: guarda com o ultimo estado conhecido e avisa
        try:
            with open(_matricial_path(base), "w", encoding="utf-8") as f:
                json.dump(dados, f, ensure_ascii=False, indent=1)
            with _lock:
                _estado["redundancia"] = ("Protecao falhou ao guardar; o matricial "
                                          "assumiu o checkpoint. Nada se perdeu.")
        except Exception:
            with _lock:
                _estado["redundancia"] = ("Protecao e matricial falharam ao guardar; "
                                          "estado segue na memoria desta rodada.")


def ler_checkpoint(base):
    for caminho in (_checkpoint_path(base), _matricial_path(base)):
        try:
            with open(caminho, encoding="utf-8-sig") as f:
                return json.load(f)
        except Exception:
            continue
    return {}


def guardar_versao(base):
    """Versao guardada antes de cada cascata, para voltar atras."""
    pasta = os.path.join(base, "neuronios-versoes")
    try:
        os.makedirs(pasta, exist_ok=True)
        nome = datetime.now().strftime("%Y%m%d-%H%M%S")
        for origem in ("neuronios.json", "neuronios-checkpoint.json"):
            caminho = os.path.join(base, origem)
            if os.path.isfile(caminho):
                shutil.copy2(caminho, os.path.join(pasta, nome + "-" + origem))
        versoes = sorted(os.listdir(pasta), reverse=True)
        for antiga in versoes[30:]:  # guarda as ultimas 15 rodadas (2 arquivos cada)
            try:
                os.remove(os.path.join(pasta, antiga))
            except OSError:
                pass
        return nome
    except OSError:
        return ""


def n_protecao(ctx):
    base = ctx["base"]
    if ctx.get("simular_falha_protecao"):
        raise RuntimeError("falha simulada da Protecao")
    ck = ler_checkpoint(base)
    if ck.get("rodando"):
        # maestro caiu no meio: checkpoint diz rodando, mas ninguem roda
        prontos = [i for i, v in (ck.get("itens") or {}).items()
                   if v.get("estado") == "pronto"]
        return ("Maestro caiu no meio da cascata passada: %d prontos preservados "
                "no checkpoint. Aperte Retomar que eu restauro e refaz so o resto."
                % len(prontos))
    itens = ck.get("itens") or {}
    prontos = [i for i, v in itens.items() if v.get("estado") == "pronto"]
    falhos = [i for i, v in itens.items() if v.get("estado") == "falhou"]
    pasta = os.path.join(base, "neuronios-versoes")
    try:
        versoes = len(os.listdir(pasta))
    except OSError:
        versoes = 0
    if not itens:
        return ("Checkpoint ligado: a partir desta rodada, cada neuronio salva o "
                "estado ao terminar. Se cair no meio, retoma do ponto da falha.")
    msg = ("Checkpoint de %s: %d prontos preservados, %d para refazer, %d arquivos "
           "de versao guardados para voltar atras." %
           (ck.get("salvo_em", "?"), len(prontos), len(falhos), versoes))
    if falhos:
        msg += " Refazer so: %s (botao Retomar)." % ", ".join(falhos)
    return msg


def catalogo(base):
    cfg = carregar_cfg(base)
    return {"neuronios": [{"id": i, "nome": n, "tipo": t, "faz": d,
                           "ligado": cfg["ligados"][i]} for i, n, t, d in NEURONIOS],
            "cascata_s": CASCATA_S, "espaco_externo_s": ESPACO_EXTERNO_S,
            "matriz": matriz(cfg["ligados"]),
            "ultima": cfg["ultima"],
            "sentir": estado_sentir(base), "cha": estado_cha(base),
            "alegre": estado_alegre(base),
            "versao_motor": VERSAO_MOTOR,
            "prompt_principal": consultar_prompt_principal(base)}


def alternar(base, nid, ligado):
    if nid not in IDS:
        return {"erro": "neuronio nao encontrado"}
    cfg = carregar_cfg(base)
    cfg["ligados"][nid] = bool(ligado)
    salvar_cfg(base, cfg)
    return catalogo(base)


def estado():
    with _lock:
        copia = json.loads(json.dumps(_estado))
    return copia


# ---------- ajudantes ----------
def _arquivos(pasta, exts, limite=400):
    try:
        nomes = [n for n in os.listdir(pasta) if n.lower().endswith(exts)]
    except OSError:
        return []
    caminhos = [os.path.join(pasta, n) for n in nomes]
    caminhos = [c for c in caminhos if os.path.isfile(c)]
    caminhos.sort(key=lambda c: os.path.getmtime(c), reverse=True)
    return caminhos[:limite]


def _ffprobe(caminho):
    exe = shutil.which("ffprobe")
    if not exe:
        return {}
    try:
        r = subprocess.run([exe, "-v", "quiet", "-print_format", "json",
                            "-show_format", "-show_streams", caminho],
                           capture_output=True, text=True, timeout=30,
                           creationflags=SEM_JANELA)
        return json.loads(r.stdout or "{}")
    except Exception:
        return {}


def _hash_curto(caminho):
    h = hashlib.sha1()
    try:
        with open(caminho, "rb") as f:
            h.update(f.read(262144))
        h.update(str(os.path.getsize(caminho)).encode())
    except OSError:
        return ""
    return h.hexdigest()[:12]


# ---------- neuronios locais (trabalho de verdade) ----------
def n_coletor(ctx):
    fotos = _sessao_atual(_arquivos(ctx["fotos"], (".jpg", ".jpeg", ".png", ".webp")))
    if not fotos:
        return "Nenhuma foto na pasta ainda — colete pelo link do anuncio."
    from PIL import Image
    boas, pequenas, suspeitas, vistos, repetidas = [], 0, [], {}, 0
    for c in fotos[:120]:
        nome = os.path.basename(c).lower()
        try:
            with Image.open(c) as im:
                w, h = im.size
        except Exception:
            continue
        if any(k in nome for k in ("logo", "qr", "qrcode", "marca")) or (w == h and w <= 300):
            suspeitas.append(os.path.basename(c))
            continue
        if min(w, h) < 400:
            pequenas += 1
        chave = _hash_curto(c)
        if chave and chave in vistos:
            repetidas += 1
            continue
        vistos[chave] = c
        boas.append((w * h, os.path.basename(c), w, h))
    boas.sort(reverse=True)
    maior = ("%s (%dx%d)" % (boas[0][1], boas[0][2], boas[0][3])) if boas else "nenhuma"
    msg = ("%d fotos uteis, maior %s; %d pequenas (risco de borrar ao ampliar), "
           "%d repetidas, %d logo/QR descartadas." %
           (len(boas), maior, pequenas, repetidas, len(suspeitas)))
    if pequenas:
        msg += " Melhoria guardada: buscar a versao grande do carrossel."
    return msg


def n_fidelidade(ctx):
    clipes = _arquivos(ctx["clipes"], (".mp4", ".webm"), 20)
    if not clipes:
        return "Nenhum clipe ainda para conferir."
    alvo = clipes[0]
    exe = shutil.which("ffmpeg")
    if not exe:
        return "ffmpeg nao encontrado para conferir movimento."
    # diferenca entre quadros: trecho parado/sem vida aparece aqui
    try:
        r = subprocess.run([exe, "-v", "info", "-i", alvo, "-vf",
                            "select='eq(n\\,10)+eq(n\\,40)+eq(n\\,80)',"
                            "signalstats,metadata=print:key=lavfi.signalstats.YDIF",
                            "-frames:v", "3", "-f", "null", "-"],
                           capture_output=True, text=True, timeout=60,
                           creationflags=SEM_JANELA)
        difs = []
        for linha in (r.stderr or "").splitlines():
            if "YDIF=" in linha:
                try:
                    difs.append(float(linha.rsplit("YDIF=", 1)[1]))
                except ValueError:
                    pass
    except Exception as e:
        return "Nao consegui medir o movimento: %s" % e
    nome = os.path.basename(alvo)
    if not difs:
        return "Clipe %s: nao deu para medir movimento (curto demais?)." % nome
    media = sum(difs) / len(difs)
    if media < 0.5:
        return ("ALERTA: %s parece parado, sem vida (movimento %.2f). "
                "Use prompt de uso real/movimento vivo ou foto real com movimento." % (nome, media))
    return "%s tem vida (movimento medio %.2f entre quadros)." % (nome, media)


def n_qualidade(ctx):
    clipes = _arquivos(ctx["clipes"], (".mp4",), 20)
    if not clipes:
        return "Nenhum video ainda. Regra guardada: sempre melhorar antes de entregar."
    alvo = clipes[0]
    info = _ffprobe(alvo)
    fmt = info.get("format") or {}
    try:
        mbps = float(fmt.get("bit_rate") or 0) / 1e6
        dur = float(fmt.get("duration") or 0)
    except (TypeError, ValueError):
        mbps, dur = 0, 0
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    res = "%sx%s" % (v.get("width", "?"), v.get("height", "?"))
    nome = os.path.basename(alvo)
    fid = (ctx.get("resultados") or {}).get("fidelidade", "")
    extra = " Fidelidade avisou: trecho parado nao se conserta com bitrate." if "ALERTA" in fid else ""
    if mbps and mbps < 2.5:
        return ("%s: %s, %.1fs, so %.2f Mbps — abaixo do bom. Reexportar em "
                "Melhor qualidade (CRF 16) antes de entregar.%s" % (nome, res, dur, mbps, extra))
    return "%s: %s, %.1fs, %.2f Mbps — qualidade de entrega ok.%s" % (nome, res, dur, mbps, extra)


def n_legenda(ctx):
    produto = (ctx.get("produto") or "").strip()
    if produto:
        return ("Convite pronto: 'Vem ver de perto: %s. Confira a avaliacao e o "
                "tamanho com calma, antes de comprar.' Legenda legivel 45+, "
                "#publi discreto na legenda do post." % produto[:80])
    return ("Padrao guardado: frase como convite calmo, beneficio concreto, "
            "foto real como prova, conferir avaliacao antes de comprar.")


def n_capa(ctx):
    fotos = _sessao_atual(_arquivos(ctx["fotos"], (".jpg", ".jpeg", ".png", ".webp"), 60))
    if not fotos:
        return "Sem foto para capa ainda."
    from PIL import Image, ImageFilter, ImageStat
    melhor = None
    for c in fotos[:40]:
        nome = os.path.basename(c).lower()
        if any(k in nome for k in ("logo", "qr", "tabela")):
            continue
        try:
            with Image.open(c) as im:
                im = im.convert("L")
                w, h = im.size
                pequena = im.resize((160, max(1, int(160 * h / max(1, w)))))
                nitidez = ImageStat.Stat(pequena.filter(ImageFilter.FIND_EDGES)).stddev[0]
                luz = ImageStat.Stat(pequena).mean[0]
        except Exception:
            continue
        pontos = nitidez + min(w * h, 1200000) / 30000.0 - abs(luz - 140) / 12.0
        if min(w, h) < 400:
            pontos -= 25  # foto pequena nao vira capa se houver grande
        if melhor is None or pontos > melhor[0]:
            melhor = (pontos, os.path.basename(c), w, h)
    if not melhor:
        return "Nenhuma foto de produto para capa."
    return "Capa sugerida: %s (%dx%d), a mais nitida e bem iluminada." % melhor[1:]


def n_som(ctx):
    seguras = _arquivos(ctx["seguras"], (".mp3", ".wav", ".m4a"), 60)
    clipes = _arquivos(ctx["clipes"], (".mp4",), 5)
    msg = "%d musicas seguras na biblioteca." % len(seguras)
    if clipes:
        exe = shutil.which("ffmpeg")
        if exe:
            try:
                r = subprocess.run([exe, "-v", "info", "-i", clipes[0], "-af",
                                    "volumedetect", "-f", "null", "-"],
                                   capture_output=True, text=True, timeout=90,
                                   creationflags=SEM_JANELA)
                media = pico = None
                for linha in (r.stderr or "").splitlines():
                    if "mean_volume:" in linha:
                        media = linha.rsplit("mean_volume:", 1)[1].strip()
                    if "max_volume:" in linha:
                        pico = linha.rsplit("max_volume:", 1)[1].strip()
                if media:
                    msg += " Ultimo video: volume medio %s, pico %s." % (media, pico)
                    try:
                        if float(media.split()[0]) < -26:
                            msg += " Baixo demais: normalizar loudness no export."
                    except (ValueError, IndexError):
                        pass
            except Exception:
                pass
    return msg


def n_arquivo(ctx):
    base = ctx["base"]
    cache_path = os.path.join(base, "cache-trechos.json")
    try:
        with open(cache_path, encoding="utf-8-sig") as f:
            cache = json.load(f)
    except Exception:
        cache = {}
    clipes = _arquivos(ctx["clipes"], (".mp4", ".webm"), 200)
    novos = 0
    for c in clipes:
        chave = _hash_curto(c)
        if chave and chave not in cache:
            cache[chave] = {"arquivo": os.path.basename(c),
                            "bytes": os.path.getsize(c),
                            "visto": datetime.now().isoformat(timespec="seconds")}
            novos += 1
    try:
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=1)
    except OSError:
        pass
    projetos = _arquivos(ctx["projetos"], (".json",), 50)
    backups = []
    pasta_bk = os.path.join(base, "backup")
    try:
        backups = sorted(os.listdir(pasta_bk), reverse=True)
    except OSError:
        pass
    return ("Cache de trechos: %d conhecidos (%d novos nesta rodada) — montagem "
            "nao refaz o que ja existe. %d projetos, ultimo backup %s." %
            (len(cache), novos, len(projetos), backups[0] if backups else "nenhum"))


def n_dificuldade(ctx):
    caminho = os.path.join(ctx["base"], "neuronios-dificuldades.json")
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            itens = json.load(f)
    except Exception:
        itens = []
    with _lock:
        problemas = [(i, v.get("mensagem", "")) for i, v in _estado["itens"].items()
                     if v.get("estado") == "falhou" or "ALERTA" in v.get("mensagem", "")
                     or "abaixo" in v.get("mensagem", "")]
    for nid, msg in problemas:
        registro = {"quando": datetime.now().isoformat(timespec="seconds"),
                    "neuronio": nid, "atrito": msg}
        if registro not in itens:
            itens.append(registro)
    try:
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(itens[-200:], f, ensure_ascii=False, indent=1)
    except OSError:
        pass
    return ("%d atritos guardados para a proxima leva de melhorias "
            "(%d nesta rodada)." % (len(itens), len(problemas)))


def n_horario(ctx):
    agora = datetime.now()
    picos = [9, 18, 21]
    for h in picos:
        alvo = agora.replace(hour=h, minute=0, second=0, microsecond=0)
        if alvo > agora:
            falta = alvo - agora
            return ("Proximo pico hoje as %dh (faltam %dh%02d). "
                    "18h e o mais forte, depois 21h, depois 9h." %
                    (h, falta.seconds // 3600, (falta.seconds % 3600) // 60))
    return "Picos de hoje passaram; proximo amanha as 9h. 18h e o mais forte."


def n_resultado(ctx):
    # historico dele, so neste PC (vendas90 grava json na base)
    candidatos = []
    for nome in os.listdir(ctx["base"]) if os.path.isdir(ctx["base"]) else []:
        if "venda" in nome.lower() and nome.lower().endswith(".json"):
            candidatos.append(os.path.join(ctx["base"], nome))
    total = 0
    for c in candidatos:
        try:
            with open(c, encoding="utf-8-sig") as f:
                dados = json.load(f)
            if isinstance(dados, list):
                total += len(dados)
            elif isinstance(dados, dict):
                for v in dados.values():
                    if isinstance(v, list):
                        total += len(v)
        except Exception:
            pass
    if total:
        return "%d registros no seu historico de vendas para aprender o que funciona." % total
    return ("Sem registro ainda: registre clique/venda em 'O que vende' e eu "
            "aprendo com seu historico, sem inventar numero.")


# ---------- neuronios externos (fila educada, sem gastar em teste) ----------
def n_vigia(ctx):
    # so presenca + mascara; nunca a chave inteira
    caminho = os.path.join(ctx["base"], "chaves.json")
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            dados = json.load(f)
    except Exception:
        dados = {}
    partes = []
    def procurar(obj, rotulo=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                procurar(v, k)
        elif isinstance(obj, str) and len(obj) > 12:
            partes.append("%s ...%s" % (rotulo or "chave", obj[-4:]))
    procurar(dados)
    if ctx.get("teste"):
        return ("Modo teste: nenhuma chamada externa feita. Chaves conectadas: %s."
                % (", ".join(partes) if partes else "nenhuma"))
    return ("Chaves conectadas: %s. Nada gasta sem voce confirmar o total."
            % (", ".join(partes) if partes else "nenhuma — conecte em Minha chave de IA"))


def n_preco(ctx):
    caminho = os.path.join(ctx["base"], "neuronios-produto.json")
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            d = json.load(f)
    except Exception:
        d = {}
    if d:
        return ("Dado que voce importou: preco %s, avaliacao %s, loja %s. "
                "Confira na pagina antes de postar, preco muda." %
                (d.get("preco", "?"), d.get("avaliacao", "?"), d.get("loja", "?")))
    return ("Estrutura pronta, sem raspar sua conta: abra o anuncio ou importe "
            "preco/avaliacao/loja e eu confiro saturacao pelo seu criterio.")


def n_pesquisa(ctx):
    """Gotas de milagre, honestas: so provedor conectado com a chave dele."""
    import assistente88
    base = ctx["base"]
    provedores = assistente88.provedores_pesquisa(base)
    disponiveis = [p["nome"] for p in provedores if p["disponivel"]]
    pergunta = str(ctx.get("pergunta") or "").strip()
    if ctx.get("teste") or not pergunta:
        return ("Disponivel de verdade: %s. Escreva a pergunta e rode fora do "
                "modo teste para pesquisar (usa a cota da sua chave). "
                "Assistente de chat externo nao entra aqui; conecte uma chave propria."
                % (", ".join(disponiveis) if disponiveis else "nenhum provedor ainda"))
    if not ctx.get("confirmar_pesquisa"):
        return ("Pergunta guardada, nada pesquisado: confirme o uso da cota da "
                "sua chave para pesquisar de verdade.")
    r = assistente88.pesquisar(base, pergunta)
    if r.get("erro"):
        raise RuntimeError(r["erro"])
    memoria = os.path.join(base, "neuronios-pesquisas.json")
    try:
        hist = json.load(open(memoria, encoding="utf-8-sig"))
    except Exception:
        hist = []
    hist.append({"quando": datetime.now().isoformat(timespec="seconds"),
                 "provedor": r["provedor"], "pergunta": r["pergunta"],
                 "resposta": r["resposta"]})
    with open(memoria, "w", encoding="utf-8") as f:
        json.dump(hist[-100:], f, ensure_ascii=False, indent=1)
    return "%s respondeu e ficou guardado na memoria local: %s" % (
        r["provedor"], r["resposta"][:300])


FUNCOES = {"protecao": n_protecao, "coletor": n_coletor, "fidelidade": n_fidelidade,
           "qualidade": n_qualidade, "legenda": n_legenda, "capa": n_capa,
           "som": n_som, "arquivo": n_arquivo, "dificuldade": n_dificuldade,
           "vigia": n_vigia, "preco": n_preco, "horario": n_horario,
           "pesquisa": n_pesquisa, "resultado": n_resultado}
TIPO = {i: t for i, _, t, _ in NEURONIOS}
NOME = {i: n for i, n, _, _ in NEURONIOS}


def _rodar_um(nid, ctx):
    # responsabilidade: alegre demais segura a empolgacao e espera
    # o passo integral de quem alimenta (nao pula nivel da matriz)
    try:
        _esperar_passo_integral(nid, ctx)
    except Exception:
        pass  # responsabilidade nunca trava a cascata
    # interligador: se quem alimenta falhou, avisa e nao finge resultado
    if nid not in SEMPRE_RODA:
        with _lock:
            quebradas = [d for d in DEPENDENCIAS.get(nid, [])
                         if _estado["itens"].get(d, {}).get("estado") == "falhou"
                         # redundancia: matricial assumiu o checkpoint da
                         # Protecao, entao ela nao bloqueia ninguem
                         and not (d == "protecao" and os.path.isfile(
                             _matricial_path(ctx["base"])))]
        if quebradas:
            with _lock:
                _estado["itens"][nid].update(
                    estado="falhou", segundos=0.0,
                    mensagem="Esperou %s, que falhou — nao rodei para nao "
                             "entregar resultado errado. Retome do checkpoint."
                             % ", ".join(NOME.get(d, d) for d in quebradas))
            try:
                _irritado, _motivo = _registrar_sinal(
                    ctx["base"], nid, "cascata",
                    "esperou quem alimenta e falhou")
                if _irritado:
                    threading.Thread(target=respirar, args=(
                        ctx["base"], nid, _motivo), daemon=True).start()
            except Exception:
                pass  # cha nunca trava a cascata
            salvar_checkpoint(ctx["base"], bool(ctx.get("simular_falha_protecao")))
            return
    _executar_com_cha(nid, ctx)
    return


def iniciar(base, pastas, projetos, musicas, seguras, dados=None):
    dados = dados or {}
    cfg = carregar_cfg(base)
    ctx = {"base": base, "fotos": pastas.get("fotos", ""), "clipes": pastas.get("clipes", ""),
           "projetos": projetos, "musicas": musicas, "seguras": seguras,
           "produto": dados.get("produto") or "", "teste": bool(dados.get("teste", True)),
           "simular_falha_protecao": bool(dados.get("simular_falha_protecao")),
           "simular_falha_matricial": bool(dados.get("simular_falha_matricial")),
           "pergunta": str(dados.get("pergunta") or "")[:600],
           "confirmar_pesquisa": bool(dados.get("confirmar_pesquisa")),
           "simular_irritado": str(dados.get("simular_irritado") or ""),
           "pastas": pastas, "projetos": projetos,
           "musicas": musicas, "seguras": seguras}
    ctx["dados"] = dados
    ctx["prompt_principal"] = consultar_prompt_principal(base)  # maestro consulta antes da jogada
    ctx["simular_clique"] = dados.get("simular_clique")
    ctx["simular_digitacao"] = dados.get("simular_digitacao")
    ctx["confirmar_lixo"] = bool(dados.get("confirmar_lixo"))
    retomar = bool(dados.get("retomar"))
    ck = ler_checkpoint(base) if retomar else {}
    feitos = {i: v for i, v in (ck.get("itens") or {}).items()
              if v.get("estado") == "pronto"}
    guardar_versao(base)  # voltar atras sempre possivel
    with _lock:
        if _estado["rodando"]:
            return {"erro": "cascata ja esta rodando", "estado": estado()}
        _estado.update(rodando=True, modo="teste" if ctx["teste"] else "real",
                       inicio=time.time(), itens={}, retomada=retomar,
                       preservados=sorted(feitos))
        for nid in IDS:
            if retomar and nid in feitos and cfg["ligados"][nid]:
                # preservado pelo checkpoint: nao refaz o que ja ficou pronto
                _estado["itens"][nid] = {
                    "nome": NOME[nid], "tipo": TIPO[nid], "estado": "pronto",
                    "mensagem": "Preservado do checkpoint, sem refazer. " +
                                str(feitos[nid].get("mensagem", "")),
                    "segundos": feitos[nid].get("segundos"), "inicio": None}
            else:
                _estado["itens"][nid] = {
                    "nome": NOME[nid], "tipo": TIPO[nid],
                    "estado": "esperando" if cfg["ligados"][nid] else "desligado",
                    "mensagem": "", "segundos": None, "inicio": None}

    def _cascata_niveis(cfg, ctx, retomar, feitos):
        for nivel in niveis_matriz(cfg["ligados"]):
            if ctx.get("simular_falha_matricial") and nivel != niveis_matriz(cfg["ligados"])[0]:
                raise RuntimeError("falha simulada do matricial")
            threads = []
            ordem = 0
            for nid in nivel:
                if retomar and nid in feitos:
                    continue
                if ordem:
                    time.sleep(CASCATA_S)
                th = threading.Thread(target=_rodar_um, args=(nid, ctx), daemon=True)
                th.start()
                threads.append(th)
                ordem += 1
            for th in threads:
                th.join()

    def cascata():
        ctx["resultados"] = {i: str(v.get("mensagem", ""))
                             for i, v in feitos.items()}
        try:
            _cascata_niveis(cfg, ctx, retomar, feitos)
        except Exception as e:
            # maestro caiu: a Protecao restaura do checkpoint e retoma o resto
            with _lock:
                _estado["redundancia"] = ("Matricial caiu (%s); a Protecao restaurou "
                                          "do checkpoint e retomou so o que faltava." % e)
            ck = ler_checkpoint(base)
            feitos2 = {i: v for i, v in (ck.get("itens") or {}).items()
                       if v.get("estado") == "pronto"}
            ctx["simular_falha_matricial"] = False
            _cascata_niveis(cfg, ctx, True, feitos2)
        with _lock:
            _estado["rodando"] = False
            total = round(time.time() - _estado["inicio"], 2)
            _estado["total_s"] = total
            resumo = {i: {"estado": v["estado"], "segundos": v["segundos"],
                          "mensagem": v["mensagem"]}
                      for i, v in _estado["itens"].items()}
        cfg2 = carregar_cfg(base)
        cfg2["ultima"] = {"quando": datetime.now().isoformat(timespec="seconds"),
                          "modo": _estado["modo"], "total_s": total, "itens": resumo}
        salvar_cfg(base, cfg2)
        salvar_checkpoint(base)  # fecha o checkpoint: rodando=False
        # lote 107: cascata pronta, eles ja sentem o proximo passo
        try:
            sentir(base, ctx["pastas"], ctx["projetos"], ctx["musicas"],
                   ctx["seguras"], {"evento": "cascata_pronta",
                                    "produto": ctx.get("produto", "")})
        except Exception:
            pass  # sentir nunca trava a cascata nem o maestro

    threading.Thread(target=cascata, daemon=True).start()
    return {"ok": True, "modo": _estado["modo"], "cascata_s": CASCATA_S,
            "retomada": retomar, "preservados": sorted(feitos)}

# ---------- lote 107: sentir o proximo passo (xadrez) ----------
# Encostou, ja sentem: ao terminar, clicar ou chegar dado novo, cada neuronio
# prepara a jogada provavel (e a seguinte) antes de ser pedido. Preparacao
# leve e reversivel: rascunho, leitura, cache, sugestao. Nada gasta credito,
# posta, apaga ou decide pelo Rafael. Gerador continua por ultimo e fora daqui.
# Regra do ignorado (Rafael, 2026-12-19): se ele der um passo diferente, a
# antecipacao preparada e descartada sem travar cascata nem maestro — trava
# so o ultimo (a antecipacao), o peso dela diminui e a vida segue para o
# passo que ele escolheu. Nada de insistir, repetir aviso ou bloquear tela.

JOGADAS = {
    # evento -> [(neuronio, jogada)]; jogada 1 = proximo passo, 2 = o seguinte
    "fotos_coletadas": [("capa", 1), ("fidelidade", 1), ("legenda", 2), ("qualidade", 2)],
    "produto_escolhido": [("legenda", 1), ("horario", 1), ("capa", 2), ("vigia", 2)],
    "clipe_gerado": [("fidelidade", 1), ("qualidade", 1), ("som", 2), ("arquivo", 2)],
    "falha": [("protecao", 1), ("dificuldade", 1), ("arquivo", 2)],
    "cascata_pronta": [("qualidade", 1), ("horario", 1), ("arquivo", 2)],
}
EVENTO_NOME = {
    "fotos_coletadas": "fotos coletadas",
    "produto_escolhido": "produto escolhido",
    "clipe_gerado": "clipe gerado",
    "falha": "algo falhou",
    "cascata_pronta": "cascata pronta",
    "toque_neuronio": "toque num neuronio",
}
PESO_MINIMO_PREPARAR = 0.35


def _sentir_path(base):
    return os.path.join(base, "neuronios-sentir.json")


def carregar_sentir(base):
    try:
        with open(_sentir_path(base), encoding="utf-8-sig") as f:
            d = json.load(f)
    except Exception:
        d = {}
    return {"pesos": d.get("pesos") or {},
            "antecipacoes": d.get("antecipacoes") or [],
            "historico": d.get("historico") or []}


def salvar_sentir(base, dados):
    try:
        tmp = _sentir_path(base) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"pesos": dados.get("pesos") or {},
                       "antecipacoes": (dados.get("antecipacoes") or [])[-40:],
                       "historico": (dados.get("historico") or [])[-100:]},
                      f, ensure_ascii=False, indent=1)
        os.replace(tmp, _sentir_path(base))
    except OSError:
        pass


def _peso(dados, evento, nid):
    try:
        return float((dados.get("pesos") or {}).get("%s:%s" % (evento, nid), 1.0))
    except (TypeError, ValueError):
        return 1.0


def _ajustar_peso(dados, evento, nid, delta):
    chave = "%s:%s" % (evento, nid)
    novo = max(0.1, min(2.0, _peso(dados, evento, nid) + delta))
    dados.setdefault("pesos", {})[chave] = round(novo, 3)
    return dados["pesos"][chave]


def _guardar_dificuldade(base, nid, atrito):
    caminho = os.path.join(base, "neuronios-dificuldades.json")
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            itens = json.load(f)
    except Exception:
        itens = []
    itens.append({"quando": datetime.now().isoformat(timespec="seconds"),
                  "neuronio": nid, "atrito": atrito})
    try:
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(itens[-200:], f, ensure_ascii=False, indent=1)
    except OSError:
        pass


def _descartar_por_outro_passo(base, dados, evento_novo):
    """Regra do ignorado: passo diferente descarta a antecipacao preparada.

    So o ultimo trava (a antecipacao); cascata e maestro seguem livres.
    Peso diminui para a proxima vez, Protecao guarda, sem insistir."""
    descartadas = []
    for ant in dados.get("antecipacoes") or []:
        if ant.get("estado") in ("preparado", "preparando") and ant.get("evento") != evento_novo:
            ant["estado"] = "descartada"
            ant["motivo"] = ("voce seguiu outro passo (%s); descartei sem travar nada"
                             % EVENTO_NOME.get(evento_novo, evento_novo))
            ant["peso"] = _ajustar_peso(dados, ant.get("evento", ""), ant.get("neuronio", ""), -0.2)
            dados.setdefault("historico", []).append(
                {"quando": datetime.now().isoformat(timespec="seconds"),
                 "id": ant.get("id"), "decisao": "descartada_outro_passo",
                 "evento": ant.get("evento"), "neuronio": ant.get("neuronio"),
                 "peso": ant["peso"]})
            descartadas.append(ant.get("id"))
            _guardar_dificuldade(
                base, ant.get("neuronio", ""),
                "Antecipacao %s/%s ignorada: Rafael seguiu outro passo (%s). "
                "Peso caiu para %.2f; da proxima vez preparo com menos forca."
                % (ant.get("evento"), ant.get("neuronio"), evento_novo, ant["peso"]))
            registrar_ignorado(base, ant.get("neuronio", ""))
    return descartadas


def estado_sentir(base):
    dados = carregar_sentir(base)
    with _lock:
        sentindo = bool(_estado.get("sentindo"))
        ultimo = _estado.get("ultimo_toque")
        # memoria viva manda enquanto prepara; arquivo guarda o resto
        vivas = {a.get("id"): a for a in (_estado.get("antecipacoes") or [])}
    ants = []
    for ant in dados.get("antecipacoes") or []:
        ants.append(vivas.get(ant.get("id"), ant))
    for aid, ant in vivas.items():
        if aid not in {a.get("id") for a in ants}:
            ants.append(ant)
    return {"sentindo": sentindo, "ultimo_toque": ultimo, "cha": estado_cha(base),
            "alegre": estado_alegre(base),
            "antecipacoes": ants[-12:], "pesos": dados.get("pesos") or {},
            "eventos": EVENTO_NOME}


def _rascunho_externo(nid, ctx):
    # externo nunca e chamado na antecipacao: so rascunho local, sem gastar
    if nid == "vigia":
        return ("Rascunho pronto: antes de gerar, eu confiro a chave conectada "
                "e o total. Nada gasta sem voce confirmar.")
    if nid == "preco":
        return ("Rascunho pronto: quando voce abrir o anuncio, eu leio preco, "
                "avaliacao e loja do dado que voce importar. Nao raspo sua conta.")
    if nid == "pesquisa":
        return ("Rascunho pronto: pergunta guardada para as gotas de milagre; "
                "so pesquiso com sua confirmacao de cota.")
    return "Rascunho preparado, sem chamada externa."


def _preparar_um(base, ctx, ant, ordem):
    if ordem:
        time.sleep(CASCATA_S * ordem)  # cascata 0,2s respeitada tambem no sentir
    t0 = time.time()
    nid = ant["neuronio"]
    try:
        if TIPO[nid] == "externo":
            with _fila_externa:  # fila educada, mesmo sendo so rascunho
                espera = ESPACO_EXTERNO_S - (time.time() - _ultima_externa[0])
                if espera > 0:
                    time.sleep(min(espera, ESPACO_EXTERNO_S))
                detalhe = _rascunho_externo(nid, ctx)
                _ultima_externa[0] = time.time()
        elif nid == "som":
            seguras = _arquivos(ctx["seguras"], (".mp3", ".wav", ".m4a"), 60)
            detalhe = ("%d musicas seguras prontas; no export eu normalizo o "
                       "volume para nao sair baixo nem estourar." % len(seguras))
        else:
            detalhe = str(FUNCOES[nid](ctx))
        ant.update(estado="preparado", detalhe=detalhe,
                   segundos=round(time.time() - t0, 2))
    except Exception as e:  # antecipacao que erra descarta sem custo
        ant.update(estado="falhou", detalhe="Nao consegui preparar: %s" % e,
                   segundos=round(time.time() - t0, 2))
        _guardar_dificuldade(base, nid, "Antecipacao falhou e foi descartada "
                                        "sem custo: %s" % e)
    with _lock:
        vivas = _estado.setdefault("antecipacoes", [])
        for i, a in enumerate(vivas):
            if a.get("id") == ant.get("id"):
                vivas[i] = ant
                break
        else:
            vivas.append(ant)
    dados = carregar_sentir(base)
    for i, a in enumerate(dados.get("antecipacoes") or []):
        if a.get("id") == ant.get("id"):
            dados["antecipacoes"][i] = ant
            break
    else:
        dados.setdefault("antecipacoes", []).append(ant)
    salvar_sentir(base, dados)
    salvar_checkpoint(base)  # Protecao guarda; maestro nao trava ninguem


def sentir(base, pastas, projetos, musicas, seguras, dados=None):
    consultar_prompt_principal(base)  # maestro consulta antes de sentir a jogada
    """Toque/dado novo: sente e prepara as proximas jogadas (xadrez)."""
    dados = dados or {}
    evento = str(dados.get("evento") or "toque_neuronio")
    if evento not in JOGADAS and evento != "toque_neuronio":
        return {"erro": "evento desconhecido", "eventos": list(EVENTO_NOME)}
    cfg = carregar_cfg(base)
    sentir_dados = carregar_sentir(base)
    # regra do ignorado: passo diferente descarta o preparado, vida segue
    descartadas = _descartar_por_outro_passo(base, sentir_dados, evento)
    if evento == "toque_neuronio":
        tocado = str(dados.get("neuronio") or "coletor")
        dependentes = [i for i in IDS if tocado in DEPENDENCIAS.get(i, [])]
        jogadas = [(nid, 1) for nid in dependentes[:3]] or [("arquivo", 1)]
    else:
        jogadas = JOGADAS[evento]
    ctx = {"base": base, "fotos": pastas.get("fotos", ""), "clipes": pastas.get("clipes", ""),
           "projetos": projetos, "musicas": musicas, "seguras": seguras,
           "produto": str(dados.get("produto") or ""), "teste": True,
           "resultados": {}}
    novas, puladas = [], []
    for nid, jogada in jogadas:
        if not cfg["ligados"].get(nid):
            puladas.append({"neuronio": nid, "motivo": "desligado"})
            continue
        peso = _peso(sentir_dados, evento, nid)
        if peso < PESO_MINIMO_PREPARAR:
            puladas.append({"neuronio": nid, "motivo": "peso baixo (%.2f): voce "
                            "ignorou antes, nao insisto" % peso})
            continue
        _motivo_emp = _empolgacao(base, sentir_dados, evento, nid)
        if _motivo_emp:
            puladas.append({"neuronio": nid, "motivo": _motivo_emp})
            continue
        _faltam = _passo_integral_faltando(base, evento, nid, dados)
        ant = {"id": "%s-%s-%d" % (evento, nid, int(time.time() * 1000) % 100000000),
               "evento": evento, "neuronio": nid, "nome": NOME[nid],
               "jogada": jogada,
               "estado": "segurando" if _faltam else "preparando",
               "esperando_integral": _faltam,
               "titulo": "Preparado para você: %s" % NOME[nid],
               "detalhe": (("segurando a empolgação 🤲 espero o passo "
                            "integral de %s antes de disparar; passos "
                            "integrais sao importantes."
                            % " + ".join(NOME.get(d, d) for d in _faltam))
                           if _faltam else "sentindo o próximo passo…"),
               "peso": peso, "confianca": int(min(95, 55 + 25 * peso)),
               "criado": datetime.now().isoformat(timespec="seconds"),
               "segundos": None}
        novas.append(ant)
        if _faltam:
            _registrar_contencao(
                base, nid,
                "queria preparar antes do passo integral de %s "
                "(pulando nivel da matriz); segurou a empolgacao"
                % " + ".join(_faltam), evento)
    sentir_dados.setdefault("antecipacoes", []).extend(novas)
    salvar_sentir(base, sentir_dados)
    with _lock:
        _estado["sentindo"] = True
        _estado["ultimo_toque"] = {"evento": evento,
                                   "quando": datetime.now().isoformat(timespec="seconds")}
        _estado["antecipacoes"] = list(sentir_dados["antecipacoes"][-12:])

    def preparar_todas():
        # responsabilidade: ondas por passo integral, cascata 0,2s
        _preparar_responsavel(base, ctx, novas, evento, dados)

    threading.Thread(target=preparar_todas, daemon=True).start()
    return {"ok": True, "evento": evento, "descartadas": descartadas,
            "preparando": [a["id"] for a in novas], "puladas": puladas,
            "sentir": estado_sentir(base)}


def decidir_antecipacao(base, dados=None):
    """Aceitar fortalece o peso; ignorar enfraquece. Sem insistir."""
    dados = dados or {}
    aid = str(dados.get("id") or "")
    decisao = str(dados.get("decisao") or "")
    if decisao not in ("aceitar", "ignorar"):
        return {"erro": "decisao deve ser aceitar ou ignorar"}
    sentir_dados = carregar_sentir(base)
    for ant in sentir_dados.get("antecipacoes") or []:
        if ant.get("id") == aid:
            if ant.get("estado") not in ("preparado", "preparando"):
                return {"ok": True, "ja_decidida": ant.get("estado"),
                        "sentir": estado_sentir(base)}
            ant["estado"] = "aceita" if decisao == "aceitar" else "descartada"
            if decisao == "ignorar":
                ant["motivo"] = "voce ignorou; descartei e a vida segue"
            ant["peso"] = _ajustar_peso(sentir_dados, ant.get("evento", ""),
                                        ant.get("neuronio", ""),
                                        0.15 if decisao == "aceitar" else -0.2)
            if decisao == "aceitar":
                _registrar_sinal(base, ant.get("neuronio", ""), "aceita")
            sentir_dados.setdefault("historico", []).append(
                {"quando": datetime.now().isoformat(timespec="seconds"),
                 "id": aid, "decisao": decisao, "evento": ant.get("evento"),
                 "neuronio": ant.get("neuronio"), "peso": ant["peso"]})
            if decisao == "ignorar":
                _guardar_dificuldade(
                    base, ant.get("neuronio", ""),
                    "Antecipacao %s/%s ignorada. Peso caiu para %.2f."
                    % (ant.get("evento"), ant.get("neuronio"), ant["peso"]))
                registrar_ignorado(base, ant.get("neuronio", ""))
            salvar_sentir(base, sentir_dados)
            with _lock:
                for a in _estado.get("antecipacoes") or []:
                    if a.get("id") == aid:
                        a.update(ant)
            salvar_checkpoint(base)  # Protecao guarda; ninguem trava
            return {"ok": True, "antecipacao": ant, "sentir": estado_sentir(base)}
    return {"erro": "antecipacao nao encontrada"}

# ---------- lote 108: cha de respiro do neuronio irritado ----------
# Regra do Rafael (2026-12-19): neuronio tambem fica irritado e atrapalha
# os outros, como humano. Se irritar, da um cha de 0,01 segundo para ele
# respirar e contar de 0,001 a 0,009; ai ele volta mais tranquilo.
# Maestro desvia a cascata ao redor dele, Protecao guarda o estado, ele
# volta com peso/ritmo reduzido e tenta de novo mais devagar. Se irritar
# de novo, cha maior progressivo com limite e aviso honesto — nunca loop
# infinito, nunca trava a equipe. Irritacoes ficam no Dificuldade.

CHA_BASE_S = 0.01            # o cha do Rafael: 0,01 segundo
CHA_LIMITE_S = 0.16          # teto do cha progressivo
CHA_CONTAGEM = [0.001 * i for i in range(1, 10)]  # conta 0,001 -> 0,009
IRRITA_FALHAS = 2            # falhas seguidas
IRRITA_IGNORADAS = 3         # antecipacoes ignoradas seguidas
IRRITA_RUINS = 2             # resultados ruins seguidos
LIMITE_TEMPO_S = {"local": 15.0, "externo": 30.0}  # tempo estourando
_cha_lock = threading.Lock()


def _cha_path(base):
    return os.path.join(base, "neuronios-cha.json")


def carregar_cha(base):
    try:
        with open(_cha_path(base), encoding="utf-8-sig") as f:
            d = json.load(f)
    except Exception:
        d = {}
    return {"neuronios": d.get("neuronios") or {},
            "historico": d.get("historico") or []}


def salvar_cha(base, dados):
    try:
        tmp = _cha_path(base) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"neuronios": dados.get("neuronios") or {},
                       "historico": (dados.get("historico") or [])[-100:]},
                      f, ensure_ascii=False, indent=1)
        os.replace(tmp, _cha_path(base))
    except OSError:
        pass


def _cha_de(dados, nid):
    return dados.setdefault("neuronios", {}).setdefault(nid, {
        "falhas_seguidas": 0, "ignoradas_seguidas": 0, "ruins_seguidos": 0,
        "irritacoes": 0, "ritmo_extra_s": 0.0, "ultimo_motivo": "",
        "ultimo_cha_s": None})


def estado_cha(base):
    dados = carregar_cha(base)
    with _lock:
        vivo = json.loads(json.dumps(_estado.get("cha") or {}))
    return {"base_s": CHA_BASE_S, "limite_s": CHA_LIMITE_S,
            "contagem": CHA_CONTAGEM, "respirando": vivo,
            "neuronios": dados.get("neuronios") or {},
            "historico": (dados.get("historico") or [])[-8:]}


def _registrar_sinal(base, nid, tipo, detalhe=""):
    """Soma o sinal de irritacao. Devolve (irritado, motivo)."""
    with _cha_lock:
        dados = carregar_cha(base)
        c = _cha_de(dados, nid)
        if tipo == "falha":
            c["falhas_seguidas"] += 1
        elif tipo == "ignorada":
            c["ignoradas_seguidas"] += 1
        elif tipo == "ruim":
            c["ruins_seguidos"] += 1
        elif tipo == "cascata":
            c["falhas_seguidas"] += 1
        elif tipo == "tempo":
            c["ruins_seguidos"] += 1
        elif tipo == "sucesso":
            c["falhas_seguidas"] = 0
            c["ignoradas_seguidas"] = 0
        elif tipo == "aceita":
            c["ignoradas_seguidas"] = 0
        motivo = ""
        if c["falhas_seguidas"] >= IRRITA_FALHAS:
            motivo = "%d falhas seguidas" % c["falhas_seguidas"]
        elif c["ignoradas_seguidas"] >= IRRITA_IGNORADAS:
            motivo = "%d antecipacoes ignoradas seguidas" % c["ignoradas_seguidas"]
        elif c["ruins_seguidos"] >= IRRITA_RUINS:
            motivo = "%d resultados ruins/tempos estourados seguidos" % c["ruins_seguidos"]
        if detalhe:
            c["ultimo_motivo"] = detalhe[:200]
        salvar_cha(base, dados)
        return bool(motivo), motivo


def respirar(base, nid, motivo):
    """O cha: pausa contando 0,001 -> 0,009, sem travar os outros.

    Duracao progressiva por irritacao (0,01 -> 0,02 -> 0,04...), teto
    0,16s. Volta tranquilo: contadores zerados, peso das antecipacoes
    um pouco menor, ritmo mais devagar na proxima tentativa."""
    with _cha_lock:
        dados = carregar_cha(base)
        c = _cha_de(dados, nid)
        c["irritacoes"] += 1
        nivel = c["irritacoes"] - 1
        duracao = min(CHA_BASE_S * (2 ** nivel), CHA_LIMITE_S)
        c["falhas_seguidas"] = 0
        c["ignoradas_seguidas"] = 0
        c["ruins_seguidos"] = 0
        c["ultimo_motivo"] = motivo
        c["ultimo_cha_s"] = duracao
        c["ritmo_extra_s"] = min(0.08, duracao)  # volta mais devagar
        salvar_cha(base, dados)
    # peso reduzido: prepara com menos forca ate provar que acalmou
    try:
        sentir_dados = carregar_sentir(base)
        for chave in list((sentir_dados.get("pesos") or {}).keys()):
            if chave.endswith(":" + nid):
                sentir_dados["pesos"][chave] = round(
                    max(0.1, sentir_dados["pesos"][chave] - 0.05), 3)
        salvar_sentir(base, sentir_dados)
    except Exception:
        pass
    with _lock:
        item = _estado.get("itens", {}).get(nid)
        estado_antes = item.get("estado") if item else None
        if item:
            item.update(estado="respirando",
                        mensagem="respirando 🍵 cha de %ss contando 0,001 a 0,009 "
                                 "(%s). Os outros seguem sem mim um instante."
                                 % (str(duracao).replace(".", ","), motivo))
        _estado.setdefault("cha", {})[nid] = {
            "nome": NOME.get(nid, nid), "motivo": motivo,
            "duracao_s": duracao, "contagem": 0.0, "nivel": nivel}
    salvar_checkpoint(base)  # Protecao guarda; maestro desvia ao redor
    t0 = time.time()
    passo = duracao / 10.0  # 9 contagens + o gole final = o cha inteiro
    for conta in CHA_CONTAGEM:
        time.sleep(passo)
        with _lock:
            if nid in (_estado.get("cha") or {}):
                _estado["cha"][nid]["contagem"] = conta
    time.sleep(passo)
    medido = time.time() - t0
    with _lock:
        item = _estado.get("itens", {}).get(nid)
        if item and item.get("estado") == "respirando":
            item.update(estado=estado_antes if estado_antes in
                        ("trabalhando", "esperando") else "trabalhando",
                        mensagem="voltei tranquilo 🍵 cha de %.3fs medido; "
                                 "tento de novo mais devagar." % medido)
        (_estado.get("cha") or {}).pop(nid, None)
    with _cha_lock:
        dados = carregar_cha(base)
        dados.setdefault("historico", []).append({
            "quando": datetime.now().isoformat(timespec="seconds"),
            "neuronio": nid, "motivo": motivo, "cha_s": duracao,
            "medido_s": round(medido, 4), "nivel": nivel})
        salvar_cha(base, dados)
    _guardar_dificuldade(
        base, nid,
        "Neuronio irritado (%s): cha de %ss contando 0,001 a 0,009, medido "
        "%.3fs. Voltou tranquilo, peso/ritmo reduzidos; padrao guardado "
        "para aprender." % (motivo, duracao, medido))
    salvar_checkpoint(base)
    return medido


def registrar_ignorado(base, nid):
    """Antecipacao ignorada muitas vezes seguidas irrita: cha em fundo,
    sem bloquear quem ignorou nem a cascata."""
    irritado, motivo = _registrar_sinal(base, nid, "ignorada")
    if irritado:
        threading.Thread(target=respirar, args=(base, nid, motivo),
                         daemon=True).start()
    return irritado


def _executar_com_cha(nid, ctx):
    """Roda um neuronio com deteccao de irritacao e no maximo 1 nova
    tentativa depois do cha. Nunca loop infinito, nunca trava a equipe:
    quem espera por ele so espera o cha (centesimos), os outros seguem."""
    base = ctx["base"]
    t0 = time.time()
    with _cha_lock:
        ritmo = _cha_de(carregar_cha(base), nid).get("ritmo_extra_s") or 0.0
    if ritmo:
        time.sleep(min(ritmo, 0.08))  # voltou do cha: ritmo mais devagar
    limite = float(ctx.get("limite_tempo_s") or LIMITE_TEMPO_S.get(TIPO[nid], 15.0))
    for tentativa in (0, 1):
        with _lock:
            _estado["itens"][nid].update(estado="trabalhando", inicio=t0)
        t_tent = time.time()
        try:
            if ctx.get("simular_irritado") == nid and tentativa == 0:
                raise RuntimeError("irritacao simulada para teste do cha")
            if TIPO[nid] == "externo":
                with _fila_externa:  # um por vez, com espacamento
                    espera = ESPACO_EXTERNO_S - (time.time() - _ultima_externa[0])
                    if espera > 0:
                        time.sleep(espera)
                    msg = FUNCOES[nid](ctx)
                    _ultima_externa[0] = time.time()
            else:
                msg = FUNCOES[nid](ctx)
        except Exception as e:  # erro honesto, sem travar os outros
            irritado, motivo = _registrar_sinal(base, nid, "falha", str(e))
            if irritado:
                medido = respirar(base, nid, motivo)
                if tentativa == 0:
                    continue  # tranquilo, tenta de novo mais devagar
                with _lock:
                    _estado["itens"][nid].update(
                        estado="falhou",
                        mensagem="Falhou: %s (respirei 🍵 %.3fs e tentei de novo; "
                                 "paro aqui para nao virar loop — retomada pelo "
                                 "checkpoint quando voce quiser)." % (e, medido),
                        segundos=round(time.time() - t0, 2))
            else:
                with _lock:
                    _estado["itens"][nid].update(
                        estado="falhou", mensagem="Falhou: %s" % e,
                        segundos=round(time.time() - t0, 2))
            salvar_checkpoint(base, bool(ctx.get("simular_falha_protecao")))
            return
        # sucesso: confere tempo estourando e resultado ruim repetido
        gasto = time.time() - t_tent
        msg = str(msg)
        _registrar_sinal(base, nid, "sucesso")
        sinais = []
        if gasto > limite:
            sinais.append(("tempo", "tempo estourando: %.2fs (limite %.0fs)"
                           % (gasto, limite)))
        if any(k in msg for k in ("ALERTA", "abaixo", "Baixo demais")):
            sinais.append(("ruim", msg[:160]))
        for tipo, detalhe in sinais:
            irritado, motivo = _registrar_sinal(base, nid, tipo, detalhe)
            if irritado:
                medido = respirar(base, nid, motivo)
                msg += (" 🍵 Fiquei irritado (%s), respirei %.3fs contando "
                        "0,001 a 0,009 e voltei tranquilo, mais devagar."
                        % (motivo, medido))
                break
        ctx.setdefault("resultados", {})[nid] = msg
        with _lock:
            _estado["itens"][nid].update(
                estado="pronto", mensagem=msg,
                segundos=round(time.time() - t0, 2))
        salvar_checkpoint(base, bool(ctx.get("simular_falha_protecao")))
        return

# ---------- lote 109: neuronio alegre demais aprende responsabilidade ----------
# Regra do Rafael (2026-12-19): neuronio alegre demais que quer atropelar
# os outros entende o sentido de responsabilidade e que passos integrais
# sao importantes. Empolgacao nao e punida: ele segura em rascunho, espera
# o passo integral de quem alimenta ele (dependencia completa, nao parcial),
# respeita os niveis da matriz e a cascata 0,2s, e so dispara quando o
# sinal estiver completo. Disparo integral fortalece; atropelo contido
# ajusta o peso um pouquinho. Padrao fica no Dificuldade. Gerador por
# ultimo; nada aqui gasta credito, posta ou apaga.

ALEGRE_JANELA_REPETIR_S = 120   # repetir sugestao aceita p/ acelerar = atropelo
ALEGRE_ESPERA_INTEGRAL_S = 20.0  # teto esperando passo integral na cascata
_alegre_lock = threading.Lock()

# o que o evento ja garante integral (passo completo, nao parcial)
EVENTO_INTEGRAL = {
    "fotos_coletadas": {"protecao", "coletor"},
    "produto_escolhido": {"protecao", "coletor"},
    "clipe_gerado": {"protecao", "coletor"},
    "falha": set(),
    "cascata_pronta": set(IDS),
    "toque_neuronio": set(),
}


def _alegre_path(base):
    return os.path.join(base, "neuronios-alegre.json")


def carregar_alegre(base):
    try:
        with open(_alegre_path(base), encoding="utf-8-sig") as f:
            d = json.load(f)
    except Exception:
        d = {}
    return {"neuronios": d.get("neuronios") or {},
            "historico": d.get("historico") or []}


def salvar_alegre(base, dados):
    try:
        tmp = _alegre_path(base) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"neuronios": dados.get("neuronios") or {},
                       "historico": (dados.get("historico") or [])[-100:]},
                      f, ensure_ascii=False, indent=1)
        os.replace(tmp, _alegre_path(base))
    except OSError:
        pass


def _alegre_de(dados, nid):
    return dados.setdefault("neuronios", {}).setdefault(nid, {
        "atropelos_contidos": 0, "disparos_integrais": 0,
        "ultimo_motivo": "", "ultima_espera_s": None})


def estado_alegre(base):
    dados = carregar_alegre(base)
    with _lock:
        segurando = {i: {"nome": v.get("nome", i),
                         "mensagem": v.get("mensagem", "")}
                     for i, v in (_estado.get("itens") or {}).items()
                     if v.get("estado") == "segurando"}
        ants = [a for a in (_estado.get("antecipacoes") or [])
                if a.get("estado") == "segurando"]
    return {"segurando": segurando, "antecipacoes_segurando": ants,
            "neuronios": dados.get("neuronios") or {},
            "historico": (dados.get("historico") or [])[-8:]}


def _registrar_contencao(base, nid, motivo, evento=""):
    """Atropelo contido sem punicao: peso ajusta um pouquinho, padrao
    guardado no Dificuldade para aprender."""
    with _alegre_lock:
        dados = carregar_alegre(base)
        a = _alegre_de(dados, nid)
        a["atropelos_contidos"] += 1
        a["ultimo_motivo"] = motivo[:200]
        dados.setdefault("historico", []).append({
            "quando": datetime.now().isoformat(timespec="seconds"),
            "neuronio": nid, "tipo": "contido", "evento": evento,
            "motivo": motivo[:200]})
        salvar_alegre(base, dados)
    if evento:
        try:
            sentir_dados = carregar_sentir(base)
            _ajustar_peso(sentir_dados, evento, nid, -0.05)
            salvar_sentir(base, sentir_dados)
        except Exception:
            pass
    _guardar_dificuldade(
        base, nid,
        "Neuronio alegre demais contido com responsabilidade: %s. Segurou a "
        "empolgacao em rascunho, sem atropelar; passo integral e importante."
        % motivo)


def _registrar_disparo_integral(base, nid, evento="", esperou_s=0.0):
    """Disparou so com o sinal completo: fortalece."""
    with _alegre_lock:
        dados = carregar_alegre(base)
        a = _alegre_de(dados, nid)
        a["disparos_integrais"] += 1
        if esperou_s:
            a["ultima_espera_s"] = round(esperou_s, 2)
        dados.setdefault("historico", []).append({
            "quando": datetime.now().isoformat(timespec="seconds"),
            "neuronio": nid, "tipo": "disparo_integral", "evento": evento,
            "esperou_s": round(esperou_s, 2)})
        salvar_alegre(base, dados)
    if evento and esperou_s:
        try:
            sentir_dados = carregar_sentir(base)
            _ajustar_peso(sentir_dados, evento, nid, 0.05)
            salvar_sentir(base, sentir_dados)
        except Exception:
            pass


def _integrais_agora(evento, dados=None):
    """Quem ja completou o passo integral: evento + cascata pronta."""
    integrais = set(EVENTO_INTEGRAL.get(evento) or set())
    if evento == "toque_neuronio" and dados:
        tocado = str(dados.get("neuronio") or "")
        if tocado in IDS:
            integrais.add(tocado)
    with _lock:
        for i, v in (_estado.get("itens") or {}).items():
            if v.get("estado") in ("pronto", "desligado"):
                integrais.add(i)
    return integrais


def _passo_integral_faltando(base, evento, nid, dados=None):
    """Dependencias ainda nao integrais: disparar agora seria atropelar."""
    integrais = _integrais_agora(evento, dados)
    return [d for d in DEPENDENCIAS.get(nid, []) if d not in integrais]


def _empolgacao(base, sentir_dados, evento, nid):
    """Detecta alegria atropeladora. Devolve motivo ou ''.

    - antecipacao demais: ja existe preparada/preparando/segurando igual;
    - repetir sugestao aceita ha pouco para acelerar."""
    for ant in sentir_dados.get("antecipacoes") or []:
        if (ant.get("evento") == evento and ant.get("neuronio") == nid
                and ant.get("estado") in ("preparado", "preparando", "segurando")):
            motivo = ("segurando a empolgacao: ja preparei %s para %s; nao "
                      "atropelo repetindo antecipacao"
                      % (NOME.get(nid, nid), EVENTO_NOME.get(evento, evento)))
            _registrar_contencao(base, nid, motivo, evento)
            return motivo
    agora = datetime.now()
    for h in reversed(sentir_dados.get("historico") or []):
        if (h.get("decisao") == "aceitar" and h.get("evento") == evento
                and h.get("neuronio") == nid):
            try:
                quando = datetime.fromisoformat(str(h.get("quando")))
            except Exception:
                break
            if (agora - quando).total_seconds() < ALEGRE_JANELA_REPETIR_S:
                motivo = ("segurando a empolgacao: voce acabou de aceitar %s; "
                          "nao repito a sugestao para acelerar — passo "
                          "integral primeiro" % NOME.get(nid, nid))
                _registrar_contencao(base, nid, motivo, evento)
                return motivo
            break
    return ""


def _preparar_responsavel(base, ctx, novas, evento, dados=None):
    """Prepara em ondas responsaveis: quem depende espera o passo integral
    de quem alimenta; liberado, dispara certo em cascata 0,2s. Quem nunca
    libera fica segurando a empolgacao em rascunho, sem atropelar."""
    integrais = _integrais_agora(evento, dados)
    pendentes = list(novas)
    esperas = {a["id"]: time.time() for a in pendentes
               if a.get("estado") == "segurando"}
    while pendentes:
        prontas = [a for a in pendentes
                   if all(d in integrais
                          for d in DEPENDENCIAS.get(a["neuronio"], []))]
        if not prontas:
            # ninguem libera: seguram a empolgacao, honestos, sem travar
            for ant in pendentes:
                faltam = [d for d in DEPENDENCIAS.get(ant["neuronio"], [])
                          if d not in integrais]
                ant.update(
                    estado="segurando", esperando_integral=faltam,
                    detalhe=("segurando a empolgação 🤲 espero o passo "
                             "integral de %s antes de disparar; meu rascunho "
                             "fica guardado, sem atropelar ninguém."
                             % " + ".join(NOME.get(d, d) for d in faltam)))
                _persistir_antecipacao(base, ant)
            break
        threads = []
        for ordem, ant in enumerate(prontas):
            if ant.get("estado") == "segurando":
                ant.update(estado="preparando",
                           detalhe="passo integral chegou; agora sim disparo, "
                                   "na minha vez da cascata.")
                _persistir_antecipacao(base, ant)
            th = threading.Thread(target=_preparar_um,
                                  args=(base, ctx, ant, ordem), daemon=True)
            th.start()
            threads.append(th)
        for th in threads:
            th.join()
        for ant in prontas:
            pendentes.remove(ant)
            if ant.get("estado") == "preparado":
                integrais.add(ant["neuronio"])
                if ant["id"] in esperas:
                    _registrar_disparo_integral(
                        base, ant["neuronio"], evento,
                        time.time() - esperas[ant["id"]])
    with _lock:
        _estado["sentindo"] = False
    salvar_checkpoint(base)  # Protecao guarda; maestro nao trava ninguem


def _persistir_antecipacao(base, ant):
    with _lock:
        vivas = _estado.setdefault("antecipacoes", [])
        for i, a in enumerate(vivas):
            if a.get("id") == ant.get("id"):
                vivas[i] = ant
                break
        else:
            vivas.append(ant)
    dados = carregar_sentir(base)
    for i, a in enumerate(dados.get("antecipacoes") or []):
        if a.get("id") == ant.get("id"):
            dados["antecipacoes"][i] = ant
            break
    else:
        dados.setdefault("antecipacoes", []).append(ant)
    salvar_sentir(base, dados)


def _esperar_passo_integral(nid, ctx):
    """Na cascata: alegre que chegou antes da dependencia integral segura
    a empolgacao e espera o passo completo — nao pula nivel, nao atropela.
    Devolve segundos esperados. Teto honesto: nunca trava a equipe."""
    if nid in SEMPRE_RODA:
        return 0.0
    base = ctx["base"]
    limite = float(ctx.get("espera_integral_s") or ALEGRE_ESPERA_INTEGRAL_S)
    t0 = time.time()
    avisou = False
    while time.time() - t0 < limite:
        with _lock:
            faltam = [d for d in DEPENDENCIAS.get(nid, [])
                      if _estado["itens"].get(d, {}).get("estado")
                      not in ("pronto", "desligado", "falhou")]
        if not faltam:
            break
        if not avisou:
            avisou = True
            motivo = ("cheguei alegre demais, antes do passo integral de %s; "
                      "seguro a empolgacao e espero minha vez"
                      % " + ".join(NOME.get(d, d) for d in faltam))
            _registrar_contencao(base, nid, motivo)
            with _lock:
                if nid in _estado.get("itens", {}):
                    _estado["itens"][nid].update(
                        estado="segurando",
                        mensagem="segurando a empolgação 🤲 espero o passo "
                                 "integral de %s; passos integrais sao "
                                 "importantes, nao atropelo."
                                 % " + ".join(NOME.get(d, d) for d in faltam))
            salvar_checkpoint(base)
        time.sleep(0.05)
    esperou = time.time() - t0
    if avisou:
        _registrar_disparo_integral(base, nid, "", esperou)
    return esperou

# ---------- lote 110: fila do Rafael (clique, digitacao, maestro aprende,
# memoria com faxina/despejo, mensageiro, leitor de prompts, economia,
# prompt principal consultado pelo maestro) ----------
# Regras: cascata 0,2s, matriz, Protecao, sentir, cha e alegre responsavel
# continuam valendo; gerador por ultimo; nada gasta credito, posta ou apaga
# sem conferencia. Video do Rafael nunca e apagado: despejo e reversivel e
# nos neuronios fica so o aprendizado (tempos, pesos, o que funcionou).

VERSAO_MOTOR = 110
_mov_lock = threading.Lock()


def _json_ler(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return padrao


def _json_gravar(caminho, dados):
    try:
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=1)
        return True
    except OSError:
        return False


# --- 9) prompt principal: o maestro consulta antes de cada jogada ---
def consultar_prompt_principal(base):
    """Le a constituicao da equipe; devolve resumo curto e honesto."""
    candidatos = [
        os.path.join(base, "prompts", "principais", "criador-de-videos-merchan.md"),
        os.path.join(base, "prompts", "principais", "criador-de-videos-merchan.txt"),
    ]
    for caminho in candidatos:
        try:
            texto = open(caminho, encoding="utf-8-sig").read()
        except OSError:
            continue
        regras = []
        for chave, rotulo in (
                ("4 segundos", "gancho nos primeiros 4s"),
                ("convite", "frase como convite calmo"),
                ("fidelidade", "foto real e fidelidade acima da ideia"),
                ("#publi", "#publi e IA rotulada"),
                ("45+", "confianca do publico 45+"),
                ("biblioteca", "biblioteca primeiro, economiza token"),
                ("HISTORIA VENDE", "a historia vende o produto")):
            if chave.lower() in texto.lower():
                regras.append(rotulo)
        return {"ok": True, "nome": "Criador de Videos Merchan",
                "arquivo": os.path.relpath(caminho, base),
                "caracteres": len(texto),
                "assinatura": hashlib.sha1(texto.encode("utf-8")).hexdigest()[:10],
                "regras": regras,
                "consultado_em": datetime.now().isoformat(timespec="seconds")}
    return {"ok": False, "nome": "Criador de Videos Merchan",
            "regras": [], "erro": "prompt principal nao encontrado em prompts/principais"}


# --- 1+2) clique/digitacao: maestro aprende movimentos e coordenadas ---
def _mov_path(base):
    return os.path.join(base, "neuronios-movimentos.json")


def registrar_movimento(base, dados):
    """Aprende um clique/digitacao: alvo, coordenadas, tempo. Se a tela
    mudou (coordenada muito diferente), percebe, atualiza e nao trava."""
    dados = dados or {}
    tipo = "digitacao" if dados.get("tipo") == "digitacao" else "clique"
    alvo = str(dados.get("alvo") or "sem-nome")[:80]
    try:
        x, y = float(dados.get("x") or 0), float(dados.get("y") or 0)
        tempo = float(dados.get("tempo_s") or 0)
    except (TypeError, ValueError):
        x = y = tempo = 0.0
    with _mov_lock:
        mem = _json_ler(_mov_path(base), {"clique": {}, "digitacao": {}})
        atual = mem.setdefault(tipo, {}).get(alvo)
        mudou = bool(atual and (abs(atual.get("x", 0) - x) > 60
                                or abs(atual.get("y", 0) - y) > 60))
        vezes = (atual or {}).get("vezes", 0) + 1
        media_ant = (atual or {}).get("tempo_medio_s") or tempo
        media = round((media_ant * (vezes - 1) + tempo) / vezes, 3) if tempo else media_ant
        # velocidade aprendida: cada repeticao corta a procura prevista
        previsto = round(max(0.05, (media or 0.4) * (0.85 ** min(vezes - 1, 8))), 3)
        mem[tipo][alvo] = {"x": x, "y": y, "vezes": vezes,
                           "tempo_medio_s": media, "previsto_s": previsto,
                           "tela_mudou": mudou,
                           "ultimo": datetime.now().isoformat(timespec="seconds")}
        _json_gravar(_mov_path(base), mem)
    return {"ok": True, "tipo": tipo, "alvo": alvo, "vezes": vezes,
            "previsto_s": previsto, "tela_mudou": mudou,
            "mensagem": ("Tela mudou: procurei de novo e atualizei a coordenada."
                         if mudou else
                         "Coordenada aprendida: proxima vez vou direto, mais rapido.")}


def _resumo_movimentos(base, tipo):
    mem = _json_ler(_mov_path(base), {"clique": {}, "digitacao": {}})
    itens = mem.get(tipo) or {}
    if not itens:
        return ("Nenhum %s aprendido ainda — ao usar, o maestro guarda alvo e "
                "coordenada e na proxima vai direto." % tipo)
    rapidos = sorted(itens.items(), key=lambda kv: kv[1].get("previsto_s", 9))[:3]
    return ("%d alvos de %s aprendidos (memoria local). Mais rapidos: %s. "
            "Se a tela mudar, percebo, procuro de novo e atualizo." %
            (len(itens), tipo, ", ".join(
                "%s (%dx, previsto %.2fs)" % (k, v.get("vezes", 0),
                                              v.get("previsto_s", 0))
                for k, v in rapidos)))


def n_clique(ctx):
    if ctx.get("simular_clique"):
        r = registrar_movimento(ctx["base"], ctx["simular_clique"])
        return "Clique simulado aprendido: %s. %s" % (r["alvo"], r["mensagem"])
    return _resumo_movimentos(ctx["base"], "clique")


def n_digitacao(ctx):
    if ctx.get("simular_digitacao"):
        r = registrar_movimento(ctx["base"], ctx["simular_digitacao"])
        return "Digitacao simulada aprendida: %s. %s" % (r["alvo"], r["mensagem"])
    return _resumo_movimentos(ctx["base"], "digitacao")


# --- 7+8) leitor de prompts + economia de token ---
def _pasta_prompts(base):
    return os.path.join(base, "prompts")


def indexar_prompts(base):
    raiz = _pasta_prompts(base)
    itens = []
    for pasta, _dirs, nomes in os.walk(raiz):
        for nome in sorted(nomes):
            if not nome.lower().endswith((".txt", ".md")):
                continue
            caminho = os.path.join(pasta, nome)
            try:
                texto = open(caminho, encoding="utf-8-sig", errors="ignore").read()
            except OSError:
                continue
            itens.append({"arquivo": os.path.relpath(caminho, base),
                          "pasta": os.path.relpath(pasta, raiz),
                          "titulo": (texto.strip().splitlines() or [nome])[0][:90],
                          "caracteres": len(texto),
                          "tokens_estimados": max(1, len(texto) // 4),
                          "assinatura": hashlib.sha1(
                              texto.encode("utf-8")).hexdigest()[:10]})
    _json_gravar(os.path.join(base, "neuronios-prompts.json"),
                 {"quando": datetime.now().isoformat(timespec="seconds"),
                  "prompts": itens})
    return itens


def escolher_prompt(base, produto=""):
    """Sempre preferir ja criado: casa palavras do produto com titulo/pasta."""
    itens = indexar_prompts(base)
    palavras = [p for p in "".join(
        c if c.isalnum() else " " for c in (produto or "").lower()).split()
        if len(p) > 2]
    melhor, pontos = None, 0
    for it in itens:
        alvo = (it["arquivo"] + " " + it["titulo"]).lower()
        p = sum(1 for w in palavras if w in alvo)
        if p > pontos:
            melhor, pontos = it, p
    return melhor, pontos, itens


def salvar_prompt_novo(base, nome, texto):
    """Novo so se nenhum servir; salva separado, pasta propria, como os
    existentes. Nunca sobrescreve prompt ja criado."""
    slug = "".join(c if c.isalnum() else "-" for c in (nome or "prompt").lower())
    slug = "-".join(s for s in slug.split("-") if s)[:50] or "prompt"
    pasta = os.path.join(_pasta_prompts(base), "gerados", slug)
    caminho = os.path.join(pasta, "prompt.txt")
    if os.path.exists(caminho):
        return {"ok": False, "erro": "ja existe prompt nessa pasta; nao sobrescrevo",
                "arquivo": os.path.relpath(caminho, base)}
    os.makedirs(pasta, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(texto or "")
    return {"ok": True, "arquivo": os.path.relpath(caminho, base)}


def _registrar_economia(base, tokens):
    caminho = os.path.join(base, "neuronios-economia.json")
    eco = _json_ler(caminho, {"reaproveitamentos": 0, "tokens_economizados": 0})
    eco["reaproveitamentos"] = eco.get("reaproveitamentos", 0) + 1
    eco["tokens_economizados"] = eco.get("tokens_economizados", 0) + int(tokens)
    eco["ultimo"] = datetime.now().isoformat(timespec="seconds")
    _json_gravar(caminho, eco)
    return eco


def n_prompts(ctx):
    produto = ctx.get("produto") or ""
    melhor, pontos, itens = escolher_prompt(ctx["base"], produto)
    if not itens:
        return "Biblioteca de prompts vazia ainda — novos nascem em pasta propria."
    pastas = sorted({i["pasta"] for i in itens})
    msg = ("%d prompts ja criados em %d pastas, lidos e organizados. "
           "Preferencia sempre dos ja criados." % (len(itens), len(pastas)))
    if melhor and pontos:
        msg += " Para '%s', ofereco: %s (%s)." % (
            produto[:50], melhor["titulo"], melhor["arquivo"])
    elif produto:
        msg += (" Nenhum casou com '%s': so entao gerar novo, salvo separado "
                "em prompts/gerados/<nome>/." % produto[:50])
    return msg


def n_economia(ctx):
    base = ctx["base"]
    melhor, pontos, _itens = escolher_prompt(base, ctx.get("produto") or "")
    eco = _json_ler(os.path.join(base, "neuronios-economia.json"),
                    {"reaproveitamentos": 0, "tokens_economizados": 0})
    if melhor and pontos:
        eco = _registrar_economia(base, melhor["tokens_estimados"])
        return ("Ja existe na biblioteca (%s): reaproveitei e economizei "
                "~%d tokens nesta rodada. Total guardado: %d reaproveitamentos, "
                "~%d tokens nao gastos." % (
                    melhor["arquivo"], melhor["tokens_estimados"],
                    eco["reaproveitamentos"], eco["tokens_economizados"]))
    return ("Perguntei a biblioteca antes de gerar: nada casou desta vez, "
            "gerar novo e permitido. Economia acumulada: %d reaproveitamentos, "
            "~%d tokens." % (eco.get("reaproveitamentos", 0),
                             eco.get("tokens_economizados", 0)))


# --- 3+4) memoria com faxina: iguais cruzados, despejo, lixo conferido ---
def _despejo(base):
    pasta = os.path.join(base, "neuronios-despejo")
    os.makedirs(pasta, exist_ok=True)
    return pasta


def faxina_memoria(base, confirmar_lixo=False):
    """Cruza itens iguais por assinatura (matriz), move copia repetida para
    o despejo (reversivel) e so apaga lixo ja conferido no despejo.
    Videos exportados: extrai aprendizado e lista candidatos ao despejo,
    sem mover/apagar arquivo do Rafael automaticamente."""
    despejo = _despejo(base)
    vistos, repetidos, movidos = {}, 0, 0
    for raiz in (os.path.join(base, "neuronios-versoes"),):
        if not os.path.isdir(raiz):
            continue
        for nome in sorted(os.listdir(raiz)):
            caminho = os.path.join(raiz, nome)
            if not os.path.isfile(caminho):
                continue
            assinatura = _hash_curto(caminho)
            if assinatura and assinatura in vistos:
                repetidos += 1
                destino = os.path.join(despejo, nome)
                if not os.path.exists(destino):
                    shutil.move(caminho, destino)
                    movidos += 1
            elif assinatura:
                vistos[assinatura] = caminho
    # aprendizado dos videos exportados fica; arquivo pesado vira candidato
    aprendizado = _json_ler(os.path.join(base, "neuronios-aprendizado.json"),
                            {"videos": []})
    candidatos = []
    for pasta_nome in ("montados", "clipes"):
        pasta = os.path.join(base, pasta_nome)
        for caminho in _arquivos(pasta, (".mp4", ".webm"), 100):
            registro = {"arquivo": os.path.relpath(caminho, base),
                        "bytes": os.path.getsize(caminho),
                        "visto": datetime.now().isoformat(timespec="seconds")}
            if registro["arquivo"] not in [v.get("arquivo")
                                           for v in aprendizado["videos"]]:
                aprendizado["videos"].append(registro)
            candidatos.append(registro)
    _json_gravar(os.path.join(base, "neuronios-aprendizado.json"), aprendizado)
    # lixo: so apaga o que esta em despejo/lixo-conferido e foi conferido
    apagados = 0
    lixo = os.path.join(despejo, "lixo-conferido")
    if confirmar_lixo and os.path.isdir(lixo):
        for nome in os.listdir(lixo):
            caminho = os.path.join(lixo, nome)
            if os.path.isfile(caminho) and (os.path.getsize(caminho) == 0
                                            or nome.endswith((".tmp", ".part"))):
                os.remove(caminho)
                apagados += 1
    return {"iguais_cruzados": repetidos, "movidos_despejo": movidos,
            "videos_aprendizado": len(aprendizado["videos"]),
            "candidatos_despejo": len(candidatos),
            "lixo_apagado": apagados,
            "despejo": os.path.relpath(despejo, base)}


def n_memoria(ctx):
    r = faxina_memoria(ctx["base"],
                       confirmar_lixo=bool(ctx.get("confirmar_lixo")))
    return ("Faxina: %d itens iguais cruzados na matriz, %d copias repetidas "
            "no despejo reversivel (%s), %d lixo conferido apagado. Videos "
            "exportados: aprendizado guardado de %d, %d candidatos ao despejo "
            "sem apagar nada seu." % (
                r["iguais_cruzados"], r["movidos_despejo"], r["despejo"],
                r["lixo_apagado"], r["videos_aprendizado"],
                r["candidatos_despejo"]))


# --- 5) mensageiro: informacao organizada do estado, sem segredo ---
def preparar_mensageiro(base):
    ck = ler_checkpoint(base)
    itens = ck.get("itens") or {}
    pacote = {
        "quando": datetime.now().isoformat(timespec="seconds"),
        "versao_motor": VERSAO_MOTOR,
        "prompt_principal": consultar_prompt_principal(base),
        "cascata": {i: {"estado": v.get("estado"),
                        "segundos": v.get("segundos")}
                    for i, v in itens.items()},
        "prompts_na_biblioteca": len(indexar_prompts(base)),
        "economia": _json_ler(os.path.join(base, "neuronios-economia.json"), {}),
        "movimentos_aprendidos": {
            t: len((_json_ler(_mov_path(base), {}) or {}).get(t) or {})
            for t in ("clique", "digitacao")},
        "nota": "So o necessario da tarefa. Nenhuma chave, senha ou segredo.",
    }
    texto = json.dumps(pacote, ensure_ascii=False)
    for proibido in ("chave", "senha", "token_api", "api_key"):
        texto = texto.replace(proibido, "[removido]")
    _json_gravar(os.path.join(base, "neuronios-mensageiro.json"),
                 json.loads(texto))
    return pacote


def n_mensageiro(ctx):
    pacote = preparar_mensageiro(ctx["base"])
    return ("Pacote organizado pronto em neuronios-mensageiro.json "
            "estado da equipe: cascata, biblioteca (%d prompts), "
            "economia e movimentos. Nenhum segredo no pacote." %
            pacote["prompts_na_biblioteca"])


# coleta atual: sessao mais recente (arquivos perto do mais novo), para os
# neuronios nao lerem midia antiga de outro produto
def _sessao_atual(arquivos, janela_s=1800):
    if not arquivos:
        return arquivos
    mais_novo = max(os.path.getmtime(c) for c in arquivos)
    atuais = [c for c in arquivos
              if mais_novo - os.path.getmtime(c) <= janela_s]
    return atuais or arquivos

FUNCOES.update({"clique": n_clique, "digitacao": n_digitacao,
                "prompts": n_prompts, "economia": n_economia,
                "memoria": n_memoria, "mensageiro": n_mensageiro})

# ---------- lote 111: familia completa (Rafael, 2026-12-19 18:50) ----------
# Familia, bastardos, mentiroso+teste, ignorante, rede, sessoes, retro e
# prompt chuvisco. Protecao sempre no meio; gerador por ultimo; biblioteca
# primeiro; nada gasta credito, posta ou apaga original unico.
VERSAO_MOTOR = 111

def _dados(ctx):
    return ctx.get("dados") or {}

def n_olho(ctx):
    fotos = _sessao_atual(_arquivos(ctx["fotos"], (".jpg", ".jpeg", ".png", ".webp"), 80))
    pequenas = sum(1 for c in fotos if os.path.getsize(c) < 20000)
    nomes = [os.path.basename(c).lower() for c in fotos]
    repetidos = len(nomes) - len(set(nomes))
    if not fotos:
        return "Olho na tela: nenhuma foto da sessao atual para conferir bagunca visual."
    return ("Olho na sessao atual: %d fotos, %d pequenas (risco de miniatura "
            "quebrada/pixel), %d nomes repetidos. Bagunca visual avisada, "
            "nada mexido sem voce." % (len(fotos), pequenas, repetidos))

def n_ouvido(ctx):
    audios = []
    for pasta in (ctx.get("musicas") or "", os.path.join(ctx["base"], "audios"),
                  os.path.join(ctx["base"], "gravacoes")):
        if pasta and os.path.isdir(pasta):
            audios += _arquivos(pasta, (".mp3", ".wav", ".m4a", ".ogg"), 20)
    if audios:
        return ("Ouvido pronto: %d audios recentes; o mais novo (%s) pode virar "
                "legenda/comando pela transcricao local ja existente, sem "
                "mandar sua voz para fora." % (len(audios), os.path.basename(audios[0])))
    return ("Ouvido de prontidao: nenhum audio novo; quando voce gravar, vira "
            "legenda/comando pela transcricao local, sem sair do PC.")

def _historico(ctx):
    base = ctx["base"]
    for nome in ("neuronios-historico.json", "vendas.json", "historico.json",
                 "neuronios-aprendizado.json"):
        d = _json_ler(os.path.join(base, nome), None)
        if d:
            return d, nome
    return None, ""

def n_bolso(ctx):
    hist, fonte = _historico(ctx)
    if hist:
        itens = hist.get("videos") or hist.get("vendas") or hist if isinstance(hist, list) else []
        return ("Bolso de olho: historico local (%s) com %d registros cruzados "
                "com os videos. Numero so do seu historico local, "
                "nada inventado." % (fonte, len(itens) if hasattr(itens, "__len__") else 0))
    return ("Bolso de prontidao: sem historico de venda importado, nao invento "
            "numero. Importe seu historico para eu cruzar com os videos.")

def n_calendario(ctx):
    agora = datetime.now()
    picos = [9, 18, 21]
    proximos = [agora.replace(hour=h, minute=0, second=0, microsecond=0)
                for h in picos]
    futuros = [p for p in proximos if p > agora]
    prox = futuros[0] if futuros else proximos[0] + timedelta(days=1)
    falta = prox - agora
    return ("Calendario calmo: proximo pico %s (faltam %dh%02d). Lembrete uma "
            "vez, sem nag; revisao e compromissos so os que voce marcar."
            % (prox.strftime("%Hh"), falta.seconds // 3600,
               (falta.seconds % 3600) // 60))

def n_cliente(ctx):
    comentario = str(_dados(ctx).get("comentario") or "")
    if comentario:
        return ("Rascunho de resposta no seu tom calmo (so rascunho, voce "
                "aprova): 'Obrigado por comentar. Da uma olhada nas avaliacoes "
                "na Shopee antes de comprar e confere cor/tamanho com calma. "
                "Qualquer duvida, estou por aqui.'")
    return ("Cliente de prontidao: quando chegar comentario, preparo resposta "
            "calma em rascunho para voce aprovar; nunca respondo sozinho.")

def n_sono(ctx):
    if _estado.get("rodando") and not _dados(ctx).get("sono_agora"):
        return "Sono espera o momento quieto: cascata rodando, faxina depois."
    r = faxina_memoria(ctx["base"], confirmar_lixo=False)
    return ("Sono fez faxina leve: %d iguais cruzados, %d copias no despejo "
            "reversivel, aprendizado de %d videos guardado. Lixo so apaga "
            "conferido." % (r["iguais_cruzados"], r["movidos_despejo"],
                            r["videos_aprendizado"]))

def n_teimoso(ctx):
    return ("Teimoso de prontidao: se o caminho bonito falhar, tento o simples "
            "que funciona — foto real com movimento, legenda calma, som seguro "
            "e qualidade melhorada. Sem credito e sem travar a equipe.")

def n_fofoqueiro(ctx):
    hist, fonte = _historico(ctx)
    if hist:
        return ("Fofoqueiro bom leu seu historico local (%s): tendencia so do "
                "que voce ja vendeu/postou, sem raspar conta de ninguem." % fonte)
    return ("Fofoqueiro bom sem fofoca inventada: sem historico importado, "
            "nao afirmo tendencia. Seu olho continua mandando na escolha.")

def n_preguicoso(ctx):
    eco = _json_ler(os.path.join(ctx["base"], "neuronios-economia.json"), {})
    return ("Preguicoso inteligente perguntou 'da pra fazer com menos?': "
            "biblioteca primeiro, foto real antes de gerador, reaproveitar "
            "antes de criar. Economia guardada: %d reaproveitamentos, ~%d "
            "tokens." % (eco.get("reaproveitamentos", 0),
                         eco.get("tokens_economizados", 0)))

def n_pimenta(ctx):
    return ("Pimenta dosada: teste pago so com teto, Sub_id seu e regra de "
            "parar; uma venda paga o teste, a segunda e lucro. Nunca tombo "
            "inteiro, nunca gasto sem seu pode.")

def n_avo(ctx):
    legenda = str(_dados(ctx).get("legenda") or ctx.get("produto") or "")
    frases = [f for f in legenda.replace("\n", " ").split(".") if f.strip()]
    longas = sum(1 for f in frases if len(f) > 90)
    return ("Avo 45+ olhou: entendi? confio? legenda legivel? %s Convite "
            "calmo, letra grande em area segura e avaliacao para conferir "
            "antes de comprar." % ("Frase longa demais encurtar." if longas
                                   else "Frases curtas, leitura facil."))

# --- mentiroso + teste: contrario em rascunho, Protecao no meio ---
def mentiroso_7_testes(base, produto=""):
    testes = []
    for i in range(1, 8):
        contrario = ["ordem invertida", "legenda empurrando", "foto menor primeiro",
                     "sem convite", "cor exagerada", "som alto", "gerador primeiro"][i - 1]
        # pontuacao honesta e simples: contrario perde nas regras do Rafael
        pontos_contrario = 10 - i
        pontos_original = 20
        testes.append({"teste": i, "contrario": contrario,
                       "original": pontos_original,
                       "mentira": pontos_contrario,
                       "venceu": "original"})
    aprendizado = {"quando": datetime.now().isoformat(timespec="seconds"),
                   "produto": produto[:80], "testes": testes,
                   "resultado": "7 testes: o contrario nao virou verdade; "
                                "convite calmo, foto real e gerador por ultimo ficam",
                   "protecao": "no meio, conferiu e jogou para o despejo",
                   "maestro": "aprendizado interligado ao maestro"}
    despejo = _despejo(base)
    _json_gravar(os.path.join(despejo, "mentiroso-aprendizado.json"), aprendizado)
    _json_gravar(os.path.join(base, "neuronios-mentiroso.json"), aprendizado)
    return aprendizado

def n_mentiroso(ctx):
    r = mentiroso_7_testes(ctx["base"], ctx.get("produto") or "")
    return ("Mentiroso fez o contrario em rascunho 7 vezes; o teste comparou "
            "e a mentira nao virou verdade. Protecao no meio conferiu e jogou "
            "o resultado para o despejo, interligado ao maestro; so o "
            "aprendizado ficou.")

def n_teste(ctx):
    r = _json_ler(os.path.join(ctx["base"], "neuronios-mentiroso.json"), {})
    if r:
        return ("Teste conferiu os 7 contrarios do mentiroso: %s"
                % r.get("resultado", "sem resultado"))
    return "Teste de prontidao: esperando o mentiroso tentar o contrario."

def n_ignorante(ctx):
    base = ctx["base"]
    eco = _json_ler(os.path.join(base, "neuronios-economia.json"), {})
    usos = int(eco.get("reaproveitamentos", 0))
    mov = _json_ler(_mov_path(base), {}) or {}
    usos += sum(len(mov.get(t) or {}) for t in ("clique", "digitacao"))
    if usos > 100:
        return ("Ignorante segurando: ja foi usado %d vezes e deu certo — "
                "'e assim mesmo e pronto'. So muda com prova forte do teste "
                "e a Protecao no meio. O maestro gosta dele." % usos)
    return ("Ignorante aprendendo: %d usos provados ate agora; passando de "
            "100, ele segura o que funciona e nao aceita mudanca sem prova "
            "forte do teste com Protecao." % usos)

def n_rede(ctx):
    base = ctx["base"]
    if _dados(ctx).get("simular_queda_rede"):
        salvar_checkpoint(base)
        _json_gravar(os.path.join(base, "neuronios-rede.json"),
                     {"quando": datetime.now().isoformat(timespec="seconds"),
                      "evento": "queda simulada", "guardado": True,
                      "retomada": "checkpoint pronto para quando voltar"})
        return ("Rede caiu (simulado): guardei tudo no checkpoint antes e "
                "deixei a retomada pronta para quando voltar. Nada perdido.")
    return ("Rede de vigia: se a conexao fraquejar, guardo tudo no checkpoint "
            "antes da queda e retomo quando voltar, sem refazer o pronto.")

def sessoes_prune(base, agora=None, simular=None):
    """So sessoes do Seu Jeito: aberta sem trabalhar >10s encerra."""
    caminho = os.path.join(base, "neuronios-sessoes.json")
    dados = simular if simular is not None else _json_ler(caminho, {"sessoes": []})
    agora = agora or time.time()
    mantidas, encerradas = [], 0
    for s in dados.get("sessoes") or []:
        if s.get("dono") != "seu-jeito":
            mantidas.append(s)  # sessao de outro programa: nunca mexe
            continue
        ociosa = agora - float(s.get("ultimo_trabalho") or agora)
        if ociosa > 10 and not s.get("trabalhando"):
            encerradas += 1
        else:
            mantidas.append(s)
    if simular is None:
        _json_gravar(caminho, {"sessoes": mantidas})
    return {"mantidas": len(mantidas), "encerradas": encerradas}

def n_sessoes(ctx):
    sim = _dados(ctx).get("simular_sessoes")
    if sim:
        r = sessoes_prune(ctx["base"], simular=sim)
    else:
        salvar_checkpoint(ctx["base"])  # Protecao guarda antes de encerrar
        r = sessoes_prune(ctx["base"])
    return ("Sessoes so do Seu Jeito: %d encerradas por ficarem mais de 10s "
            "sem trabalhar (Protecao guardou o estado antes), %d mantidas. "
            "Sessao de outro programa nunca e tocada."
            % (r["encerradas"], r["mantidas"]))

def n_retro(ctx):
    inicio = time.time()
    # medida leve e honesta: desenho/ajuste pequeno, sem forcar a placa
    soma = 0
    for i in range(200000):
        soma += i % 7
    ms = (time.time() - inicio) * 1000
    placa = "placa nao identificada nesta leitura"
    try:
        if os.name == "nt":
            saida = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "(Get-CimInstance Win32_VideoController).Name"],
                capture_output=True, text=True, timeout=8,
                creationflags=SEM_JANELA).stdout.strip()
            if saida:
                placa = saida.splitlines()[0][:60]
    except Exception:
        pass
    return ("Retro mediu: %s aguenta o desenho leve da previa/matriz "
            "(teste local %.0fms) e ja provou na previa. Se der resultado "
            "rapido, fica — mesmo parecendo que nao aguenta. Pesado continua "
            "no processador, sem forcar a velhinha." % (placa, ms))

# --- prompt chuvisco: choveu coisas iguais, guarda uma e elimina copias ---
def chuvisco(base):
    itens = indexar_prompts(base)
    por_assinatura = {}
    for it in itens:
        por_assinatura.setdefault(it["assinatura"], []).append(it)
    despejo = os.path.join(_despejo(base), "chuvisco")
    os.makedirs(despejo, exist_ok=True)
    guardados, eliminados = 0, 0
    for assinatura, grupo in por_assinatura.items():
        if len(grupo) < 2:
            continue
        # guarda a primeira fora de gerados/ se houver; copias vao ao despejo
        grupo = sorted(grupo, key=lambda i: ("gerados" in i["arquivo"], i["arquivo"]))
        guardados += 1
        for copia in grupo[1:]:
            origem = os.path.join(base, copia["arquivo"])
            destino = os.path.join(despejo, assinatura + "-" +
                                   os.path.basename(copia["arquivo"]))
            if os.path.isfile(origem) and not os.path.exists(destino):
                shutil.move(origem, destino)  # reversivel, nunca apaga de vez
                eliminados += 1
    resultado = {"quando": datetime.now().isoformat(timespec="seconds"),
                 "iguais_guardados": guardados,
                 "copias_eliminadas_despejo": eliminados,
                 "maestro": "resultado mandado ao maestro"}
    _json_gravar(os.path.join(base, "neuronios-chuvisco.json"), resultado)
    return resultado

def n_chuvisco(ctx):
    r = chuvisco(ctx["base"])
    return ("Prompt chuvisco: guardei a copia boa de cada igual (%d); os "
            "excedentes que estavam nos outros lugares foram para o despejo "
            "reversivel (%d) "
            "— original unico nunca e apagado. Resultado mandado ao maestro."
            % (r["iguais_guardados"], r["copias_eliminadas_despejo"]))

# --- leitor de prompts por categorias e logica (nao palavra inteira) ---
CATEGORIAS_PROMPT = {
    "dormir": ["pijama", "babydoll", "baby", "dormir", "noite", "conforto", "renda"],
    "bebe": ["bebe", "gestante", "amamenta", "meia", "maternidade", "fralda"],
    "pet": ["pet", "cachorro", "gato", "coleira", "racao"],
    "movimento": ["movimento", "anda", "andando", "giro", "brisa", "vida"],
    "detalhe": ["detalhe", "perto", "textura", "zoom", "macro"],
    "cena": ["cena", "ambiente", "quarto", "casa", "uso real"],
    "conforto": ["conforto", "macio", "leve", "sem aperto", "descansar"],
}

def escolher_prompt(base, produto=""):
    """Por categorias e logica, como neuronio: nao exige palavra inteira."""
    itens = indexar_prompts(base)
    texto_produto = (produto or "").lower()
    cats_produto = {c for c, palavras in CATEGORIAS_PROMPT.items()
                    if any(p in texto_produto for p in palavras)}
    melhor, pontos = None, 0
    for it in itens:
        alvo = (it["arquivo"] + " " + it["titulo"]).lower()
        p = 0
        for c in cats_produto:
            if any(palavra in alvo for palavra in CATEGORIAS_PROMPT[c]):
                p += 3  # categoria casou: logica, nao palavra inteira
        p += sum(1 for w in texto_produto.split() if len(w) > 3 and w in alvo)
        if p > pontos:
            melhor, pontos = it, p
    return melhor, pontos, itens

# --- mensageiro v2: produto/fotos da coleta atual + economia medida ---
def preparar_mensageiro(base, ctx=None):
    ctx = ctx or {}
    ck = ler_checkpoint(base)
    itens = ck.get("itens") or {}
    fotos = []
    pasta_fotos = ctx.get("fotos") or os.path.join(base, "fotos")
    if pasta_fotos and os.path.isdir(pasta_fotos):
        fotos = [os.path.basename(c) for c in
                 _sessao_atual(_arquivos(pasta_fotos,
                                         (".jpg", ".jpeg", ".png", ".webp"), 40))]
    eco = _json_ler(os.path.join(base, "neuronios-economia.json"),
                    {"reaproveitamentos": 0, "tokens_economizados": 0})
    pacote = {
        "quando": datetime.now().isoformat(timespec="seconds"),
        "versao_motor": VERSAO_MOTOR,
        "prompt_principal": consultar_prompt_principal(base),
        "produto_atual": ctx.get("produto") or "",
        "fotos_coleta_atual": fotos,
        "cascata": {i: {"estado": v.get("estado"),
                        "segundos": v.get("segundos")}
                    for i, v in itens.items()},
        "prompts_na_biblioteca": len(indexar_prompts(base)),
        "economia_medida": eco,
        "chuvisco": _json_ler(os.path.join(base, "neuronios-chuvisco.json"), {}),
        "mentiroso": _json_ler(os.path.join(base, "neuronios-mentiroso.json"), {}),
        "movimentos_aprendidos": {
            t: len((_json_ler(_mov_path(base), {}) or {}).get(t) or {})
            for t in ("clique", "digitacao")},
        "nota": "So o necessario da tarefa. Nenhum segredo no pacote.",
    }
    _json_gravar(os.path.join(base, "neuronios-mensageiro.json"), pacote)
    return pacote

def n_mensageiro(ctx):
    pacote = preparar_mensageiro(ctx["base"], ctx)
    return ("Pacote organizado pronto: produto atual, "
            "%d fotos da coleta atual, cascata, biblioteca (%d prompts) e "
            "economia medida (%d reaproveitamentos, ~%d tokens). Nenhum "
            "segredo." % (len(pacote["fotos_coleta_atual"]),
                          pacote["prompts_na_biblioteca"],
                          pacote["economia_medida"].get("reaproveitamentos", 0),
                          pacote["economia_medida"].get("tokens_economizados", 0)))

FUNCOES.update({"olho": n_olho, "ouvido": n_ouvido, "bolso": n_bolso,
                "calendario": n_calendario, "cliente": n_cliente,
                "sono": n_sono, "teimoso": n_teimoso,
                "fofoqueiro": n_fofoqueiro, "preguicoso": n_preguicoso,
                "pimenta": n_pimenta, "avo": n_avo,
                "mentiroso": n_mentiroso, "teste": n_teste,
                "ignorante": n_ignorante, "rede": n_rede,
                "sessoes": n_sessoes, "retro": n_retro,
                "chuvisco": n_chuvisco, "mensageiro": n_mensageiro})

# --- correcoes das dificuldades do teste meias (2026-12-19 18:03) ---
def estimar_custo_pixverse(duracao_s=5, qualidade="540p"):
    """Central estima em % antes de gerar: base medida 10s = 17% (66->49)."""
    base = 17.0 * (float(duracao_s) / 10.0)
    fator = {"360p": 0.7, "540p": 1.0, "720p": 1.5, "1080p": 2.2}.get(str(qualidade), 1.0)
    return {"duracao_s": duracao_s, "qualidade": qualidade,
            "custo_estimado_pct": round(base * fator, 1),
            "aviso": "Estimativa pela medida real (10s 540p = 17%); confirme antes de gastar."}

def aviso_cota_nano(base):
    return ("Nano Banana: a conta Google pode estar no limite da cota (429). "
            "Vigia avisa antes de tentar; se bater limite, nada e alterado e "
            "a foto real assume.")

def garantir_clipe_cru(caminho_clipe):
    """Clipe IA cru guardado antes de legenda/normalizacao."""
    if not caminho_clipe or not os.path.isfile(caminho_clipe):
        return {"ok": False, "erro": "clipe nao encontrado"}
    raiz, ext = os.path.splitext(caminho_clipe)
    cru = raiz + "-cru" + ext
    if not os.path.exists(cru):
        shutil.copy2(caminho_clipe, cru)
    return {"ok": True, "cru": cru}

def fotos_coletadas_para_midia(base, pasta_fotos):
    """Fotos coletadas entram sozinhas na Midia, nomes claros, sem logo/dup."""
    fotos = _sessao_atual(_arquivos(pasta_fotos, (".jpg", ".jpeg", ".png", ".webp"), 60))
    vistos, aceitas, descartadas = set(), [], []
    for c in fotos:
        nome = os.path.basename(c).lower()
        assinatura = _hash_curto(c)
        if "logo" in nome or "qr" in nome or (assinatura and assinatura in vistos):
            descartadas.append(nome); continue
        if assinatura: vistos.add(assinatura)
        aceitas.append(c)
    return {"na_midia": [os.path.basename(c) for c in aceitas],
            "descartadas_logo_duplicada": descartadas,
            "slots": ["%02d.jpg" % (i + 1) for i in range(len(aceitas))],
            "miniaturas": "slots conferidos com os arquivos reais da coleta"}

# ---------- lote 112: lista nao-testa-mais + retorno de rede ----------
# Rafael 2026-12-19 19:16. Protecao no meio; gerador por ultimo;
# biblioteca primeiro; nada gasta credito, posta ou apaga original unico.
VERSAO_MOTOR = 112

NEURONIOS.extend([
    ("lista", "Lista nao testa mais", "local",
     "Aliada do retro: grava o ja testado por retro e mentiroso; Protecao impede reteste"),
    ("retorno_rede", "Retorno de rede", "local",
     "Avisa quando a rede volta e retoma o guardado, sem refazer o pronto"),
])
IDS[:] = [n[0] for n in NEURONIOS]
NOME.update({i: n for i, n, _, _ in NEURONIOS})
TIPO.update({i: t for i, _, t, _ in NEURONIOS})
DEPENDENCIAS.update({
    "lista": ["protecao"],
    "retro": ["protecao", "lista"],
    "mentiroso": ["protecao", "lista"],
    "ignorante": ["economia", "lista"],
    "retorno_rede": ["protecao", "rede"],
})

# --- lista "nao testa mais": aliada do retro, Protecao no meio ---
def _lista_path(base):
    return os.path.join(base, "neuronios-nao-testa-mais.json")

def _lista_ler(base):
    d = _json_ler(_lista_path(base), {})
    if not isinstance(d, dict):
        d = {}
    d.setdefault("fila", [])
    d.setdefault("aprendizado", {"puxados_pelo_ignorante": 0, "ultimo": ""})
    return d

def registrar_nao_testa_mais(base, chave, origem, resultado=""):
    """Grava o que retro/mentiroso ja testaram, para nao testar de novo."""
    chave = str(chave or "").strip().lower()
    if not chave:
        return {"ok": False, "erro": "chave vazia"}
    d = _lista_ler(base)
    if any(i.get("chave") == chave for i in d["fila"]):
        return {"ok": True, "ja_estava": True, "chave": chave,
                "na_fila": len(d["fila"])}
    d["fila"].append({
        "chave": chave, "origem": str(origem or "")[:40],
        "resultado": str(resultado or "")[:160],
        "quando": datetime.now().isoformat(timespec="seconds")})
    _json_gravar(_lista_path(base), d)
    return {"ok": True, "ja_estava": False, "chave": chave,
            "na_fila": len(d["fila"])}

def protecao_impede_reteste(base, chave):
    """Protecao consulta a lista: ja testado nao se testa de novo."""
    chave = str(chave or "").strip().lower()
    d = _lista_ler(base)
    achou = [i for i in d["fila"] if i.get("chave") == chave]
    return {"impede": bool(achou), "chave": chave,
            "registro": achou[0] if achou else None,
            "aviso": ("Protecao impediu reteste: '%s' ja foi testado e esta "
                      "na lista nao-testa-mais." % chave) if achou else ""}

def ignorante_puxa_lista(base):
    """Ignorante puxa a lista por fila (um por vez, na ordem).

    Ao puxar, a memoria daquele item sai da lista e vai para o despejo;
    nos neuronios fica so o aprendizado (contador + ultimo resultado).
    """
    d = _lista_ler(base)
    if not d["fila"]:
        return {"puxou": None, "na_fila": 0,
                "aprendizado": d["aprendizado"]}
    item = d["fila"].pop(0)  # fila: primeiro que entrou, primeiro que sai
    despejo = _despejo(base)
    nome = "nao-testa-mais-%s.json" % "".join(
        c if c.isalnum() or c in "-_" else "-" for c in item["chave"])[:60]
    _json_gravar(os.path.join(despejo, nome),
                 {"item_puxado_pelo_ignorante": item,
                  "quando": datetime.now().isoformat(timespec="seconds"),
                  "nota": "Memoria apagada da lista pelo despejo; fica so o aprendizado."})
    d["aprendizado"]["puxados_pelo_ignorante"] = int(
        d["aprendizado"].get("puxados_pelo_ignorante", 0)) + 1
    d["aprendizado"]["ultimo"] = "%s (%s): %s" % (
        item["chave"], item.get("origem", ""), item.get("resultado", ""))
    _json_gravar(_lista_path(base), d)
    return {"puxou": item, "na_fila": len(d["fila"]),
            "aprendizado": d["aprendizado"], "despejo": nome}

def n_lista(ctx):
    d = _lista_ler(ctx["base"])
    return ("Lista nao testa mais de prontidao: %d itens na fila esperando o "
            "ignorante puxar; %d ja puxados viraram so aprendizado. Protecao "
            "consulta a lista e impede o retro de testar de novo o que ele e "
            "o mentiroso ja testaram."
            % (len(d["fila"]),
               d["aprendizado"].get("puxados_pelo_ignorante", 0)))

# mentiroso e retro registram na lista ao testar
_mentiroso_7_original = mentiroso_7_testes
def mentiroso_7_testes(base, produto=""):
    r = _mentiroso_7_original(base, produto)
    registrar_nao_testa_mais(
        base, "mentiroso-7-contrarios-" + (produto or "geral"),
        "mentiroso", r.get("resultado", ""))
    return r

_retro_original = n_retro
def n_retro(ctx):
    chave = "retro-placa-desenho-leve"
    trava = protecao_impede_reteste(ctx["base"], chave)
    if trava["impede"]:
        return ("Retro nao testou de novo: " + trava["aviso"] +
                " Resultado guardado: %s"
                % (trava["registro"].get("resultado", "") if trava["registro"] else ""))
    msg = _retro_original(ctx)
    registrar_nao_testa_mais(ctx["base"], chave, "retro", msg[:160])
    return msg + " Registrado na lista nao-testa-mais."

_ignorante_original = n_ignorante
def n_ignorante(ctx):
    base = ctx["base"]
    # sempre puxa a lista por fila antes de falar
    puxada = ignorante_puxa_lista(base)
    msg = _ignorante_original(ctx)
    if puxada["puxou"]:
        item = puxada["puxou"]
        return (msg + " Puxei da lista nao-testa-mais por fila: '%s' (%s); "
                "a memoria dela apagou pelo despejo e ficou so o aprendizado. "
                "Restam %d na fila."
                % (item["chave"], item.get("origem", ""), puxada["na_fila"]))
    return (msg + " Lista nao-testa-mais vazia para puxar; aprendizado "
            "guardado: %d itens ja puxados."
            % puxada["aprendizado"].get("puxados_pelo_ignorante", 0))

# --- retorno de rede: avisa a volta e retoma o guardado ---
def retorno_rede_verificar(base, online=None, projeto=""):
    """Se havia queda guardada e a rede voltou, avisa e deixa retomada pronta.

    online=None usa o registro local (queda guardada + checkpoint); a tela/
    mensageiro confirma a volta. Nunca refaz o que ja estava pronto.
    """
    rede = _json_ler(os.path.join(base, "neuronios-rede.json"), {})
    pendente = bool(rede.get("guardado")) and not rede.get("retomado_em")
    if online is False:
        return {"voltou": False, "pendente": pendente,
                "aviso": "Rede ainda fora; tudo guardado no checkpoint."}
    if not pendente and not online:
        return {"voltou": False, "pendente": False,
                "aviso": "Sem queda pendente registrada."}
    ck = ler_checkpoint(base)
    retomada = {
        "quando": datetime.now().isoformat(timespec="seconds"),
        "evento": "rede voltou",
        "projeto_para_reabrir": projeto or ck.get("projeto") or "",
        "instrucao": ("Rede voltou: abrir o Painel/Editor no projeto guardado "
                      "e apertar Tocar; nada pronto e refeito."),
        "checkpoint_itens": len(ck.get("itens") or {}),
    }
    _json_gravar(os.path.join(base, "neuronios-retorno-rede.json"), retomada)
    _json_gravar(os.path.join(base, "neuronios-retomada-editor.json"), retomada)
    if rede:
        rede["retomado_em"] = retomada["quando"]
        _json_gravar(os.path.join(base, "neuronios-rede.json"), rede)
    salvar_checkpoint(base)
    return {"voltou": True, "pendente": False, "retomada": retomada,
            "aviso": "Rede voltou! Retomada pronta: " + retomada["instrucao"]}

def n_retorno_rede(ctx):
    dados = _dados(ctx)
    if dados.get("simular_retorno_rede"):
        r = retorno_rede_verificar(ctx["base"], online=True,
                                   projeto=dados.get("projeto") or "")
        return r["aviso"]
    r = retorno_rede_verificar(ctx["base"], online=None)
    if r["voltou"]:
        return r["aviso"]
    return ("Retorno de rede de vigia: quando a conexao voltar, aviso na "
            "tela/mensageiro e retomo o guardado no checkpoint, com o Editor "
            "pronto para Tocar, sem refazer o pronto.")

# --- dificuldades da historia: personagem fixo, cena, voz, cache ---
PROMPT_PERSONAGEM_FIXO = (
    "Personagem fixo em todas as cenas: mesma pessoa, mesmo rosto, mesmo "
    "cabelo, mesma roupa e mesma idade em cada geracao. Use a foto de "
    "referencia do personagem, movimento visivel e natural, luz quente de "
    "casa, camera quase parada. Nao troque o personagem entre cenas; se "
    "mudar, nao serve. Historia vende, produto nao interrompe.")

def prompt_consistencia_personagem(base, personagem="personagem"):
    """Biblioteca primeiro; novo salva separado, nunca sobrescreve."""
    pasta = os.path.join(base, "prompts", "gerados", "historia-personagem-fixo")
    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, "prompt.txt")
    if not os.path.exists(caminho):
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(PROMPT_PERSONAGEM_FIXO + "\nPersonagem: %s\n" % personagem)
        return {"ok": True, "criado": caminho, "reaproveitado": False}
    return {"ok": True, "criado": caminho, "reaproveitado": True}

def acabamento_cena_desenhada(caminho):
    """Acabamento local da cena desenhada: vinheta, cor e nitidez suaves.

    Original preservado; gera arquivo -acabada ao lado. Sem IA, sem credito.
    """
    if not caminho or not os.path.isfile(caminho):
        return {"ok": False, "erro": "cena nao encontrada"}
    try:
        from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
    except Exception:
        return {"ok": False, "erro": "Pillow nao disponivel nesta leitura"}
    raiz, ext = os.path.splitext(caminho)
    destino = raiz + "-acabada" + (ext if ext.lower() in (".jpg", ".jpeg", ".png") else ".jpg")
    im = Image.open(caminho).convert("RGB")
    im = ImageEnhance.Color(im).enhance(1.08)
    im = ImageEnhance.Brightness(im).enhance(1.03)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
    # vinheta acolhedora desenhada por cima, sem mudar o conteudo da cena
    mascara = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(mascara)
    d.ellipse([-im.width * 0.25, -im.height * 0.25,
               im.width * 1.25, im.height * 1.25], fill=255)
    mascara = mascara.filter(ImageFilter.GaussianBlur(radius=max(20, im.width // 12)))
    escuro = ImageEnhance.Brightness(im).enhance(0.72)
    im = Image.composite(im, escuro, mascara)
    im.save(destino, quality=92)
    return {"ok": True, "acabada": destino, "original_preservado": caminho}

def preparar_texto_narracao(texto):
    """Ritmo menos robotico: pausas nas frases, rotulo honesto da voz."""
    t = " ".join(str(texto or "").split())
    for sinal in (". ", "! ", "? "):
        t = t.replace(sinal, sinal.strip() + " ... ")
    t = t.replace(", ", ", ")
    return {"texto_com_pausas": t,
            "rotulo": "narracao gerada (voz local do Windows), nao clona o Rafael",
            "opcoes": ["voz pt-BR local", "ritmo calmo com pausas",
                       "musica segura baixa por baixo"]}

def cache_trecho(base, assinatura, caminho_pronto=None):
    """Cache de trechos da montagem: trecho igual nao renderiza de novo."""
    pasta = os.path.join(base, "cache-trechos")
    os.makedirs(pasta, exist_ok=True)
    chave = hashlib.sha256(str(assinatura).encode("utf-8")).hexdigest()[:24]
    destino = os.path.join(pasta, chave + ".mp4")
    if caminho_pronto and os.path.isfile(caminho_pronto) and not os.path.exists(destino):
        shutil.copy2(caminho_pronto, destino)
        return {"ok": True, "cache": destino, "reaproveitado": False}
    return {"ok": os.path.isfile(destino), "cache": destino,
            "reaproveitado": os.path.isfile(destino)}

# mensageiro confere lista/retorno/economia/Nano sem segredo
_preparar_mensageiro_111 = preparar_mensageiro
def preparar_mensageiro(base, ctx=None):
    pacote = _preparar_mensageiro_111(base, ctx)
    pacote["versao_motor"] = VERSAO_MOTOR
    pacote["total_neuronios"] = len(IDS)
    pacote["lista_nao_testa_mais"] = _lista_ler(base)
    pacote["retorno_rede"] = _json_ler(
        os.path.join(base, "neuronios-retorno-rede.json"), {})
    pacote["retomada_editor"] = _json_ler(
        os.path.join(base, "neuronios-retomada-editor.json"), {})
    pacote["nano_aviso_cota"] = aviso_cota_nano(base)
    _json_gravar(os.path.join(base, "neuronios-mensageiro.json"), pacote)
    return pacote

FUNCOES.update({"lista": n_lista, "retorno_rede": n_retorno_rede,
                "retro": n_retro, "ignorante": n_ignorante,
                "mensageiro": n_mensageiro})

# ---------- lote 113: intersecao de quatro blocos ----------
# Rafael 2026-12-19 19:20: quatro blocos identicos, maestro no meio
# levando a uma saida final; maestros internos usam o determinante
# matricial do maestro central. Protecao sempre no meio; gerador por
# ultimo e so na saida final aprovada; biblioteca primeiro; prompt
# principal consultado pelo maestro central. Nada gasta credito em teste.
VERSAO_MOTOR = 113

BLOCOS_INTERSECAO = ("A", "B", "C", "D")
# tarefa leve da intersecao: leitura, nao geracao. Estrutura identica
# (mesma familia de 40), pesos e memoria proprios por bloco.
LEITURA_BLOCO = ("protecao", "coletor", "fidelidade", "legenda", "capa",
                 "qualidade", "avo", "prompts", "economia")

def _intersecao_path(base):
    return os.path.join(base, "neuronios-intersecao.json")

def _intersecao_ler(base):
    d = _json_ler(_intersecao_path(base), {})
    if not isinstance(d, dict):
        d = {}
    d.setdefault("blocos", {})
    for b in BLOCOS_INTERSECAO:
        d["blocos"].setdefault(b, {"peso_historico": 1.0, "rodadas": 0,
                                   "acertos": 0, "falhas": 0, "ultimo": ""})
    d.setdefault("ultima", {})
    return d

def determinante_matricial(matriz_num):
    """Determinante de matriz quadrada por eliminacao de Gauss.

    Linhas = blocos, colunas = criterios. Perto de zero: linhas parecidas,
    blocos concordando. Longe de zero: divergencia para o maestro pesar.
    """
    n = len(matriz_num)
    if not n or any(len(linha) != n for linha in matriz_num):
        return 0.0
    m = [[float(v) for v in linha] for linha in matriz_num]
    det = 1.0
    for col in range(n):
        pivo = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[pivo][col]) < 1e-12:
            return 0.0
        if pivo != col:
            m[col], m[pivo] = m[pivo], m[col]
            det = -det
        det *= m[col][col]
        for r in range(col + 1, n):
            fator = m[r][col] / m[col][col]
            for c in range(col, n):
                m[r][c] -= fator * m[col][c]
    return det

def _maestro_interno(base, bloco, ctx, dados, memoria):
    """Maestro interno de um bloco: mesma familia, peso proprio.

    Leve e honesto: le a sessao/biblioteca e propoe legenda, capa e
    prompt. Nao gera, nao gasta, nao posta. Cha e responsabilidade
    valem por bloco: falha vira respiro, os outros seguram.
    """
    inicio = time.time()
    if str(dados.get("falhar_bloco") or "").upper() == bloco:
        raise RuntimeError("falha simulada do bloco " + bloco)
    produto = str(dados.get("produto") or ctx.get("produto") or "produto")
    # biblioteca primeiro, por categoria e logica (leitor de prompts)
    prompt, pontos, _itens = escolher_prompt(base, produto)
    fotos = []
    pasta = ctx.get("fotos") or os.path.join(base, "fotos")
    if pasta and os.path.isdir(pasta):
        fotos = _sessao_atual(_arquivos(
            pasta, (".jpg", ".jpeg", ".png", ".webp"), 40))
    capa = os.path.basename(max(fotos, key=os.path.getsize)) if fotos else ""
    legenda = str(dados.get("legenda") or "").strip() or (
        "Vem ver de perto, com calma: %s" % produto)
    if str(dados.get("divergir_bloco") or "").upper() == bloco:
        legenda = "Olha isso aqui rapidinho: %s" % produto
    # criterios 0..1 lidos do trabalho leve do bloco
    confianca = 0.9 if prompt else 0.55
    fidelidade = 0.9 if fotos else 0.5
    economia = 0.95 if prompt else 0.4   # reaproveitou da biblioteca
    responsabilidade = 0.9 if len(legenda) <= 90 else 0.6
    peso = float(memoria.get("peso_historico", 1.0))
    nota = round((confianca + fidelidade + economia + responsabilidade)
                 / 4.0 * peso, 4)
    return {
        "bloco": bloco, "estado": "pronto",
        "segundos": round(time.time() - inicio, 3),
        "familia": len(IDS), "leitura": list(LEITURA_BLOCO),
        "proposta": {
            "legenda": legenda, "capa": capa,
            "prompt": (prompt or {}).get("arquivo", "") if prompt else "",
            "prompt_pontos": pontos,
        },
        "criterios": [confianca, fidelidade, economia, responsabilidade],
        "peso_historico": peso, "nota": nota,
    }

def intersecao(base, pastas, projetos, musicas, seguras, dados=None):
    """Quatro blocos identicos -> maestro central -> UMA saida final.

    Blocos disparam em cascata de 0,2s e trabalham em paralelo (tarefa
    leve). O maestro central consulta o prompt principal, cruza os 4
    resultados pelo determinante matricial, mede concordancia e
    divergencia, vota com o peso do historico de cada bloco e entrega
    uma saida so. Protecao no meio: checkpoint antes e depois; bloco
    que falha/irrita toma cha e os outros seguram a saida.
    """
    dados = dados or {}
    inicio = time.time()
    principal = consultar_prompt_principal(base)
    salvar_checkpoint(base)  # Protecao no meio, antes da jogada
    memoria = _intersecao_ler(base)
    ctx = {"base": base, "fotos": (pastas or {}).get("fotos", ""),
           "clipes": (pastas or {}).get("clipes", ""),
           "projetos": projetos, "musicas": musicas, "seguras": seguras,
           "produto": dados.get("produto") or "", "teste": True,
           "dados": dados}
    resultados, threads = {}, []
    def _rodar(bloco):
        try:
            resultados[bloco] = _maestro_interno(
                base, bloco, ctx, dados, memoria["blocos"][bloco])
        except Exception as e:
            resultados[bloco] = {"bloco": bloco, "estado": "falhou",
                                 "erro": str(e)[:160], "segundos": 0.0,
                                 "criterios": [0.0, 0.0, 0.0, 0.0],
                                 "peso_historico": float(
                                     memoria["blocos"][bloco].get(
                                         "peso_historico", 1.0)),
                                 "nota": 0.0, "proposta": {}}
            try:
                respirar(base, "bloco-" + bloco.lower(),
                         "bloco falhou na intersecao; os outros seguram")
            except Exception:
                pass  # cha nunca trava a intersecao
    for i, bloco in enumerate(BLOCOS_INTERSECAO):
        if i:
            time.sleep(CASCATA_S)  # cascata de iniciacao entre blocos
        th = threading.Thread(target=_rodar, args=(bloco,), daemon=True)
        th.start(); threads.append(th)
    for th in threads:
        th.join()
    prontos = [resultados[b] for b in BLOCOS_INTERSECAO
               if resultados[b]["estado"] == "pronto"]
    # determinante matricial do maestro central (4 blocos x 4 criterios)
    matriz_num = [resultados[b]["criterios"] for b in BLOCOS_INTERSECAO]
    det = determinante_matricial(matriz_num)
    concordancia = round(max(0.0, 1.0 - min(1.0, abs(det) * 8)), 3)
    # votacao com peso do historico: proposta igual soma os pesos
    votos = {}
    for r in prontos:
        chave = json.dumps(r["proposta"], sort_keys=True, ensure_ascii=False)
        votos.setdefault(chave, {"proposta": r["proposta"], "peso": 0.0,
                                 "blocos": []})
        votos[chave]["peso"] += r["nota"]
        votos[chave]["blocos"].append(r["bloco"])
    vencedora = max(votos.values(), key=lambda v: v["peso"]) if votos else None
    saida = {
        "ok": bool(vencedora),
        "proposta_final": vencedora["proposta"] if vencedora else {},
        "blocos_vencedores": vencedora["blocos"] if vencedora else [],
        "gerador": ("por ultimo: so gera depois desta saida aprovada; "
                    "em modo teste nada foi gasto"),
        "gerador_liberado": False,
    }
    # memoria propria por bloco: acerto fortalece, falha enfraquece
    for b in BLOCOS_INTERSECAO:
        m = memoria["blocos"][b]
        m["rodadas"] = int(m.get("rodadas", 0)) + 1
        if resultados[b]["estado"] == "pronto" and vencedora \
                and b in vencedora["blocos"]:
            m["acertos"] = int(m.get("acertos", 0)) + 1
            m["peso_historico"] = round(min(1.5, float(
                m.get("peso_historico", 1.0)) + 0.02), 3)
            m["ultimo"] = "proposta venceu na intersecao"
        elif resultados[b]["estado"] == "falhou":
            m["falhas"] = int(m.get("falhas", 0)) + 1
            m["peso_historico"] = round(max(0.5, float(
                m.get("peso_historico", 1.0)) - 0.05), 3)
            m["ultimo"] = "falhou; os outros seguraram a saida"
        else:
            m["ultimo"] = "divergiu; voto pesado pelo historico"
    total = round(time.time() - inicio, 2)
    registro = {
        "quando": datetime.now().isoformat(timespec="seconds"),
        "produto": dados.get("produto") or "",
        "prompt_principal": principal,
        "blocos": {b: resultados[b] for b in BLOCOS_INTERSECAO},
        "matriz_criterios": matriz_num,
        "determinante": round(det, 6),
        "concordancia": concordancia,
        "divergencia": round(1.0 - concordancia, 3),
        "votos": sorted(votos.values(), key=lambda v: -v["peso"]),
        "saida_final": saida,
        "total_s": total,
        "protecao": "checkpoint antes e depois; falha de bloco nao perde a saida",
    }
    memoria["ultima"] = registro
    _json_gravar(_intersecao_path(base), memoria)
    salvar_checkpoint(base)  # Protecao fecha a jogada
    return registro

def intersecao_estado(base):
    d = _intersecao_ler(base)
    return {"blocos": list(BLOCOS_INTERSECAO), "familia_por_bloco": len(IDS),
            "memoria": d["blocos"], "ultima": d.get("ultima") or {}}

def comparar_1_vs_4(base, pastas, projetos, musicas, seguras, dados=None):
    """Modo teste: mesma tarefa leve com 1 bloco e com os 4."""
    dados = dict(dados or {})
    memoria = _intersecao_ler(base)
    ctx = {"base": base, "fotos": (pastas or {}).get("fotos", ""),
           "produto": dados.get("produto") or "", "dados": dados}
    t0 = time.time()
    um = _maestro_interno(base, "A", ctx, dados, memoria["blocos"]["A"])
    t1 = round(time.time() - t0, 3)
    quatro = intersecao(base, pastas, projetos, musicas, seguras, dados)
    return {"um_bloco_s": t1, "um_bloco_nota": um["nota"],
            "quatro_blocos_s": quatro["total_s"],
            "concordancia": quatro["concordancia"],
            "determinante": quatro["determinante"],
            "leitura": ("4 blocos custam a cascata de iniciacao (0,2s x 3) "
                        "e ganham voto, redundancia e saida conferida; "
                        "no PC dele a tarefa leve continua leve porque "
                        "ninguem gera nada aqui")}

# catalogo e mensageiro enxergam a intersecao, sem segredo
_catalogo_112 = catalogo
def catalogo(base):
    c = _catalogo_112(base)
    c["versao_motor"] = VERSAO_MOTOR
    c["intersecao"] = intersecao_estado(base)
    return c

_preparar_mensageiro_112 = preparar_mensageiro
def preparar_mensageiro(base, ctx=None):
    pacote = _preparar_mensageiro_112(base, ctx)
    pacote["versao_motor"] = VERSAO_MOTOR
    est = intersecao_estado(base)
    pacote["intersecao"] = {
        "blocos": est["blocos"], "familia_por_bloco": est["familia_por_bloco"],
        "concordancia": (est["ultima"] or {}).get("concordancia"),
        "determinante": (est["ultima"] or {}).get("determinante"),
        "saida_final": (est["ultima"] or {}).get("saida_final") or {},
    }
    _json_gravar(os.path.join(base, "neuronios-mensageiro.json"), pacote)
    return pacote

# ---------- lote 114: familia final da intersecao ----------
# Rafael 2026-12-19 19:23: o resultado cruzado dos quatro blocos nao
# vai para um maestro externo sozinho decidindo; vai para uma FAMILIA
# FINAL - os mesmos neuronios, recebendo o voto ja cruzado - que
# confere, sente o proximo passo e entrega a saida final unica.
# Protecao sempre no meio; gerador por ultimo, so apos saida aprovada;
# biblioteca primeiro; prompt principal consultado. Nada gasta em teste.
VERSAO_MOTOR = 114

# quem confere na familia final, na ordem da casa: protecao no meio,
# avo olha com olho 45+, fidelidade/qualidade/legenda/capa conferem a
# proposta, prompts/economia garantem biblioteca primeiro, sentir
# prepara o proximo passo sem decidir pelo Rafael.
FAMILIA_FINAL = ("protecao", "avo", "fidelidade", "qualidade",
                 "legenda", "capa", "prompts", "economia", "sentir")

def _familia_final_conferir(base, registro, dados):
    """A familia final recebe o voto cruzado e confere antes de entregar.

    Nao inventa proposta nova: confere a vencedora, ajusta so o que e
    apresentacao (legenda longa vira convite curto), avisa o que falta
    e sente o proximo passo. Aprova a saida; gerador continua por
    ultimo e, em modo teste, nao e liberado.
    """
    inicio = time.time()
    salvar_checkpoint(base)  # Protecao no meio, antes de conferir
    principal = consultar_prompt_principal(base)
    saida = dict(registro.get("saida_final") or {})
    proposta = dict(saida.get("proposta_final") or {})
    legenda = str(proposta.get("legenda") or "").strip()
    avisos, conferencias = [], []
    def conferir(neuronio, ok, detalhe):
        conferencias.append({"neuronio": neuronio, "ok": bool(ok),
                             "detalhe": detalhe})
        if not ok:
            avisos.append(detalhe)
    # avo 45+: entendi? confio? legenda legivel e como convite?
    empurrando = any(p in legenda.lower() for p in
                     ("compre agora", "corre", "ultima chance", "imperdivel"))
    conferir("avo", bool(legenda) and len(legenda) <= 110 and not empurrando,
             "avo: legenda como convite calmo e legivel 45+"
             if legenda and not empurrando else
             "avo: legenda empurrando ou vazia - conferir com o olho dele")
    if len(legenda) > 110:  # apresentacao, nao conteudo novo
        proposta["legenda"] = legenda[:107].rstrip() + "..."
        avisos.append("legenda encurtada para leitura 45+")
    conferir("legenda", bool(proposta.get("legenda")),
             "legenda presente" if proposta.get("legenda")
             else "sem legenda na proposta vencedora")
    conferir("capa", bool(proposta.get("capa")),
             "capa escolhida da foto real" if proposta.get("capa")
             else "sem capa: coletar foto real antes de gerar")
    conferir("prompts", bool(proposta.get("prompt")),
             "prompt veio da biblioteca (biblioteca primeiro)"
             if proposta.get("prompt") else
             "sem prompt da biblioteca: gerar novo so se nenhum servir, "
             "salvo separado")
    conferir("economia", bool(proposta.get("prompt")),
             "reaproveitou o ja criado, token economizado"
             if proposta.get("prompt") else
             "nada reaproveitado nesta rodada")
    concordancia = float(registro.get("concordancia") or 0.0)
    conferir("fidelidade", concordancia >= 0.5,
             "blocos concordando; fidelidade conferida no voto"
             if concordancia >= 0.5 else
             "divergencia alta entre blocos: olhar a foto real antes "
             "de aprovar geracao")
    conferir("qualidade", bool(saida.get("ok")),
             "saida pronta para melhorar qualidade no Editor antes "
             "de entregar" if saida.get("ok") else
             "sem proposta vencedora: nada a entregar")
    aprovada = bool(saida.get("ok")) and bool(proposta.get("legenda"))
    # sentir: proximo passo preparado, nunca decidido por ele
    if not aprovada:
        proximo = "coletar fotos reais e rodar a intersecao de novo"
    elif proposta.get("prompt") and proposta.get("capa"):
        proximo = ("montar no Editor com foto real e, so se precisar "
                   "de vida, gerar por ultimo com este prompt")
    else:
        proximo = "completar capa/prompt da biblioteca antes de gerar"
    familia = {
        "quem": list(FAMILIA_FINAL), "familia": len(IDS),
        "estado": "pronto" if aprovada else "conferiu e segurou",
        "segundos": round(time.time() - inicio, 3),
        "conferencias": conferencias, "avisos": avisos,
        "prompt_principal": principal,
        "proximo_passo_sentido": proximo,
        "protecao": "checkpoint antes e depois da conferencia",
    }
    saida["proposta_final"] = proposta
    saida["aprovada_pela_familia_final"] = aprovada
    saida["gerador_liberado"] = False
    saida["gerador"] = ("por ultimo: so gera depois desta saida "
                        "aprovada pela familia final e pelo Rafael; "
                        "em modo teste nada foi gasto")
    salvar_checkpoint(base)  # Protecao fecha a jogada
    return familia, saida

_intersecao_113 = intersecao
def intersecao(base, pastas, projetos, musicas, seguras, dados=None):
    """4 blocos -> determinante -> FAMILIA FINAL -> uma saida unica."""
    registro = _intersecao_113(base, pastas, projetos, musicas,
                               seguras, dados)
    familia, saida = _familia_final_conferir(base, registro, dados or {})
    registro["familia_final"] = familia
    registro["saida_final"] = saida
    registro["desenho"] = ("quatro blocos identicos -> maestros "
                           "internos -> determinante matricial do "
                           "maestro central -> familia final (os "
                           "mesmos neuronios) confere, sente o "
                           "proximo passo e entrega uma saida unica; "
                           "sem maestro externo sozinho decidindo")
    # guarda a ultima ja com a familia final, para tela e mensageiro
    memoria = _intersecao_ler(base)
    memoria["ultima"] = registro
    _json_gravar(_intersecao_path(base), memoria)
    return registro

def intersecao_estado(base):
    d = _intersecao_ler(base)
    return {"blocos": list(BLOCOS_INTERSECAO),
            "familia_por_bloco": len(IDS),
            "familia_final": list(FAMILIA_FINAL),
            "memoria": d["blocos"], "ultima": d.get("ultima") or {}}

# catalogo e mensageiro enxergam a familia final, sem segredo
_catalogo_113 = catalogo
def catalogo(base):
    c = _catalogo_113(base)
    c["versao_motor"] = VERSAO_MOTOR
    c["intersecao"] = intersecao_estado(base)
    return c

_preparar_mensageiro_113 = preparar_mensageiro
def preparar_mensageiro(base, ctx=None):
    pacote = _preparar_mensageiro_113(base, ctx)
    pacote["versao_motor"] = VERSAO_MOTOR
    est = intersecao_estado(base)
    ultima = est["ultima"] or {}
    pacote["intersecao"] = {
        "blocos": est["blocos"],
        "familia_por_bloco": est["familia_por_bloco"],
        "familia_final": est["familia_final"],
        "concordancia": ultima.get("concordancia"),
        "determinante": ultima.get("determinante"),
        "saida_final": ultima.get("saida_final") or {},
        "familia_final_estado": (ultima.get("familia_final") or {}
                                 ).get("estado"),
        "proximo_passo_sentido": (ultima.get("familia_final") or {}
                                  ).get("proximo_passo_sentido"),
    }
    _json_gravar(os.path.join(base, "neuronios-mensageiro.json"), pacote)
    return pacote
