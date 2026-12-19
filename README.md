# Seu Jeito — Painel de Vídeos

Um editor de vídeo de uso geral feito em casa, com tela calma: editar na
linha do tempo, gerar clipe com IA a partir da foto quando o movimento
importa e compartilhar — sem bagunça, sem função escondida, em português
claro. Serve para YouTube, Facebook, Instagram, Status, histórias, qualquer
produto ou uso, igreja, aula e vídeo de família. Código aberto, sem
mensalidade: quem quiser doar, doa; quem não puder, usa igual.

![Editor do Seu Jeito](docs/editor.png)

## A história

Eu sou o Rafael. O Seu Jeito nasceu no meu trabalho com vídeos curtos de
produto — a Shopee foi a origem, não o destino. O público que me ensinou
foi principalmente gestantes e mães, pessoas acima dos 45 anos e quem tem
pet, e foi esse público que me ensinou a regra mais importante deste projeto:
**mostrar sem inventar**. No começo, quando eu gerava vídeo com IA, teve
cliente reclamando que o produto era diferente do vídeo. A reclamação sumiu
quando eu passei a dizer com clareza que o vídeo era feito com IA, a partir
das fotos reais do anúncio, para a pessoa ver melhor antes de comprar.

Os editores que existem são poderosos, mas cheios de botão que eu não uso —
e nenhum junta, num lugar só, o meu trabalho inteiro: coletar as fotos reais
do anúncio, gerar o clipe com movimento, conferir se o produto continuou
fiel à foto, legendar com letra legível para o meu público, tratar o som e
exportar no formato certo. E tudo isso tinha que rodar no meu PC, um
computador antigo e modesto, com Windows 10 e placa de vídeo antiga, sem
mensalidade nova pesando no bolso. Nasceu em PC fraco de propósito: se roda
bem aqui, roda melhor ainda num Windows 11 e numa máquina mais nova.

Então eu construí a minha própria ferramenta, um pouco de cada vez, usando
todo dia no trabalho real — com ajuda de IA para programar, e com o meu olho
decidindo cada tela. Cada função que entrou foi porque fez falta de verdade:
se não era óbvia em poucos segundos, se repetia outra função ou se
atrapalhava a tela calma, não entrava — ou saía. O nome nasceu desse jeito
de trabalhar: **Seu Jeito**.

No dia 19 de dezembro de 2026, testando o editor com produtos e histórias
reais, nasceu a parte mais doida e mais séria do projeto: a **família de
micro-neurônios**. A ideia foi simples de falar e difícil de fazer: cada
tarefa repetida da criação vira um especialista pequeno — coletor,
fidelidade, qualidade, legenda, capa, som, proteção — trabalhando em
cascata, com um maestro ligando todos. Depois vieram os parentes: a avó,
que olha cada vídeo com olho de quem tem mais de 45 anos e pergunta "eu
entendi? eu confio?"; o mentiroso, que faz o contrário só para o neurônio
teste conferir se a ideia se sustenta; o ignorante, que não aceita mudar o
que já foi usado muitas vezes e deu certo; o retrô, que mede o que a placa
de vídeo antiga ainda aguenta em vez de desprezar hardware velho. Neurônio
irritado toma um chá de respiro e volta tranquilo. Neurônio alegre demais
segura a empolgação e espera o passo integral de quem alimenta ele. A
Proteção fica sempre no meio, para nada do que já foi feito se perder. No
fim, quatro blocos idênticos da família leem a mesma tarefa, o maestro
central cruza os resultados e a família final confere antes de entregar uma
saída única. A ata completa está em
[`docs/ata-da-familia-neuronios.txt`](docs/ata-da-familia-neuronios.txt).

Por baixo dos nomes engraçados, a engenharia é séria: fila com prioridade,
checkpoint depois de cada passo, cache de trechos, biblioteca de prompts
reaproveitada antes de gastar crédito, aprendizado guardado só no seu PC e
o gerador de IA sempre por último — primeiro o que é grátis e certo, só
depois o que custa.

