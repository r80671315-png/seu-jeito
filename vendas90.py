"""Lote 90 (Etapa 4): aprende o que vende, so com o historico do Rafael.

Registro local simples (vendas-memoria.json, so neste PC): video/produto,
data/hora da postagem, publico, gancho, plataforma e cliques/vendas/
comissao informados por ele ou importados de um CSV simples.

Nada e buscado na Shopee, no Meta ou em qualquer site. Ranking, alerta
de saturacao e proximo passo saem SO dos registros dele, com a amostra
rotulada: com poucos dados, o Painel diz que ainda nao da pra concluir
em vez de inventar certeza. Sugestao nunca e best-seller generico: e o
produto/gancho dele que ja vendeu, para repetir variando um detalhe.
"""
import csv
import datetime
import io
import json
import os
import re
import unicodedata
import uuid

ARQUIVO = "vendas-memoria.json"
PUBLICOS = {
    "gestante": "Gestante / bebê",
    "45mais": "45+",
    "pet": "Pet",
    "geral": "Geral",
    "outro": "Outro",
}
PLATAFORMAS = ["Shopee Vídeos", "Instagram", "Threads", "Facebook", "Outra"]
CAMPOS_CSV = ["produto", "video", "data", "hora", "publico", "gancho",
              "plataforma", "cliques", "vendas", "comissao", "promotores",
              "observacao"]
TITULOS_CSV = {
    "produto": "produto", "video": "video", "data": "data", "hora": "hora",
    "publico": "publico", "gancho": "gancho", "plataforma": "plataforma",
    "cliques": "cliques", "vendas": "vendas", "comissao": "comissao",
    "promotores": "promotores", "observacao": "observacao",
}


# ---------------- utilidades ----------------
def _sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", str(s or ""))
                   if not unicodedata.combining(c)).lower().strip()


def _limpo(s, limite=200):
    return re.sub(r"\s+", " ", str(s or "")).strip()[:limite]


def _numero(v, padrao=0.0):
    """Aceita 12, 12.5, 12,50 e 1.234,56 (formato brasileiro)."""
    if v is None or v == "":
        return padrao
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace("R$", "").replace(" ", "")
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return padrao


def _inteiro(v, padrao=0):
    return int(round(_numero(v, padrao)))


def _data_valida(s):
    s = _limpo(s, 20)
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return ""


def _hora_valida(s):
    m = re.match(r"^(\d{1,2})[:h](\d{2})?", _limpo(s, 10))
    if not m:
        m = re.match(r"^(\d{1,2})$", _limpo(s, 10))
        if not m:
            return ""
        h, mi = int(m.group(1)), 0
    else:
        h, mi = int(m.group(1)), int(m.group(2) or 0)
    if h > 23 or mi > 59:
        return ""
    return "%02d:%02d" % (h, mi)


def faixa_horario(hora):
    try:
        h = int(str(hora)[:2])
    except (ValueError, TypeError):
        return "sem horário"
    if h < 5:
        return "madrugada (0h–4h)"
    if h < 9:
        return "manhã cedo (5h–8h)"
    if h < 12:
        return "manhã (9h–11h)"
    if h < 15:
        return "almoço (12h–14h)"
    if h < 18:
        return "tarde (15h–17h)"
    if h < 21:
        return "noite (18h–20h)"
    return "noite tarde (21h–23h)"


def rotulo_amostra(n):
    if n < 3:
        return "amostra pequena — ainda não dá pra concluir"
    if n < 5:
        return "amostra curta — olhar com calma"
    return "amostra razoável"


# ---------------- memoria local ----------------
def _caminho(base):
    return os.path.join(base, ARQUIVO)


def carregar(base):
    try:
        with open(_caminho(base), encoding="utf-8-sig") as f:
            dados = json.load(f)
        regs = dados.get("registros") if isinstance(dados, dict) else None
        return [r for r in (regs or []) if isinstance(r, dict)]
    except Exception:
        return []


def _gravar(base, registros):
    destino = _caminho(base)
    tmp = destino + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"registros": registros}, f, ensure_ascii=False, indent=1)
    os.replace(tmp, destino)


