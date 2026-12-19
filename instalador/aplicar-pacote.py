"""Ajustes do pacote instalável sobre a cópia do código vivo.

Roda SÓ na cópia de empacotamento (nunca na instalação viva):
1. Porta configurável por SEUJEITO_PORTA (padrão 8765, como hoje).
2. Dados do usuário fora da pasta do programa quando SEUJEITO_DADOS
   está definido (o lançador define %LOCALAPPDATA%\\SeuJeito).
   Sem a variável, o comportamento é o de hoje (dados junto do código),
   então o mesmo ajuste pode um dia entrar na viva sem mudar nada lá.
3. Pasta padrão de clipes dentro dos dados (antes: Vídeos\\PixVerse);
   quem já tem config.json continua com a pasta que escolheu.

Uso: python aplicar-pacote.py <pasta-da-copia>
Falha alto se alguma âncora não existir (código mudou: revisar).
"""
import os
import sys

pasta = sys.argv[1]
caminho = os.path.join(pasta, "painel.py")
with open(caminho, encoding="utf-8") as f:
    s = f.read()
original = s


def troca(velho, novo, vezes=1):
    global s
    n = s.count(velho)
    if n < vezes:
        raise SystemExit("ÂNCORA NÃO ACHADA (%d<%d): %r" % (n, vezes, velho[:90]))
    s = s.replace(velho, novo, vezes)


# 1+2) porta e pasta de dados
troca(
    'BASE = os.path.dirname(os.path.abspath(__file__))\nPORT = 8765',
    'BASE = os.path.dirname(os.path.abspath(__file__))\n'
    '# pacote instalável: dados fora do programa (desinstalar não apaga nada)\n'
    'DADOS = os.environ.get("SEUJEITO_DADOS") or BASE\n'
    'os.makedirs(DADOS, exist_ok=True)\n'
    'try:\n'
    '    PORT = int(os.environ.get("SEUJEITO_PORTA") or 8765)\n'
    'except ValueError:\n'
    '    PORT = 8765',
)

# pastas de trabalho e configuração -> DADOS
for nome in ("config.json", "miniaturas", "conferencia", "musicas",
             "musicas-seguras", "circulos", "projetos", "luts",
             "fotos", "prompts", "tratadas", "creditos-base.json"):
    troca('os.path.join(BASE, "%s")' % nome, 'os.path.join(DADOS, "%s")' % nome)

# 3) clipes padrão dentro dos dados
troca(
    '"clipes": os.path.join(os.path.expanduser("~"), "Videos", "PixVerse"),',
    '"clipes": os.path.join(DADOS, "clipes"),',
)

# módulos que recebem a pasta de dados (chaves, vendas, fila, memória…)
for velho, novo in [
    ("assistente88.carregar_chaves(BASE)", "assistente88.carregar_chaves(DADOS)"),
    ("assistente88.estado_chaves(BASE)", "assistente88.estado_chaves(DADOS)"),
    ("assistente88.gerar(BASE,", "assistente88.gerar(DADOS,"),
    ("vendas90.listar(BASE)", "vendas90.listar(DADOS)"),
    ("vendas90.exportar_csv(BASE)", "vendas90.exportar_csv(DADOS)"),
    ("vendas90.salvar(BASE,", "vendas90.salvar(DADOS,"),
    ("vendas90.apagar(BASE,", "vendas90.apagar(DADOS,"),
    ("vendas90.importar_csv(BASE,", "vendas90.importar_csv(DADOS,"),
    ("vendas90.apagar_memoria(BASE)", "vendas90.apagar_memoria(DADOS)"),
    ("distribuicao91.listar(BASE)", "distribuicao91.listar(DADOS)"),
    ("distribuicao91.gerar_pacote(BASE,", "distribuicao91.gerar_pacote(DADOS,"),
    ("distribuicao91.salvar_fila(BASE,", "distribuicao91.salvar_fila(DADOS,"),
    ("distribuicao91.marcar_postado(BASE,", "distribuicao91.marcar_postado(DADOS,"),
    ("distribuicao91.apagar(BASE,", "distribuicao91.apagar(DADOS,"),
    ("neural87.sugestao(BASE,", "neural87.sugestao(DADOS,"),
    ("neural87.buscar_midia(BASE,", "neural87.buscar_midia(DADOS,"),
    ("neural87.aprender(BASE,", "neural87.aprender(DADOS,"),
    ("neural87.apagar_memoria(BASE)", "neural87.apagar_memoria(DADOS)"),
    ("efeito3d92.iniciar(BASE,", "efeito3d92.iniciar(DADOS,"),
    ("efeito3d92.finalizar(BASE,", "efeito3d92.finalizar(DADOS,"),
    ("efeito3d92.cancelar(BASE,", "efeito3d92.cancelar(DADOS,"),
]:
    if velho in s:
        troca(velho, novo)
    else:
        print("aviso: chamada não encontrada (ok se o código mudou):", velho)

# chamadas com BASE em linha quebrada (chave, quadro 3D, Blender)
import re as _re
for funcao in ("assistente88.salvar_chave", "efeito3d92.quadro",
               "importa3d.iniciar_blender"):
    s, n = _re.subn(_re.escape(funcao) + r"\(\s*\n(\s*)BASE,",
                    funcao + "(\n\\1DADOS,", s)
    print(funcao, "-> DADOS:", n)

if s == original:
    raise SystemExit("nada mudou — revisar âncoras")
with open(caminho, "w", encoding="utf-8") as f:
    f.write(s)
print("pacote aplicado em", caminho)
# o que sobrou de BASE deve ser só código/tela (html, js, escolher-pasta)
for i, linha in enumerate(s.splitlines(), 1):
    if "BASE" in linha and "DADOS" not in linha:
        print("BASE restante %d: %s" % (i, linha.strip()[:130]))