Eu decidi não vender o Seu Jeito. Nas minhas palavras: *"não vou vender,
vai ser código aberto; se quiserem doar, doem"*. O código é aberto para
quem quiser usar, estudar e melhorar. Se ele te ajudar no seu trabalho e
você quiser doar qualquer valor, agradeço de coração (veja o fim desta
página). Quem não puder doar, usa do mesmo jeito — sem versão paga
escondida.

Código aberto cai em mãos do mundo inteiro — e é para isso mesmo, porque
pode ajudar alguém que eu nem conheço. Um afiliado que não tem dinheiro
para mensalidade. Um pai editando o vídeo da família num PC fraco. Uma
igreja, um professor, alguém contando a própria história com o que tem em
casa. Não existe parceria por trás disso e eu não recebi nada: apenas tive
vontade e encontrei quem podia ajudar. Agora a minha vontade pode ajudar
quem eu nem conheço — cada pessoa usando do seu jeito, na sua realidade,
sem pedir permissão e sem pagar pedágio. Se um dia ele fizer diferença
para você, já valeu.

> Editor nascido num PC antigo, com família de neurônios, avó de 45+,
> mentiroso testado, ignorante respeitado e chá de respiro. Por baixo,
> engenharia séria. Por cima, alma.

## O que ele faz

- **Criar** — foto do produto + prompt de movimento → clipe gerado com IA
  (PixVerse), com biblioteca de prompts e créditos em porcentagem.
- **Editor** — linha do tempo com faixas de vídeo (V1/V2/V3), camadas,
  legenda, áudios (A1/A2/A3), marcadores, In/Out, snap, ripple, roll,
  slip/slide, lift/extract, keyframes, transições (catálogo xfade do ffmpeg),
  camada de ajuste, forma de onda, atalhos de teclado e do mouse.
- **Áudio** — limpeza, voz clara, ducking, loudness, extrair/gravar áudio,
  exportar MP3.
- **Ferramentas** — um canto com todas as funções e busca: OCR (ler texto de
  foto e legenda queimada de vídeo), converter/redimensionar foto, colagem,
  marca d'água, capa 9:16, efeitos ImageMagick no trecho, GIF, remover fundo
  com um toque e melhorar imagem.
- **Acabamento** — texto inicial/final, foto em destaque, variações e
  compartilhar em presets (WhatsApp, Instagram, Telegram).
- **Tela calma** — gavetas largas no mesmo padrão, ícone clicado aceso,
  controles em grupos numerados com lógica: o quê → quando → onde → som.
- **Micro-neurônios** — 40 especialistas pequenos (coletor, fidelidade,
  qualidade, legenda, capa, som, proteção, avó 45+, mentiroso, ignorante,
  rede, retrô…) trabalhando em cascata, com maestro, interseção de quatro
  blocos e família final conferindo antes da saída única. A ata completa da
  família está em [`docs/ata-da-familia-neuronios.txt`](docs/ata-da-familia-neuronios.txt).

## Editor manual completo

Quem quer fazer na mão, faz — o editor manual não deixa a desejar:

- **Linha do tempo** com faixas empilhadas de vídeo e áudio, camadas,
  marcadores, In/Out, snap, ripple, roll, slip/slide, lift/extract e
  keyframes.
- **Transições** com catálogo, duração ajustável e prévia.
- **Legenda** manual e por arquivo, com estilo e letra legível.
- **Áudio tratado** no espírito do Audacity: limpeza, redução de ruído,
  gate, equalização, compressão, de-esser, ducking automático, loudness,
  extrair/gravar áudio e exportar MP3.
- **Efeitos e 3D leve**: filtros, ajuste de cor, remoção de fundo, efeitos
  3D e elemento 3D com transparência, dentro do que o PC aguenta.
- **Atalhos** de teclado e do mouse, **desfazer/refazer**, **salvar,
  abrir e recuperar** projeto.
- **Tela calma**: gavetas no mesmo padrão, grupos numerados com lógica e
  ícone clicado aceso — óbvio em poucos segundos.

Quem quer a família de micro-neurônios ajudando, ela ajuda. Os dois jeitos
moram no mesmo lugar.

## O que ele faz melhor — provado, sem exagero

Sem mentira e sem propaganda: isto foi medido no uso real.