def normalizar(d):
    """Um registro limpo ou (None, motivo)."""
    produto = _limpo(d.get("produto"), 160)
    if not produto:
        return None, "escreva o nome do produto"
    data = _data_valida(d.get("data")) or datetime.date.today().isoformat()
    hora = _hora_valida(d.get("hora"))
    publico = _sem_acento(d.get("publico")).replace(" ", "")
    publico = {"45+": "45mais", "45mais": "45mais", "gestante": "gestante",
               "bebe": "gestante", "mae": "gestante", "pet": "pet",
               "geral": "geral"}.get(publico, publico if publico in PUBLICOS else "geral")
    plataforma = _limpo(d.get("plataforma"), 40) or PLATAFORMAS[0]
    promotores = d.get("promotores")
    promotores = None if promotores in (None, "") else max(0, _inteiro(promotores))
    return {
        "id": _limpo(d.get("id"), 40) or uuid.uuid4().hex[:12],
        "produto": produto,
        "video": _limpo(d.get("video"), 200),
        "data": data,
        "hora": hora,
        "publico": publico,
        "gancho": _limpo(d.get("gancho"), 200),
        "plataforma": plataforma,
        "cliques": max(0, _inteiro(d.get("cliques"))),
        "vendas": max(0, _inteiro(d.get("vendas"))),
        "comissao": round(max(0.0, _numero(d.get("comissao"))), 2),
        "promotores": promotores,
        "observacao": _limpo(d.get("observacao"), 300),
    }, ""


def salvar(base, dados):
    reg, motivo = normalizar(dados or {})
    if reg is None:
        return {"erro": motivo}
    registros = carregar(base)
    for i, r in enumerate(registros):
        if r.get("id") == reg["id"]:
            registros[i] = reg
            _gravar(base, registros)
            return {"ok": True, "editado": True, "registro": reg}
    registros.append(reg)
    _gravar(base, registros)
    return {"ok": True, "editado": False, "registro": reg}


def apagar(base, rid):
    registros = carregar(base)
    novos = [r for r in registros if r.get("id") != rid]
    if len(novos) == len(registros):
        return {"erro": "registro não encontrado"}
    _gravar(base, novos)
    return {"ok": True}


def apagar_memoria(base):
    try:
        os.remove(_caminho(base))
    except OSError:
        pass
    return {"ok": True}


# ---------------- CSV simples ----------------
def exportar_csv(base):
    saida = io.StringIO()
    w = csv.writer(saida, delimiter=";")
    w.writerow([TITULOS_CSV[c] for c in CAMPOS_CSV])
    for r in sorted(carregar(base), key=lambda x: (x.get("data", ""), x.get("hora", ""))):
        w.writerow([("" if r.get(c) is None else
                     str(r.get(c)).replace(".", ",") if c == "comissao"
                     else r.get(c, "")) for c in CAMPOS_CSV])
    return "﻿" + saida.getvalue()  # BOM: Excel abre com acento certo


_ALIASES = {
    "produto": "produto", "nome": "produto", "nome do produto": "produto",
    "video": "video", "link": "video", "nome do video": "video",
    "data": "data", "dia": "data", "hora": "hora", "horario": "hora",
    "publico": "publico", "gancho": "gancho", "hook": "gancho",
    "plataforma": "plataforma", "cliques": "cliques", "clique": "cliques",
    "vendas": "vendas", "venda": "vendas", "pedidos": "vendas",
    "comissao": "comissao", "ganhos": "comissao", "ganho": "comissao",
    "promotores": "promotores", "promovendo": "promotores",
    "observacao": "observacao", "obs": "observacao", "nota": "observacao",
}


def importar_csv(base, texto):
    texto = str(texto or "").lstrip("﻿").strip()
    if not texto:
        return {"erro": "o arquivo está vazio"}
    primeira = texto.splitlines()[0]
    delimitador = ";" if primeira.count(";") >= primeira.count(",") else ","
    linhas = list(csv.reader(io.StringIO(texto), delimiter=delimitador))
    if len(linhas) < 2:
        return {"erro": "o CSV precisa da linha de títulos e pelo menos um registro"}
    cabecalho = [_ALIASES.get(_sem_acento(c), "") for c in linhas[0]]
    if "produto" not in cabecalho:
        return {"erro": "não achei a coluna 'produto' na primeira linha do CSV"}
    registros = carregar(base)
    importados, erros = 0, []
    for n, linha in enumerate(linhas[1:501], start=2):
        if not any(str(c).strip() for c in linha):
            continue
        d = {campo: linha[i] for i, campo in enumerate(cabecalho)
             if campo and i < len(linha)}
        reg, motivo = normalizar(d)
        if reg is None:
            erros.append("linha %d: %s" % (n, motivo))
            continue
        reg["id"] = uuid.uuid4().hex[:12]
        registros.append(reg)
        importados += 1
    if importados:
        _gravar(base, registros)
    return {"ok": True, "importados": importados, "erros": erros[:20]}


