# Instalador do Seu Jeito (Windows, um clique)

O **Seu Jeito** (Painel de Vídeos) tem um instalador Windows único,
feito com [Inno Setup 6](https://jrsoftware.org/isinfo.php), para a
pessoa não precisar instalar Python nem ffmpeg antes.

## Para quem vai usar

1. Baixe `Seu-Jeito-Instalador.exe` e clique duas vezes.
2. Ele instala só para o seu usuário (não pede senha de administrador)
   em `%LOCALAPPDATA%\Programs\SeuJeito`, com atalho na área de
   trabalho (opcional) e no menu Iniciar.
3. Abra pelo atalho **Seu Jeito**. O editor abre **sem chave nenhuma**;
   a chave de IA só é pedida depois, na tela, se você quiser gerar
   clipe ou usar o assistente — e fica guardada só no seu PC.

Seus dados (projetos, fotos, clipes, músicas, prompts e a sua chave)
ficam em `%LOCALAPPDATA%\SeuJeito`, fora da pasta do programa.
**Desinstalar remove só o programa e não apaga seus dados.**

### Aviso do Windows (SmartScreen) — passo a passo

Ao abrir o instalador, pode aparecer uma tela azul assim:

```
+---------------------------------------------------+
|  O Windows protegeu seu PC                        |
|                                                   |
|  O Microsoft Defender SmartScreen impediu a       |
|  inicialização de um aplicativo não reconhecido.  |
|                                                   |
|  Mais informações          [ Não executar ]       |
+---------------------------------------------------+
```

Não é vírus: é o Windows dizendo "não conheço quem fez este
programa". Acontece porque o instalador ainda **não tem assinatura
digital paga** (o certificado custa dinheiro todo ano) e o Seu
Jeito é código aberto, feito em casa. Antivírus também pode
estranhar na primeira vez pelo mesmo motivo.

Se você baixou do lugar certo, um clique de cada vez:

1. Clique em **Mais informações** (texto pequeno, à esquerda).
2. A tela muda e aparece o nome do programa.
3. Clique em **Executar assim mesmo**.
4. Pronto: a instalação abre normal, em português.

Se não sabe de onde o arquivo veio, não execute: apague e baixe de
novo do lugar certo. Este passo a passo também vai dentro do
pacote (`AVISO-WINDOWS.txt`, com atalho no menu Iniciar em
"Seu Jeito → Aviso do Windows (se travar)") e no `LEIA-ME.txt`
mostrado ao fim da instalação. Assinar o instalador é um passo
futuro (certificado custa dinheiro por ano).

### Primeira abertura: navegador e fontes (avisa, não bloqueia)

Na primeira vez que abre, o lançador (`SeuJeito.cs`) confere:

- **Navegador** — procura Chrome e Edge (janela própria do Seu
  Jeito). Se não houver nenhum dos dois, mostra um aviso claro em
  português e abre no navegador padrão mesmo assim.
- **Fontes** — confere as fontes do Windows que o editor oferece
  (Arial, Segoe UI, Verdana, Tahoma, Calibri, Georgia, Impact,
  Comic Sans, Trebuchet, Consolas, Corbel, Cambria, Candara,
  Book Antiqua, Segoe Print, Ink Free). Se alguma faltar, o aviso
  diz quais e o editor usa uma fonte padrão no lugar.

O aviso aparece **uma vez só** (marca em
`%LOCALAPPDATA%\SeuJeito\.primeira-abertura-conferida`) e nunca
bloqueia o editor: OK e ele abre.

## O que vem dentro do pacote

| Peça | De onde | Licença |
|---|---|---|
| Código do Seu Jeito (`app/`) | este repositório | MIT |
| Python 3.12 embutido + Pillow + NumPy | python.org (embeddable oficial) e PyPI | PSF / HPND / BSD — textos em `LICENCAS/` do pacote |
| ffmpeg + ffprobe | build indicada pelo ffmpeg.org (gyan.dev), versão registrada em `LICENCAS/ffmpeg-LEIA-ME.txt` | **GPL** (build com libx264, que a exportação usa); texto completo e oferta de código-fonte em `LICENCAS/` |
| Lançador `SeuJeito.exe` | `SeuJeito.cs` desta pasta | MIT |

Por que o ffmpeg é o build GPL e não o LGPL: a exportação usa
`libx264` (e `libmp3lame`), e o build LGPL não traz o x264 — o vídeo
exportado quebraria. Em vez de esconder, o pacote inclui a licença
GPL completa e a oferta escrita do código-fonte correspondente.
O Seu Jeito só chama ffmpeg/ffprobe como programas separados; o
código dele continua MIT.

**Opcionais** (não vão no pacote; o editor abre e edita sem eles e a
tela avisa o que falta): Tesseract OCR, ImageMagick, Node.js +
PixVerse CLI (gerar clipe com IA) e Blender. Sem OpenCV, "remover
fundo" usa a cor das bordas e "melhorar imagem" usa o Pillow.

## Como o instalador é montado (para quem for gerar de novo)

Na máquina de montagem (Windows, com espaço em disco):

1. Copie o código vivo para `A:\SeuJeito-build\pacote\app\`
   (só os arquivos do programa — nunca `chaves.json`, `config.json`,
   projetos, mídia, backups ou perfil de navegador).
2. Rode `aplicar-pacote.py pacote\app` — ajustes só da cópia:
   porta por `SEUJEITO_PORTA`, dados fora do programa por
   `SEUJEITO_DADOS` (sem a variável, comportamento igual ao de hoje)
   e pasta padrão de clipes dentro dos dados.
3. Baixe das fontes oficiais para `A:\SeuJeito-build\downloads\`:
   Python embeddable (python.org), ffmpeg essentials (gyan.dev),
   rodas Pillow/NumPy (PyPI) e o Inno Setup 6 (jrsoftware.org /
   GitHub do projeto).
4. Rode `montar-pacote.py` — monta Python embutido + rodas,
   ffmpeg/ffprobe, licenças e faz a **varredura de segredos**
   (nenhuma chave/token/dado pessoal pode ir no pacote).
5. Compile o lançador: `csc /target:winexe /win32icon:SeuJeito.ico
   /r:System.Windows.Forms.dll /r:System.Drawing.dll SeuJeito.cs`
6. Compile o instalador: `ISCC.exe SeuJeito.iss`
   → `Seu-Jeito-Instalador.exe`.
7. Teste em pasta limpa simulada: `testar-instalador.py`
   (instala silencioso numa pasta de teste, sobe o servidor com o
   Python embutido numa porta separada, gera o modelo 10s com o
   ffmpeg embutido, desinstala e confirma que os dados sobrevivem).

Reconstruir só o lançador/LEIA-ME sem remontar o pacote: instale o
instalador atual silencioso numa pasta de trabalho (ela vira o
`pacote\` de novo, com app/Python/ffmpeg/licenças idênticos),
troque `SeuJeito.exe` (recompilado do `SeuJeito.cs`), `LEIA-ME.txt`
e `AVISO-WINDOWS.txt`, e compile o `SeuJeito.iss` apontando
`Pacote` para essa pasta. Guarde o instalador anterior com outro
nome antes de substituir, e rode `testar-instalador.py` no novo.

O instalador gerado **não vai para o Git** (é grande); ele fica na
máquina de montagem e é distribuído como arquivo/release. Na máquina
do autor: `A:\SeuJeito-build\Seu-Jeito-Instalador.exe`.

## O que só um PC limpo de verdade prova

O teste em pasta simulada prova instalação, abertura, exportação e
desinstalação preservando dados. Ele **não** prova, e só outro PC
(sem nada instalado) prova:

- o aviso exato do SmartScreen e a reação de cada antivírus;
- Windows sem Chrome (cai para o Edge/navegador padrão) e sem as
  fontes que o editor oferece (cai para fonte padrão);
- conta de usuário sem permissão nenhuma, pasta do usuário com
  acento/espaço, disco quase cheio;
- primeira abertura com firewall pedindo permissão (o servidor é
  só `127.0.0.1`, mas alguns antivírus perguntam mesmo assim).

## Doação

O Seu Jeito é gratuito e aberto. Se ele te ajudar e você quiser
doar qualquer valor, obrigado de coração:

> **[PREENCHER: link de doação ou chave Pix do autor]**