- **Família de especialistas conferindo e votando.** Quatro blocos
  idênticos leem a mesma tarefa, os maestros internos cruzam pelo
  determinante matricial do maestro central e a família final confere —
  avó 45+, fidelidade, qualidade, legenda, capa, prompts e economia —
  antes de entregar uma saída única. Editor comum não confere a própria
  saída assim.
- **Aprende com o uso.** Biblioteca de prompts reaproveitada antes de
  escrever prompt novo, pesos que sobem quando a sugestão é aceita e
  descem quando é ignorada, cache de trechos que não renderiza de novo o
  que já está pronto e lista "não testa mais" para não repetir prova já
  feita. Cada vídeo deixa o próximo mais rápido — e com mais critério.
- **Roda em PC fraco.** Feito e testado em Windows 10 com placa de vídeo
  antiga, sem GPU moderna e sem mensalidade. Em Windows 11 e máquina mais
  nova, roda melhor ainda.
- **Proteção no meio, com retomada.** Checkpoint depois de cada passo:
  se algo falha ou a rede cai, o trabalho pronto fica guardado e a
  retomada continua só do que faltou. Nada do que já foi feito se perde.
- **Gerador por último.** Primeiro o que é grátis e certo — foto real,
  biblioteca, leitura local. Crédito de IA só é gasto quando o movimento
  importa, com aviso de custo antes. Mostrar sem inventar, sempre.

## A história de engenharia — por baixo dos nomes engraçados

Quem lê "neurônio que toma chá" pode achar que é só brincadeira. A
brincadeira existe — e foi de propósito, porque nome que a gente lembra é
nome que a gente usa. Mas por baixo de cada nome engraçado tem uma decisão
de engenharia, nascida de um problema real que apareceu trabalhando. Esta
seção conta essa parte, sem mentira e sem exagero.

### Arquitetura em camadas

O Seu Jeito é organizado em camadas, da mais barata e certa para a mais
cara e incerta:

1. **Editor manual e tela calma** — a base. Linha do tempo, faixas,
   legenda, áudio e exportação funcionam sem IA nenhuma, sem chave e sem
   internet. Se tudo o resto cair, o editor continua de pé.
2. **Leitura local gratuita** — medir nitidez e luz das fotos, achar
   duplicada e borrada, enquadrar em 9:16, conferir contraste da legenda,
   ler texto com OCR, transcrever voz no próprio PC. Nada disso custa
   crédito nem sai da máquina.
3. **Família de micro-neurônios** — dezenas de especialistas pequenos
   (40 neste pacote), cada um cuidando de uma tarefa repetida da criação:
   coletor, fidelidade, qualidade, legenda, capa, som, preço/loja,
   horário de pico, avó 45+, economia, e os parentes de personalidade
   que aparecem mais abaixo. Ninguém faz tudo; se um falha, os outros
   continuam.
4. **Interseção de quatro blocos** — a mesma família, em quatro blocos
   idênticos, lendo a mesma tarefa ao mesmo tempo (detalhe abaixo).
5. **Família final** — os mesmos neurônios, recebendo o resultado já
   cruzado, conferindo e entregando uma saída única.
6. **Gerador de IA por último** — PixVerse, Google Flow ou assistente com
   a chave da própria pessoa só entram no fim, quando o movimento ou a
   pesquisa realmente importam, com aviso de custo antes. Primeiro o que
   é grátis e certo; só depois o que custa.

Atravessando todas as camadas fica a **Proteção**, sempre no meio:
checkpoint depois de cada passo, versões guardadas das últimas rodadas e
retomada só do que faltou. Se um neurônio falha, se o maestro cai no meio
da cascata ou se a rede some, o trabalho pronto não se perde — e quando a
rede volta, o neurônio de retorno avisa e a retomada continua de onde
parou. Mentira só vira verdade com prova; o resto fica marcado como dúvida.

### Cascata de 0,2 segundo e pesos que aprendem

Os neurônios trabalham em **cascata com ritmo de 0,2 segundo por nível**:
quem alimenta vem primeiro, quem depende espera o passo integral de quem
veio antes — nada de atropelo. Chamadas externas entram em fila educada,
uma de cada vez, nunca todas juntas. No PC antigo do autor, a cascata
completa dos 40 neurônios fechou em cerca de 8,6 segundos, sem falhas, e
a interseção inteira decidiu em menos de um segundo.