# ---------------- ranking honesto ----------------
def _agrupar(registros, chave):
    grupos = {}
    for r in registros:
        nome = chave(r)
        if not nome:
            continue
        g = grupos.setdefault(nome, {"nome": nome, "registros": 0, "cliques": 0,
                                     "vendas": 0, "comissao": 0.0})
        g["registros"] += 1
        g["cliques"] += r.get("cliques", 0)
        g["vendas"] += r.get("vendas", 0)
        g["comissao"] += r.get("comissao", 0.0)
    lista = list(grupos.values())
    for g in lista:
        g["comissao"] = round(g["comissao"], 2)
        g["conversao"] = round(100.0 * g["vendas"] / g["cliques"], 1) if g["cliques"] else None
        g["amostra"] = rotulo_amostra(g["registros"])
    lista.sort(key=lambda g: (-g["comissao"], -g["vendas"], -g["cliques"], g["nome"]))
    return lista


def ranking(registros):
    return {
        "gancho": _agrupar(registros, lambda r: _limpo(r.get("gancho")) or "(sem gancho anotado)"),
        "publico": _agrupar(registros, lambda r: PUBLICOS.get(r.get("publico"), "Geral")),
        "horario": _agrupar(registros, lambda r: faixa_horario(r.get("hora"))),
        "produto": _agrupar(registros, lambda r: _limpo(r.get("produto"))),
        "nota": ("Ordem por comissão somada dos seus registros. "
                 "Com amostra pequena é só um sinal, não uma conclusão."),
    }


# ---------------- saturacao (so sinais dele) ----------------
def _data_de(r):
    try:
        return datetime.date.fromisoformat(r.get("data") or "")
    except ValueError:
        return None


def alertas_saturacao(registros, hoje=None):
    hoje = hoje or datetime.date.today()
    alertas = []
    por_produto = {}
    for r in registros:
        por_produto.setdefault(_sem_acento(r.get("produto")), []).append(r)
    for regs in por_produto.values():
        regs = sorted(regs, key=lambda r: (r.get("data", ""), r.get("hora", "")))
        nome = regs[-1].get("produto")
        # sinal que ele mesmo registrou: muita gente promovendo
        prom = [r["promotores"] for r in regs if r.get("promotores") is not None]
        if prom and prom[-1] >= 20:
            alertas.append({
                "nivel": "atenção", "produto": nome,
                "texto": ("Você registrou %d promotores neste produto — muita gente "
                          "mostrando a mesma coisa. Vale variar o ângulo ou pensar "
                          "40 vezes antes de repetir." % prom[-1])})
        # repetiu muito em pouco tempo e a conversao caiu
        recentes = [r for r in regs if _data_de(r) and (hoje - _data_de(r)).days <= 14]
        if len(recentes) >= 4:
            metade = len(recentes) // 2
            antes, depois = recentes[:metade], recentes[metade:]
            ca = sum(r["cliques"] for r in antes)
            cd = sum(r["cliques"] for r in depois)
            va = sum(r["vendas"] for r in antes)
            vd = sum(r["vendas"] for r in depois)
            if ca >= 30 and cd >= 30 and va > 0 and (vd / cd) <= 0.5 * (va / ca):
                alertas.append({
                    "nivel": "atenção", "produto": nome,
                    "texto": ("Você postou este produto %d vezes em 14 dias e a "
                              "conversão caiu pela metade ou mais nos seus registros "
                              "(%d vendas em %d cliques, depois %d em %d). Pode ser "
                              "saturação do seu público — descanse o produto ou mude "
                              "o ângulo." % (len(recentes), va, ca, vd, cd))})
        # clique sem venda
        cliques = sum(r["cliques"] for r in regs)
        vendas = sum(r["vendas"] for r in regs)
        if cliques >= 100 and vendas == 0:
            alertas.append({
                "nivel": "olhar", "produto": nome,
                "texto": ("Nos seus registros são %d cliques e nenhuma venda neste "
                          "produto. Confira preço, avaliações e se o vídeo mostra o "
                          "produto idêntico à foto antes de insistir." % cliques)})
    # mesmo gancho repetido sem vender
    por_gancho = {}
    for r in registros:
        g = _sem_acento(r.get("gancho"))
        if g:
            por_gancho.setdefault(g, []).append(r)
    for regs in por_gancho.values():
        regs = sorted(regs, key=lambda r: (r.get("data", ""), r.get("hora", "")))
        recentes = [r for r in regs if _data_de(r) and (hoje - _data_de(r)).days <= 14]
        if len(recentes) >= 4 and sum(r["vendas"] for r in recentes[-3:]) == 0 \
                and sum(r["vendas"] for r in recentes) > 0:
            alertas.append({
                "nivel": "olhar", "produto": regs[-1].get("gancho"),
                "texto": ("O gancho “%s” apareceu %d vezes em 14 dias e as 3 últimas "
                          "não venderam nos seus registros. Troque as primeiras "
                          "palavras e a capa." % (regs[-1].get("gancho"), len(recentes)))})
    return alertas