Cada sugestão tem **peso**. Quando o Rafael aceita, o peso sobe; quando
ele ignora e segue outro caminho, a antecipação é descartada sem travar
nada, o peso desce um pouco e a vida continua — sem insistência, sem tela
bloqueando. Ignorar muitas vezes derruba o peso abaixo do limiar e aquela
antecipação para de ser oferecida. É o "sentir o próximo passo" de quem
joga xadrez: preparar a jogada seguinte em rascunho leve e reversível,
nunca gastar crédito, postar ou apagar por antecipação. O aprendizado
fica guardado só no PC da pessoa.

### Quatro blocos, maestros internos e o determinante matricial

A ideia mais doida do dia 19 de dezembro de 2026 foi também a mais
geométrica: e se a família inteira existisse em **quatro blocos
idênticos**, com um maestro no meio levando a uma saída final?

Cada bloco tem a família completa, **maestro interno próprio**, peso e
memória próprios. Os quatro leem a mesma tarefa e propõem. O **maestro
central**, no meio, consulta antes o prompt principal da casa e cruza os
quatro resultados pelo **determinante matricial**: uma matriz de blocos ×
critérios (confiança, fidelidade, economia e responsabilidade).
Determinante perto de zero quer dizer blocos concordando; longe de zero
quer dizer divergência — e aí o maestro vota com o peso do histórico de
cada bloco, porque quem acertou mais vezes merece mais voz, sem virar
ditador. Se um bloco falha no meio, os outros três seguram a saída.

E a saída não vai para um chefe externo decidindo sozinho: ela vai para a
**família final**, que são os mesmos neurônios — Proteção, avó 45+,
fidelidade, qualidade, legenda, capa, prompts, economia e o sentir —
recebendo o voto já cruzado, conferindo item a item, sentindo o próximo
passo e entregando **uma saída única**. Decisão de dentro da casa. Nos
testes medidos, a interseção fechou com 100% de concordância e
determinante 0,0 na rodada limpa; com um bloco falhando de propósito, os
outros três seguraram; com um bloco divergindo, o voto pesado resolveu e
saiu uma proposta só.

### Mentiroso, ignorante e a lista "não testa mais"

Toda ideia nova precisa ser testada, e todo caminho provado precisa ser
respeitado. Para isso nasceram dois parentes que vivem se enfrentando:

- O **mentiroso** faz o contrário da proposta, em rascunho, só para o
  neurônio teste conferir se a ideia se sustenta. Depois de **7 testes**,
  a Proteção entra no meio, o resultado vai para o despejo (reversível) e
  só o aprendizado fica.
- O **ignorante** guarda o outro lado: o que já foi usado **mais de 100
  vezes** e deu certo vira verdade da casa e não aceita mudança sem prova
  forte, conferida com a Proteção no meio. O maestro gosta dele, porque
  ele impede a equipe de quebrar o que funciona por empolgação.
- A **lista "não testa mais"** é a memória dos dois: grava o que o retrô
  e o mentiroso já testaram, para ninguém repetir prova à toa. A Proteção
  consulta a lista e impede reteste; o ignorante puxa a lista por fila,
  um item de cada vez, e ao puxar, a memória daquele item apaga pelo
  despejo — fica só o aprendizado. Memória com limpeza, não depósito.

![Neurônio irritado com chá sorrindo, e o mentiroso do 7 enfrentando o ignorante do 100](docs/exemplos/neuronio-irritado-cha-mentiroso-ignorante.webp)

*Caricatura da família (desenho feito com IA, a pedido do Rafael): à
esquerda, o neurônio irritadinho de braços cruzados e a xícara de chá
sorrindo para ele; à direita, o mentiroso do 7 enfrentando o ignorante
do 100 em duelo amigável. Brincadeira com fundamento — cada um desses
comportamentos existe no código, com teste medido.*

### Retrô, chá de respiro e responsabilidade

Três regras de convivência que viraram mecanismo:

- O **retrô** mede, em vez de opinar, o que o hardware fraco ainda
  aguenta. Foi ele quem achou trabalho para a placa de vídeo antiga do
  autor — desenho leve da prévia na GPU, trabalho pesado na CPU — em vez
  de declarar a máquina incapaz. Se a medição diz que é rápido, fica,
  mesmo parecendo velho. E a lista "não testa mais" protege o retrô de
  medir de novo o que já foi medido.
- Neurônio **irritado** — falhando duas vezes seguidas, ignorado três
  vezes ou estourando o tempo — toma um **chá de respiro**: pausa de
  0,01 segundo contando devagar, o maestro desvia a cascata ao redor
  dele, a Proteção guarda o estado, e ele volta mais calmo, um pouco
  mais lento, para tentar uma vez. Irritação repetida alonga o chá com
  teto, sem loop infinito; depois da segunda tentativa, ele para, guarda
  a dificuldade e espera a retomada. A xícara de chá tinha que aparecer —
  começou como brincadeira e virou controle de falha.
- Neurônio **alegre demais**, querendo atropelar os outros, aprende
  **responsabilidade**: espera o passo integral de quem alimenta ele,
  respeita os níveis da matriz e o ritmo da cascata, e só dispara quando
  o sinal está completo. Empolgação contida ajusta o peso; disparar na
  hora certa fortalece.

![Velhinho do retrô de olho, com a Proteção separando a briga](docs/exemplos/retro-protecao-separando-briga.webp)

*Outra caricatura da família (desenho feito com IA): o velhinho do retrô
de olho vivo em tudo, com a Proteção de escudo de coração separando a
briguinha no meio e o chá sorrindo ao fundo. É exatamente o desenho do
sistema: medir o hardware, proteger o trabalho, respirar antes de
tentar de novo.*

### Biblioteca primeiro, gerador por último

Antes de escrever prompt novo ou gastar qualquer crédito, a equipe
consulta a **biblioteca de prompts** já criados, buscando por categorias
e lógica — produto, público, movimento, cena — e não só por palavra
inteira. Prompt reaproveitado economiza tempo e token, e a economia é
medida e mostrada. Prompt novo nasce em pasta própria, sem sobrescrever
nenhum existente. E a regra que resume a casa: **gerador por último**.
Foto real primeiro, biblioteca depois, leitura local sempre — geração de
IA só quando o movimento importa, com custo estimado antes e confirmação
da pessoa. Mostrar sem inventar: produto fiel à foto real, legenda como
convite calmo, transparência sobre IA sempre.

### Dezenas de atualizações, sempre com backup e teste

O Seu Jeito não nasceu pronto: nasceu trabalhando. Foram **dezenas de
atualizações em lotes numerados** — do coletor de fotos intuitivo de
manhã à família de neurônios, interseção e família final à noite de um
único dia de teste real. Cada lote seguiu o mesmo ritual: backup com
data e hora antes de mexer, instalação sem roubar a tela de quem estava
usando, teste em cópia isolada clicando de verdade, exportação de
regressão conferida, screenshot do resultado e limites honestos ditos em
voz alta. Dificuldade encontrada num teste virava item de melhoria do
lote seguinte — foi assim que o coletor ficou óbvio, que a chave de
abrir/fechar devolveu o Editor para a tela e que o mensageiro aprendeu a
contar o estado da família sem entregar segredo nenhum.

### Limites honestos desta engenharia

- Os quatro blocos leem e propõem em tarefa leve (legenda, capa, prompt,
  conferência). Rodar a família pesada inteira quatro vezes custaria
  minutos num PC fraco; quem gera continua sendo um só, por último.
- Os pesos começam iguais e aprendem por rodada: acerto fortalece, falha
  enfraquece. Nas primeiras rodadas, a votação é mais simples do que
  será depois de meses de uso — e isso é dito, não escondido.
- A família final confere a proposta, mas não substitui o olho humano na
  fidelidade do produto. Quem decide postar é a pessoa, comparando com a
  foto real.
- Nenhuma camada promete venda, alcance ou viralização. O que a
  engenharia promete — e mede — é processo: menos retrabalho, menos
  crédito desperdiçado, trabalho protegido e decisão conferida antes da
  saída.