# ---------------- proximo passo (do historico dele) ----------------
def sugestao(registros):
    if len(registros) < 3:
        return {
            "produto": "", "angulo": "", "publico": "geral", "horario": "",
            "porque": ("Ainda há só %d registro(s) seu(s). Registre pelo menos 3 "
                       "vídeos com cliques/vendas/comissão e a sugestão passa a sair "
                       "do seu histórico — sem inventar produto da moda."
                       % len(registros)),
            "confianca": rotulo_amostra(len(registros)),
        }
    rk = ranking(registros)
    saturados = {_sem_acento(a["produto"]) for a in alertas_saturacao(registros)
                 if a["nivel"] == "atenção"}
    produtos = [p for p in rk["produto"] if p["vendas"] > 0] or rk["produto"]
    escolhido = next((p for p in produtos if _sem_acento(p["nome"]) not in saturados),
                     produtos[0])
    regs = [r for r in registros if _sem_acento(r.get("produto")) == _sem_acento(escolhido["nome"])]
    melhor = max(regs, key=lambda r: (r.get("comissao", 0), r.get("vendas", 0),
                                      r.get("cliques", 0)))
    gancho = _limpo(melhor.get("gancho")) or "mostrar o produto grande e com calma"
    publico = melhor.get("publico") or "geral"
    horario = faixa_horario(melhor.get("hora"))
    variacao = ("Repetir o ângulo que já vendeu para você, mudando só um detalhe: "
                "a primeira foto (capa) ou as primeiras palavras.")
    if _sem_acento(escolhido["nome"]) in saturados:
        variacao = ("Este produto tem sinal de saturação nos seus registros: se for "
                    "repetir, mude o ângulo de verdade (outro uso, outro público) "
                    "ou descanse ele uns dias.")
    porque = ("Nos seus registros, “%s” somou %d venda(s) e R$ %s de comissão em "
              "%d vídeo(s); o melhor foi com o gancho “%s”, para %s, na faixa %s. "
              "É o seu histórico falando, não uma lista de fora."
              % (escolhido["nome"], escolhido["vendas"],
                 ("%.2f" % escolhido["comissao"]).replace(".", ","),
                 escolhido["registros"], gancho, PUBLICOS.get(publico, "Geral"), horario))
    return {
        "produto": escolhido["nome"],
        "angulo": "%s Gancho: “%s”." % (variacao, gancho),
        "publico": publico,
        "horario": horario,
        "porque": porque,
        "confianca": rotulo_amostra(escolhido["registros"]),
    }


def listar(base):
    registros = sorted(carregar(base),
                       key=lambda r: (r.get("data", ""), r.get("hora", "")),
                       reverse=True)
    return {
        "registros": registros,
        "resumo": {
            "registros": len(registros),
            "cliques": sum(r.get("cliques", 0) for r in registros),
            "vendas": sum(r.get("vendas", 0) for r in registros),
            "comissao": round(sum(r.get("comissao", 0.0) for r in registros), 2),
        },
        "ranking": ranking(registros),
        "alertas": alertas_saturacao(registros),
        "sugestao": sugestao(registros),
        "publicos": PUBLICOS,
        "plataformas": PLATAFORMAS,
        "nota": ("Tudo aqui sai só dos registros que você informou ou importou "
                 "neste PC. Nada é buscado na Shopee ou no Meta."),
    }