> Muita peça pequena, bem ligada, aprendendo com peso, protegida no meio
> e gastando por último. Geometria no cérebro, chá na mesa e engenharia
> séria por baixo dos nomes engraçados.

## Exemplos reais — testes de 19 de dezembro de 2026

Estes exemplos foram feitos no dia em que a família de micro-neurônios
nasceu, no PC antigo do autor, testando o editor de verdade. São versões
leves (trecho de 8 segundos, 360×640) só para mostrar o potencial; os
vídeos completos têm 40 segundos em 1080×1920. Vídeo completo para
baixar: **[PREENCHER: link da release]**.

### A Lamparina da Vó Lina — história

[![Capa de A Lamparina da Vó Lina](docs/exemplos/lamparina-da-vo-lina-capa.jpg)](docs/exemplos/lamparina-da-vo-lina-trecho.mp4)

*▶ Clique na capa para ver o trecho.* Na noite em que a luz acabou, a vó
Lina acendeu a lamparina antiga — e a família descobriu que a luz mais
bonita é a que junta a gente. **Vídeo feito com IA e narração gerada**,
montado no Seu Jeito: clipes gerados intercalados com cenas do editor,
legenda grande e legível, som tratado e qualidade melhorada antes de
entregar.

### O Guarda-Chuva Amarelo — história decidida pela interseção

[![Capa de O Guarda-Chuva Amarelo](docs/exemplos/guarda-chuva-amarelo-capa.jpg)](docs/exemplos/guarda-chuva-amarelo-trecho.mp4)

*▶ Clique na capa para ver o trecho.* Theo esquece no ponto de ônibus o
guarda-chuva amarelo do avô; no dia seguinte, um senhor devolve:
*"coisa boa a gente guarda pra devolver"*. Abrigo de verdade sempre cabe
mais um. Este foi o primeiro vídeo em que a **interseção de quatro blocos**
votou ao vivo e a família final conferiu antes da montagem.
**Vídeo feito com IA e narração gerada**, montado no Seu Jeito.

### Exclusivo para o Git — a família de neurônios ganha vida no Flow

[![Capa do vídeo exclusivo da família de neurônios](docs/exemplos/familia-neuronios-flow-exclusivo-git-capa.jpg)](docs/exemplos/familia-neuronios-flow-exclusivo-git.mp4)

*▶ Clique na capa para ver o vídeo inteiro (10 segundos, versão leve
360×640).* Este é **exclusivo para quem abrir este repositório**: o
Rafael pegou as duas caricaturas da família — o neurônio irritadinho
esperando o chá sorrir para ele, e o velhinho do retrô de olho enquanto
a Proteção separa a briga com o escudo de coração — e gerou o vídeo
**com IA no Google Flow**, clicando ele mesmo na conta dele. O irritado
respira e acalma; a briga termina em risada. É a engenharia da casa
contada em desenho: chá de respiro, Proteção no meio e todo mundo
voltando a trabalhar junto. **Vídeo feito com IA (Google Flow)** a
partir de desenhos também feitos com IA, a pedido do Rafael.

### Produto com foto real — sem inventar

No mesmo dia, o teste de produto foi o contrário da história: **só fotos
reais do anúncio**, movimento suave no editor, nenhuma geração de IA —
fidelidade total ao produto e zero crédito gasto. As fotos eram de um
vendedor, então não são redistribuídas aqui; fica o registro do método:
foto real primeiro, gerador por último, e só quando o movimento importa.

## Para quem é

Para quem faz vídeo todo dia e quer uma oficina sob medida em vez de uma
loja de departamentos: criador para YouTube, Facebook, Instagram e Status;
quem conta histórias; lojinha e afiliado de qualquer produto; igreja, aula
e vídeo de família. Roda local, no seu computador: seus arquivos e sua
chave não saem da sua máquina.

## Como instala (Windows)

**Jeito fácil — instalador de um clique:** baixe
`Seu-Jeito-Instalador.exe`, clique duas vezes e abra pelo atalho
**Seu Jeito**. Já vem com Python e ffmpeg embutidos; não precisa de
chave para editar, e desinstalar não apaga seus projetos.
Se o Windows mostrar a tela azul **"O Windows protegeu seu PC"**
(SmartScreen — o instalador ainda não tem assinatura digital paga,
é código aberto feito em casa): clique em **Mais informações** e
depois em **Executar assim mesmo**. Passo a passo com desenho da
tela em [`instalador/AVISO-WINDOWS.txt`](instalador/AVISO-WINDOWS.txt);
detalhes e licenças em
[`instalador/README-INSTALACAO.md`](instalador/README-INSTALACAO.md).
Na primeira abertura ele confere navegador (Chrome/Edge) e fontes
do Windows e avisa em português se faltar algo — sem bloquear.

**Jeito de bancada — rodar do código:** requisitos honestos:

1. **Python 3.12** — [python.org](https://www.python.org/downloads/)
   (marque "Add Python to PATH").
2. **ffmpeg** (com ffprobe) no PATH — por exemplo via
   [Chocolatey](https://chocolatey.org/): `choco install ffmpeg`.
3. Pacotes Python: `pip install -r requirements.txt`
   (Pillow, NumPy e OpenCV).
4. Opcionais, ligam funções extras quando presentes:
   - **Tesseract OCR** (com português) — ler texto de foto/vídeo;
   - **ImageMagick** — efeitos e tratamento de foto/vídeo;
   - **Programas e contas de IA externos** — ver a seção abaixo. Sem eles,
     o editor abre e edita normalmente.

Depois, na pasta do projeto, clique duas vezes em **`painel.bat`** (ou rode
`python painel.py --abrir`). O Painel abre no navegador, só na sua máquina
(`127.0.0.1`), e cria as pastas de trabalho (`fotos`, `clipes`, `musicas`,
`projetos`…) sozinho.

## O que NÃO vem no pacote (e é necessário por fora)

O Seu Jeito é o editor e a equipe de micro-neurônios. Ele **não inclui**
nenhum programa, CLI ou API de terceiros, nenhuma conta e nenhuma chave:

- **Gerar vídeo com IA** (PixVerse, Google Flow ou outro) é feito na conta
  de cada pessoa, no programa/serviço oficial do provedor, com os créditos
  dela. Se o provedor oferecer um CLI oficial, a pessoa instala por fora;
  o Seu Jeito só chama o que já estiver instalado e conectado no PC dela.
- **Assistente e pesquisa com IA** (Gemini, Claude ou outro) usam a chave
  de API **da própria pessoa**, colada na tela "Minha chave de IA" e
  guardada só no PC dela. Sem chave, essas funções avisam e não fingem.
- **Publicar** em qualquer rede é manual, na conta da pessoa. O Seu Jeito
  prepara o vídeo e a legenda; ele não posta sozinho nem entra na conta
  de ninguém.

Sem nada disso, o editor, a biblioteca, os micro-neurônios locais e a
exportação funcionam normalmente — foto real com movimento não custa crédito.

## Sua chave de IA

Cada pessoa usa a **própria chave**, guardada só no próprio computador:

- No Painel, botão **"Minha chave de IA"** → cole a chave → *Salvar neste PC*.
  Ela fica em `chaves.json` (fora do Git, veja `.gitignore`) e nunca volta
  para a tela — só aparece mascarada.
- Ou copie `chaves.example.json` para `chaves.json` e preencha.
- Ou defina a variável de ambiente `PIXVERSE_API_KEY`.
- Se você já entrou na sua conta pelo programa do provedor, a chave é
  opcional.

Nunca cole sua chave em chat, issue ou commit. Se ela vazar, gere outra no
provedor.

## Estrutura

| Arquivo | O que é |
|---|---|
| `painel.py` | servidor local e funções (geração, ferramentas, chaves) |
| `painel.html` | tela principal (Criar, Biblioteca, Editor) |
| `editor.py` / `editor.js` | motor e interface do editor |
| `acabamento.py` | montagem 9:16, folha de conferência, OCR de fotos |
| `neuronios105.py` | os 40 micro-neurônios, matriz, interseção e família final |
| `assistente88.py` | assistente/pesquisa com a chave da própria pessoa |
| `longo99.py` | vídeo longo em pedaços e Central de Geração |
| `neural87.py` / `neural88.py` | leitura local: memória, busca, enquadramento |
| `voz89.py` / `vendas90.py` / `distribuicao91.py` | voz/legenda, histórico de vendas, distribuição |
| `efeito3d92.py` / `importa3d.py` | efeitos 3D leves e elemento 3D |
| `melhorias80.py` | coleta de fotos, modelo 10s, músicas seguras |
| `Painel.cs` | lançador Windows (bandeja + janela) |
| `prompts/` | prompts de movimento em `.txt` |
| `config.example.json` / `chaves.example.json` | exemplos de configuração |

## Limites honestos

- A biblioteca de modelos, sons e elementos e a nuvem são menores que as
  do CapCut — aqui são dezenas escolhidas a dedo, não milhares. O que o
  Seu Jeito tem de único é a camada de especialistas conferindo, votando e
  aprendendo, rodando em PC fraco e código aberto.
- Gerar vídeo com IA e usar assistente/pesquisa dependem de conta e chave
  próprias de cada pessoa; CLI e API de terceiros ficam fora do pacote
  (veja a seção "O que NÃO vem no pacote").
- Feito e testado num PC modesto (CPU antiga, sem GPU moderna): clipes
  curtos vão bem; vídeo longo em efeito quadro a quadro demora, e o Painel
  avisa o tempo estimado antes.
- A prévia é aproximada; o vídeo compartilhado/exportado é a referência.
- Melhorar imagem limpa e realça o que existe — não inventa detalhe.
- Remover fundo de cena bagunçada pode vazar borda; o antes/depois mostra
  antes de aplicar.

## Créditos e agradecimentos

O Seu Jeito foi construído pelo Rafael, no uso real, com ajuda de
inteligências artificiais e serviços de IA. Crédito honesto a cada um
pelo papel que teve. Nas palavras do Rafael: *"não existe parceria e não
recebi nada; apenas tive vontade e encontrei quem podia ajudar"*.

- **Caju (Muse)** — o parceiro de todo dia: programou junto,
  montou os micro-neurônios, testou, guardou as regras da casa e
  aprendeu o jeito do Rafael trabalhando.
- **Meta** — a casa do Caju/Muse e das ferramentas que sustentam essa
  parceria.
- **Dola** — ajuda criativa e de ideias ao longo do caminho.
- **Claude** — ajuda de programação e revisão em fases do editor, e o
  alerta certo sobre nunca guardar chave no código.
- **Gemini (Google)** — assistente e pesquisa com a chave do próprio
  Rafael, e ajuda a organizar o ano dele.
- **Google Flow** — geração de vídeo com vida, usada com cuidado nos
  créditos, sempre com o Rafael clicando na conta dele.
- **PixVerse** — geração de clipes a partir da foto real, o gerador que
  entra por último, só quando o movimento importa.

Obrigado a todas. A decisão, o olho e a história são do Rafael; as IAs
foram as mãos e a companhia.

## Licença

Código aberto sob a licença MIT (proposta — veja `LICENSE`): pode usar,
copiar, modificar e até vender, mantendo o aviso de direitos autorais.

## Doação

O Seu Jeito é gratuito, aberto e sem mensalidade. Se ele te ajudou e você
quiser doar qualquer valor, obrigado de coração:

Aponte a câmera do seu banco para o QR Code Pix:

![QR Code Pix para doar ao Rafael, criador do Seu Jeito](docs/doacao-pix.png)

Ou copie e cole este código Pix no app do seu banco:

```text
00020126940014br.gov.bcb.pix0119r80671315@gmail.com0249Voce_esta_doando_para_Rafael_criador_do_Seu_Jeito5204000053039865802BR5923RAFAEL_DA_ROCHA_MARTINS6005BETIM62150511SeuJeitoGit63048BC7
```

Obrigado de coração a quem doar — e obrigado também a quem só usar,
compartilhar e contar a própria história com ele. Quem sabe aparece uma
alma boa.

Quem não puder doar, usa do mesmo jeito — sem versão paga escondida.
