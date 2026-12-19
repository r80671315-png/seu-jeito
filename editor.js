/* Editor (fase 3): linha do tempo, aparar, dividir, velocidade, proporções, camadas, filtros, efeitos, volume, música, legendas, desfazer/refazer, projetos, prévia e exportar. */
(() => {
  'use strict';
  const raiz = document.getElementById('editor-raiz');
  const det = document.getElementById('det-editor');
  if (!raiz || !det) return;

  const ASPECTOS = [['9:16', 'Vertical 9:16 (Reels, TikTok, Shopee)'], ['1:1', 'Quadrado 1:1'], ['4:5', 'Feed vertical 4:5'], ['16:9', 'Horizontal 16:9 (YouTube)'],
    ['4:3', '4:3'], ['2:1', '2:1'], ['3:4', '3:4'], ['3:2', '3:2'], ['2:3', '2:3'], ['1:2', '1:2'], ['5:4', '5:4'], ['21:9', 'Cinema 21:9']];
  const VELS = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4];
  const TAM = {'1:1': [1080, 1080], '4:5': [1080, 1350], '9:16': [1080, 1920], '16:9': [1920, 1080], '4:3': [1440, 1080], '2:1': [2160, 1080],
    '3:4': [1080, 1440], '3:2': [1620, 1080], '2:3': [1080, 1620], '1:2': [1080, 2160], '5:4': [1350, 1080], '21:9': [2520, 1080]};
  const REL = {topo: [0.5, 0.135], centro: [0.5, 0.5], base: [0.5, 0.8125], 'esq-topo': [0.25, 0.17], 'dir-topo': [0.75, 0.17], 'esq-base': [0.25, 0.78], 'dir-base': [0.75, 0.78]};
  const POS = [['topo', 'Topo'], ['centro', 'Centro'], ['base', 'Base'], ['esq-topo', 'Esquerda em cima'], ['dir-topo', 'Direita em cima'], ['esq-base', 'Esquerda embaixo'], ['dir-base', 'Direita embaixo'], ['personalizado', 'Personalizada (X/Y em %)']];
  const TIPOS = {texto: 'Texto', balao: 'Balão', forma: 'Forma', foto: 'Foto', pip: 'PiP'};
  const COR_CAM = {texto: '#0ea5e9', balao: '#d97706', forma: '#059669', foto: '#db2777', pip: '#7c3aed'};
  const PADRAO_CAM = {
    texto: {texto: 'Seu texto', tam: 90, cor_texto: '#ffffff', contorno: '#000000', espessura: 4, pos: 'base', fonte: 'arial'},
    balao: {texto: 'Olá!', tam: 60, cor_texto: '#000000', enche: '#ffffff', contorno: '#000000', espessura: 4, ponta: 'baixo-esq', redondo: 40, pos: 'topo', fonte: 'arial'},
    forma: {forma: 'retangulo', texto: '', tam: 300, enche: '#e91e63', cor_texto: '#ffffff', contorno: '#ffffff', espessura: 4, redondo: 32, pos: 'dir-topo', fonte: 'arial'},
    foto: {foto: '', tam: 340, redondo: 32, contorno: '#ffffff', espessura: 6, pos: 'centro'},
    pip: {clip: '', ini: 0, fim: 4, vel: 1, tam: 340, redondo: 32, contorno: '#ffffff', espessura: 4, pos: 'dir-base', som: false, vol: 100}
  };
  const POSL = {topo: 0.16, meio: 0.5, base: 0.70};
  const AUDIO0 = {alvo: 'voz', ruido: false, ruido_nivel: 'medio', silencio: false, silencio_de: 1.5,
    silencio_para: 0.4, fades: false, fade_ms: 250, eq: false, comp: false, deesser: false, gate: false,
    ducking: false, duck_nivel: 'medio', loudness: true, mp3_kbps: 192, mp3_fonte: 'final'};
  const ESTILO0 = {tam: 80, cor: '#ffffff', contorno: '#000000', esp: 6, caixa: true, cor_caixa: '#000000', op_caixa: 55, pos: 'base', dy: 0, larg: 84, negrito: true, anim: 'nenhuma', fonte: 'arial'};
  const E = {segs: [], info: {}, sel: -1, t: 0, tocando: false, pps: 60, aspecto: '9:16', modo: 'borrar', seg: -1, ultimo: 0,
    camadas: [], selCam: -1, imgs: new Map(), pips: new Map(), n: 0, lista: [], fotos: [], musica: '', musIni: 0, musFim: null, musPecas: null, selMus: false, selPeca: 0, audioCfg: {...AUDIO0}, mvol: 40, qual: 'normal', fxAberto: false, ajuste: 'brilho',
    legendas: [], selLeg: -1, transSel: 1, estiloLeg: {...ESTILO0}, guias: false, imgsLeg: new Map(),
    marcadores: [], entrada: null, saida: null, ajustesFaixa: [], selAj: -1,
    faixas: {video: true, v2: true, v3: true, voz: true, legenda: true, audio: true, a3: true, camadas: true},
    audios3: [], selA3: -1, musicasLista: [],
    snap: true, ripple: false, travadas: {}, solo: {}, destino: 'video', selGrupo: [], luts: [], ondas: new Map(),
    hist: [], refaz: [], ultimo: null, salvo: null, nomeProj: '', apagando: ''};
  let el = {}, vid = null, vidT = null, ctx = null;
  const FX0 = {brilho: 0, contraste: 1, sat: 1, blur: 0, nitidez: 0, contraluz: 0, pb: false, sepia: false, vinheta: false, efeito: 'nenhum', vol: 100,
    negativo: 0, verde: 0, magenta: 0, rose: 0, vermelho: 0, pixel: 0};  // lote 93: efeitos (0 = desligado)
  /* ganhos de cor dos efeitos, os MESMOS do export (editor.py _visual) */
  const ganhosCor93 = s => [(1 + 0.45 * (s.vermelho || 0)) * (1 + 0.35 * (s.magenta || 0)) * (1 + 0.30 * (s.rose || 0)) * (1 - 0.45 * (s.verde || 0)), (1 + 0.35 * (s.verde || 0)) * (1 - 0.45 * (s.magenta || 0)) * (1 - 0.15 * (s.rose || 0)) * (1 - 0.35 * (s.vermelho || 0)), (1 + 0.35 * (s.magenta || 0)) * (1 + 0.10 * (s.rose || 0)) * (1 - 0.45 * (s.verde || 0)) * (1 - 0.35 * (s.vermelho || 0))];
  /* ajuste-unico96: UMA coluna Ajuste ao lado da previa para os DOIS
     escopos - trecho selecionado ou camada sobre os trechos. O titulo
     em cima da coluna diz onde o ajuste esta valendo. Mesmos campos
     FX0 (trecho) e AJF0 (camada); intensidade no controle vertical. */
  const AJUSTES = [
    ['brilho', 'Brilho', -0.5, 0.5, 0.05, '☀'],
    ['contraste', 'Contraste', 0.5, 2, 0.05, '◐'],
    ['sat', 'Saturação', 0, 3, 0.1, '💧'],
    ['sepia', 'Sépia', 0, 1, 1, '▦'],
    ['contraluz', 'Contra a luz', 0, 1, 0.05, '✦'],
    ['blur', 'Borrado', 0, 20, 0.5, '◍'],
    ['nitidez', 'Nitidez', 0, 2, 0.1, '◇'],
    ['pb', 'Preto e branco', 0, 1, 1, '◧'],
    ['vinheta', 'Vinheta', 0, 1, 1, '♥'],
    ['negativo', 'Negativo', 0, 1, 0.05, '◩'],
    ['verde', 'Verde', 0, 1, 0.05, '🟢'],
    ['pixel', 'Pixelado', 0, 30, 1, '⣿'],
    ['vermelho', 'Vermelho', 0, 1, 0.05, '🔴'],
    ['rose', 'Rosé', 0, 1, 0.05, '🌸'],
    ['magenta', 'Magenta', 0, 1, 0.05, '🟪']];
  const AJ_BOOL = {sepia: 1, pb: 1, vinheta: 1};
  const PRESETS = {nenhum: {}, pb: {pb: true}, sepia: {sepia: true}, vivido: {sat: 1.5, contraste: 1.1}, fosco: {sat: 0.7, contraste: 0.9, brilho: 0.05},
    dramatico: {contraste: 1.3, sat: 1.2, brilho: -0.05, vinheta: true}, sonhador: {blur: 1.5, brilho: 0.05, sat: 1.1}};

  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const fmt = s => `${Math.floor(s / 60)}:${(s % 60).toFixed(1).padStart(4, '0')}`;
  const fmtTC = s => { s = Math.max(0, s || 0); const q = Math.floor((s % 1) * 30);
    return [Math.floor(s / 3600), Math.floor(s / 60) % 60, Math.floor(s) % 60, q]
      .map(v => String(v).padStart(2, '0')).join(':'); };  // horas:min:seg:quadros (30 quadros/s)
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const dur = s => s.buraco ? (s.durGap || 1) : (s.fim - s.ini) / s.vel;
  const faixaEfetiva = k => { const algumSolo = Object.values(E.solo || {}).some(Boolean);
    return !!E.faixas[k] && (!algumSolo || !!E.solo[k]); };
  const podeEditar = k => { if (E.travadas && E.travadas[k]) {
      aviso('Faixa travada — botão direito no chip da faixa para destravar.', true); return false; } return true; };
  /* transicao entre trechos: guardada no trecho que entra; os dois se sobrepoem
     pela duracao dela, entao o video final encolhe esse tanto (como no CapCut) */
  const TRANSICOES = [["corte", "Corte seco (sem transição)"], ["fade", "Suave — dissolver (fade)"], ["deslizar", "Deslizar para a esquerda (slideleft)"], ["zoom", "Zoom suave (zoomin)"], ["desfocar", "Desfocar (hblur)"]];
  /* catalogo completo do xfade do ffmpeg: favoritos acima, as outras 54
     agrupadas por familia; o valor guardado e o nome xfade real */
  const CATALOGO_TRANS = [["Fades e dissoluções", [["fadefast", "Dissolver rápido (fadefast)"], ["fadeslow", "Dissolver lento (fadeslow)"], ["fadeblack", "Dissolver para o preto (fadeblack)"], ["fadewhite", "Dissolver para o branco (fadewhite)"], ["fadegrays", "Dissolver para cinza (fadegrays)"], ["dissolve", "Dissolver granulado (dissolve)"], ["distance", "Dissolver pelas cores (distance)"]]], ["Varreduras", [["wipeleft", "Varredura para a esquerda (wipeleft)"], ["wiperight", "Varredura para a direita (wiperight)"], ["wipeup", "Varredura para cima (wipeup)"], ["wipedown", "Varredura para baixo (wipedown)"], ["wipetl", "Varredura do canto superior esquerdo (wipetl)"], ["wipetr", "Varredura do canto superior direito (wipetr)"], ["wipebl", "Varredura do canto inferior esquerdo (wipebl)"], ["wipebr", "Varredura do canto inferior direito (wipebr)"], ["diagtl", "Diagonal do canto superior esquerdo (diagtl)"], ["diagtr", "Diagonal do canto superior direito (diagtr)"], ["diagbl", "Diagonal do canto inferior esquerdo (diagbl)"], ["diagbr", "Diagonal do canto inferior direito (diagbr)"], ["smoothleft", "Varredura suave para a esquerda (smoothleft)"], ["smoothright", "Varredura suave para a direita (smoothright)"], ["smoothup", "Varredura suave para cima (smoothup)"], ["smoothdown", "Varredura suave para baixo (smoothdown)"]]], ["Deslizar, cobrir e revelar", [["slideright", "Deslizar para a direita (slideright)"], ["slideup", "Deslizar para cima (slideup)"], ["slidedown", "Deslizar para baixo (slidedown)"], ["coverleft", "Cobrir — esquerda (coverleft)"], ["coverright", "Cobrir — direita (coverright)"], ["coverup", "Cobrir — cima (coverup)"], ["coverdown", "Cobrir — baixo (coverdown)"], ["revealleft", "Revelar — esquerda (revealleft)"], ["revealright", "Revelar — direita (revealright)"], ["revealup", "Revelar — cima (revealup)"], ["revealdown", "Revelar — baixo (revealdown)"]]], ["Formas e aberturas", [["circleopen", "Abrir em círculo (circleopen)"], ["circleclose", "Fechar em círculo (circleclose)"], ["circlecrop", "Recorte circular (circlecrop)"], ["rectcrop", "Recorte retangular (rectcrop)"], ["horzopen", "Abrir na horizontal (horzopen)"], ["horzclose", "Fechar na horizontal (horzclose)"], ["vertopen", "Abrir na vertical (vertopen)"], ["vertclose", "Fechar na vertical (vertclose)"], ["radial", "Radial, estilo relógio (radial)"]]], ["Fatias, vento e especiais", [["hlslice", "Fatias horizontais para a esquerda (hlslice)"], ["hrslice", "Fatias horizontais para a direita (hrslice)"], ["vuslice", "Fatias verticais subindo (vuslice)"], ["vdslice", "Fatias verticais descendo (vdslice)"], ["hlwind", "Vento horizontal para a esquerda (hlwind)"], ["hrwind", "Vento horizontal para a direita (hrwind)"], ["vuwind", "Vento vertical subindo (vuwind)"], ["vdwind", "Vento vertical descendo (vdwind)"], ["squeezeh", "Apertar na horizontal (squeezeh)"], ["squeezev", "Apertar na vertical (squeezev)"], ["pixelize", "Pixelizar (pixelize)"]]]];
  const TRANS_TODAS = new Set([...TRANSICOES.map(([v]) => v), ...CATALOGO_TRANS.flatMap(([, itens]) => itens.map(([v]) => v))]);
  const rotuloTrans = s => { const v = s.trans || 'corte';
    const fav = TRANSICOES.find(([x]) => x === v); if (fav) return fav[1];
    for (const [, itens] of CATALOGO_TRANS) { const achou = itens.find(([x]) => x === v); if (achou) return achou[1]; }
    return TRANSICOES[0][1]; };
  const tdur = i => {
    if (i < 1 || i >= E.segs.length) return 0;
    const s = E.segs[i];
    if (!s.trans || s.trans === 'corte') return 0;
    const m = Math.min(dur(E.segs[i - 1]), dur(s)) * 0.9;
    return m < 0.15 ? 0 : clamp(s.trans_dur || 0.5, 0.1, Math.min(2, m));
  };
  const total = () => E.segs.reduce((a, s) => a + dur(s), 0) - E.segs.reduce((a, _, i) => a + tdur(i), 0);
  const inicio = i => E.segs.slice(0, i).reduce((a, s) => a + dur(s), 0) - E.segs.slice(0, i + 1).reduce((a, _, k) => a + tdur(k), 0);
  const musFimEfetivo = () => (E.musFim === null || E.musFim === undefined ? total() : clamp(E.musFim, E.musIni + 0.1, Math.max(E.musIni + 0.1, total())));
  const juncoes = () => E.segs.map(s => ({trans: s.trans || 'corte', trans_dur: s.trans_dur || 0.5}));
  const aplicarJuncoes = j => E.segs.forEach((s, i) => { const x = j[i] || {}; s.trans = i === 0 ? 'corte' : (x.trans || 'corte'); s.trans_dur = x.trans_dur || 0.5; });
  const juncaoEm = t => {
    for (let i = 1; i < E.segs.length; i++) { const td = tdur(i); if (td && t >= inicio(i) && t < inicio(i) + td) return {i, p: (t - inicio(i)) / td}; }
    return null;
  };
  const rotulo = s => s.buraco ? `Buraco · ${fmt(dur(s))}` : `${nome(s.clip)} · ${fmt(dur(s))}${s.vel !== 1 ? ' · ' + s.vel + 'x' : ''}`;
  const nome = f => { const m = f.match(/_(\d{13})/); return m ? new Date(+m[1]).toLocaleString('pt-BR', {day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit'}) : f.replace(/\.mp4$/, ''); };

  function aviso(msg, erro) {
    let t = document.getElementById('ed-aviso');
    if (!t) { t = document.createElement('div'); t.id = 'ed-aviso'; document.body.appendChild(t); }
    t.textContent = msg; t.className = erro ? 'erro' : ''; t.style.opacity = 1;
    clearTimeout(t._t); t._t = setTimeout(() => { t.style.opacity = 0; }, 3500);
  }

  const css = document.createElement('style');
  css.textContent = `
  #ed-aviso{position:fixed;left:50%;bottom:28px;transform:translateX(-50%);padding:12px 18px;border-radius:14px;background:#1d1b29;border:1px solid var(--p1,#8b5cf6);color:#fff;z-index:99;opacity:0;transition:opacity .2s;pointer-events:none}
  #ed-aviso.erro{border-color:#f87171}
  .ed small{color:var(--mute,#9a98ad)}
  .ed-lib{display:flex;gap:8px;overflow-x:auto;padding:6px 0 10px}
  .ed-lib button{flex:none;position:relative;width:62px;aspect-ratio:9/16;padding:0;overflow:hidden;background:#000;border:2px solid var(--line,#2a2838);border-radius:10px;cursor:pointer;box-shadow:none}
  .ed-lib img{width:100%;height:100%;object-fit:cover;display:block}
  .ed-lib b{position:absolute;right:3px;bottom:3px;width:20px;height:20px;border-radius:10px;background:var(--grad,#8b5cf6);font-size:15px;line-height:20px;text-align:center}
  .ed-meio{display:flex;gap:16px;flex-wrap:wrap;margin:6px 0}
  .ed-prev{flex:1 1 360px;display:flex;flex-direction:column;align-items:center;gap:8px}
  .ed-prev canvas{background:#000;border-radius:10px;max-width:100%}
  .ed-ctrl{display:flex;align-items:center;gap:12px}
  .ed-ctrl button{padding:6px 16px}
  .ed-insp{flex:1 1 300px;padding:12px;border:1px solid var(--line,#2a2838);border-radius:14px}
  /* reorganizar97: coluna da direita com inspetor, Adicionar e Acabamento na tela */
  .ed-lado{flex:1 1 360px;min-width:290px;display:flex;flex-direction:column;gap:10px}
  .ed-lado .ed-insp{flex:none}
  .ed-adicionar{padding:12px;border:1px solid var(--line,#2a2838);border-radius:14px}
  .ed-adicionar .titulo{font-size:16px}
  .ed-adicionar small{display:block;color:var(--mute,#9a98ad);margin:2px 0 4px}
  .ed-adicionar h4{margin:12px 0 6px;font-size:14px}
  .ed-adicionar .grade{display:flex;flex-wrap:wrap;gap:8px}
  .ed-adicionar .grade button{padding:10px 16px;font-size:15px;border-radius:14px}
  #ed-acabamento-lugar:empty{display:none}
  /* compactar98: meio em 3 colunas logicas, sem espaco nao util.
     1 previa+ajuste | 2 linha do tempo + video pronto | 3 inspetor,
     Adicionar e Acabamento em aba. A linha do tempo sobe. */
  .ed-meio{display:grid;grid-template-columns:450px minmax(340px,1fr) minmax(330px,1fr);gap:10px;align-items:start;justify-items:stretch}
  .ed-prev{flex:none}
  .ed-prev canvas{max-height:44vh}
  .ed-centro{display:flex;flex-direction:column;gap:10px;min-width:0}
  .ed-painel{padding:12px;border:1px solid var(--line,#2a2838);border-radius:14px}
  .ed-painel .titulo{font-size:16px}
  .ed-painel>small{display:block;color:var(--mute,#9a98ad);margin:2px 0 4px}
  .ed-painel h4{margin:10px 0 5px;font-size:13.5px}
  .ed-painel .grade{display:flex;flex-wrap:wrap;gap:6px}
  .ed-painel .grade button{padding:6px 12px;font-size:13.5px;border-radius:999px}
  .ed-painel .ed-faixas{display:block;margin:0}
  .ed-painel .ed-zoom-linha{margin-top:10px}
  .ed-painel .ed-barra{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:end;margin:6px 0 0}
  .ed-painel .ed-barra .field{min-width:0}
  .ed-painel .ed-barra select{width:100%;box-sizing:border-box}
  .ed-painel #ed-exp{grid-column:1/-1;padding:12px;font-size:15px}
  .ed-lado{flex:none;min-width:0}
  @media(max-width:1180px){.ed-meio{grid-template-columns:minmax(400px,auto) minmax(280px,1fr)}
    .ed-lado{grid-column:1/-1;flex-direction:row;flex-wrap:wrap}
    .ed-lado>*{flex:1 1 300px}}
  @media(max-width:760px){.ed-meio{grid-template-columns:1fr}}
  .ed-insp .row{margin:8px 0}
  .ed-barra{display:flex;flex-wrap:wrap;gap:12px;align-items:end;margin:10px 0}
  .ed-linha{position:relative;overflow-x:auto;border:1px solid var(--line,#2a2838);border-radius:14px;background:#0e0d16;user-select:none;touch-action:pan-x}
  .ed-corpo{position:relative;height:126px;min-width:100%}
  .ed-regua{position:absolute;left:0;top:0;right:0;height:26px;border-bottom:1px solid var(--line,#2a2838);cursor:pointer}
  .ed-regua span{position:absolute;top:6px;font-size:11px;color:var(--mute,#9a98ad);padding-left:4px;border-left:1px solid var(--line,#2a2838);height:20px}
  .ed-bloco{position:absolute;top:34px;height:80px;border-radius:10px;border:2px solid #3b3957;background:#25233a center/auto 100% repeat-x;cursor:grab;overflow:hidden;box-sizing:border-box}
  .ed-bloco.sel{border-color:var(--p1,#8b5cf6);box-shadow:0 0 0 2px rgba(139,92,246,.4)}
  .ed-bloco.arrastando{opacity:.75;z-index:5;cursor:grabbing}
  .ed-bloco span{position:absolute;left:12px;right:12px;bottom:4px;font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-shadow:0 1px 3px #000}
  .ed-h{position:absolute;top:0;bottom:0;width:10px;background:rgba(139,92,246,.85);cursor:ew-resize}
  .ed-h.esq{left:0}.ed-h.dir{right:0}
  .ed-juncao{position:absolute;top:74px;width:18px;height:18px;padding:0;border-radius:4px;background:#1d1b29;border:2px solid #a78bfa;box-shadow:none;transform:translate(-50%,-50%) rotate(45deg);cursor:pointer;z-index:7}
  .ed-juncao:hover{transform:translate(-50%,-50%) rotate(45deg) scale(1.18);filter:none}
  .ed-juncao.ativa{background:linear-gradient(135deg,#f472b6,#8b5cf6)}
  .ed-juncao.sel{border-color:#fff}
  .ed-trans-faixa{position:absolute;top:34px;height:80px;background:rgba(244,114,182,.20);border-left:3px solid rgba(244,114,182,.85);border-right:3px solid rgba(244,114,182,.85);box-sizing:border-box;z-index:4;cursor:ew-resize}
  .ed-trans-faixa .ed-h{width:12px;background:rgba(244,114,182,.55);z-index:2}
  .ed-mus{position:absolute;top:204px;height:24px;border-radius:7px;border:2px solid transparent;background:#0f766e;cursor:grab;overflow:hidden;box-sizing:border-box;font-size:11px;line-height:20px;padding:0 14px;white-space:nowrap;text-overflow:ellipsis;color:#fff;z-index:3}
  .ed-mus.sel{border-color:#fff}
  .ed-mus.arrastando{opacity:.75;z-index:5}
  .ed-mus .ed-h{width:10px;background:rgba(255,255,255,.55);z-index:2}
  .ed-cam .ed-h,.ed-lg .ed-h{width:10px;z-index:2}
  #ed-menu-juncao{position:fixed;z-index:80;min-width:230px;padding:10px;border-radius:16px;background:#1d1b29;border:1px solid rgba(167,139,250,.55);box-shadow:0 18px 50px rgba(0,0,0,.6);color:#fff}
  #ed-menu-juncao b{display:block;font-size:14px;margin:2px 4px 2px}
  #ed-menu-juncao small{display:block;color:var(--mute,#9a98ad);margin:0 4px 8px;font-size:12.5px}
  #ed-menu-juncao button{display:block;width:100%;text-align:left;margin:4px 0;padding:10px 12px;border-radius:12px;font-size:14.5px}
  #ed-menu-juncao button:disabled{opacity:.45;cursor:default}
  .ed-cursor{position:absolute;top:0;bottom:0;width:2px;background:#f43f5e;pointer-events:none;z-index:6}
  .ed-cursor::before{content:"";position:absolute;top:0;left:-5px;border:6px solid transparent;border-top-color:#f43f5e}
  .ed-cam{position:absolute;height:24px;border-radius:7px;border:2px solid transparent;cursor:grab;overflow:hidden;box-sizing:border-box;font-size:11px;line-height:20px;padding:0 12px;white-space:nowrap;text-overflow:ellipsis;color:#fff}
  .ed-cam.sel{border-color:#fff}
  .ed-cam.arrastando{opacity:.75;z-index:5}
  .ed-cam .ed-h{width:8px;background:rgba(255,255,255,.55)}
  .ed-insp input[type=color],.ed-lgp input[type=color]{height:38px;padding:2px}
  .ed-lgp{padding:6px 0}
  .ed-lgp textarea,.ed-insp textarea{width:100%;font:inherit;padding:10px;border-radius:12px;background:#0b0a12;color:inherit;border:1px solid var(--line,#2a2838)}
  .ed-lgp input[type=range]{width:100%;padding:0}
  .ed-lg{position:absolute;top:174px;height:26px;border-radius:7px;border:2px solid transparent;background:#ca8a04;cursor:grab;overflow:hidden;box-sizing:border-box;font-size:11px;line-height:22px;padding:0 12px;white-space:nowrap;text-overflow:ellipsis;color:#fff}
  .ed-lg.sel{border-color:#fff}
  .ed-lg.alerta{background:#b45309}
  .ed-lg.arrastando{opacity:.75;z-index:5}
  .ed-lg .ed-h{width:8px;background:rgba(255,255,255,.55)}
  .ed-proj{display:flex;flex-wrap:wrap;gap:10px;align-items:end;margin:10px 0}
  .ed-proj button:disabled{opacity:.45;cursor:default}
  .ed-proj small{align-self:center}
  #ed-recuperar{margin:6px 0}
  #ed-recuperar button{padding:6px 14px;font-size:14px}
  #ed-atalhos table{border-collapse:collapse;font-size:14px;margin-top:4px;width:100%}
  #ed-atalhos td{padding:4px 18px 4px 0;vertical-align:top}
  #ed-atalhos td:first-child{white-space:nowrap;width:230px}
  #ed-atalhos kbd{display:inline-block;padding:1px 8px;border:1px solid var(--line,#2a2838);border-radius:6px;background:#0b0a12;font:inherit;font-size:13px}
  #ed-atalhos h4{margin:14px 0 2px;font-size:15px}
  #ed-atalhos .atalhos-corpo{max-height:52vh;overflow:auto;padding-right:6px}
  #ed-atalhos-busca{width:min(420px,100%);margin-top:10px}
  .ed-avisos p{margin:4px 0;font-size:13px;color:#f59e0b}
  .ed-avisos p.ok{color:#34d399}
  .ed-insp .chk{display:flex;align-items:center;gap:8px;font-size:14px}
  .ed-insp .chk input{width:auto}
  .ed-inline{width:calc(100% - 16px);height:20px;margin:1px 8px;padding:0 6px;border:0;border-radius:5px;background:rgba(0,0,0,.28);color:#fff;font:inherit;font-size:11px;outline:none}
  .ed-inline:focus{background:rgba(0,0,0,.55);box-shadow:inset 0 0 0 1px #fff}
  .ed-lg .ed-inline{height:22px}
  .ed-estilo-unico{border:1px solid var(--line,#2a2838);border-radius:14px;padding:10px 12px;margin:10px 0}
  .ed-estilo-unico>b{display:block;margin-bottom:4px}
  .ed-grupo{border:1px solid var(--line,#2a2838);border-radius:14px;padding:10px 12px;margin:10px 0}
  .ed-grupo>b{display:block;margin-bottom:2px}
  .ed-grupo .row{margin:6px 0}
  .ed-grupo .calc{align-self:end;padding-bottom:10px;font-size:14px;color:var(--mute,#9a98ad)}
  .ed-grupo .calc b{color:inherit}
  .ed-insp input:disabled{opacity:.35}
  .ed-presets{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0}
  /* ajustes-previa: coluna de icones + Ajuste vertical, espaco compacto */
  .ed{gap:6px}
  .ed-meio{margin:2px 0;gap:10px;align-items:start}
  .ed-prev{flex-direction:row;align-items:stretch;justify-content:center;gap:10px;align-self:start}
  .ed-prev-centro{display:flex;flex-direction:column;align-items:center;gap:6px}
  .ed-prev canvas{max-height:50vh}
  .ed-ajustes-caixa{display:flex;flex-direction:column;gap:4px;align-self:center}
  #ed-ajuste-escopo{font-size:12.5px;font-weight:700;line-height:1.25;text-align:center;max-width:168px;padding:6px 8px;border-radius:12px;border:1px solid rgba(139,92,246,.55);background:rgba(139,92,246,.18)}
  #ed-ajuste-escopo.camada{border-color:rgba(249,115,22,.75);background:rgba(249,115,22,.20)}
  #ed-ajuste-escopo.nada{opacity:.65;font-weight:600}
  .ed-ajustes{display:flex;flex-direction:column;gap:1px;justify-content:center}
  .ed-ajustes button{display:flex;align-items:center;gap:7px;background:none;border:1px solid transparent;box-shadow:none;color:inherit;font-size:12.5px;padding:3.5px 9px;border-radius:12px;cursor:pointer;text-align:left;position:relative}
  .ed-ajustes button:hover{background:rgba(139,92,246,.16)}
  .ed-ajustes button.sel{border-color:var(--p1,#8b5cf6);background:rgba(139,92,246,.22)}
  .ed-ajustes button.ativo::after{content:"";position:absolute;right:5px;top:50%;width:6px;height:6px;border-radius:50%;background:#f472b6;transform:translateY(-50%)}
  .ed-ajustes .ic{font-size:17px;line-height:1;width:20px;text-align:center;flex:none}
  .ed-ajuste-vert{display:flex;flex-direction:column;align-items:center;gap:6px;justify-content:center;font-size:13px}
  .ed-ajuste-vert input[type=range]{writing-mode:vertical-lr;direction:rtl;width:28px;height:min(300px,42vh);padding:0}
  .ed-ajuste-vert .nome{color:var(--mute,#9a98ad);font-size:12px;text-align:center;max-width:74px}
  body #ed-audio-det{position:fixed;left:50%;top:50%;right:auto;z-index:60;transform:translate(-50%,calc(-50% - 10px));opacity:0;pointer-events:none;transition:opacity .22s ease;box-sizing:border-box;width:min(760px,92vw);max-width:calc(100vw - 24px);max-height:min(80vh,calc(100vh - 24px));overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;border-radius:26px;padding:24px;background:#12121b;border:1px solid rgba(139,92,246,.5);box-shadow:0 34px 90px rgba(0,0,0,.65);color:#fff}
  body #ed-audio-det.aberto{transform:translate(-50%,-50%);opacity:1;pointer-events:auto}
  body #ed-audio-det .gaveta-cabecalho{margin:0 0 12px}
  #ed-audio-det h4{margin:16px 0 4px;font-size:16px}
  #ed-audio-det small{display:block;font-size:13.5px;color:var(--mute,#9a98ad);margin:2px 0 8px}
  #ed-audio-det .ed-aud-lista{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
  #ed-audio-det .ed-aud-lista button{padding:10px 14px;border-radius:12px;font-size:14px;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  #ed-audio-det .ed-aud-lista button.sel{background:rgba(20,184,166,.30);box-shadow:inset 0 0 0 1px rgba(45,212,191,.9);color:#fff}
  #ed-audio-det .ed-aud-topo{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0}
  #ed-audio-det .ed-aud-topo button{width:100%;min-width:0;box-sizing:border-box;white-space:normal;overflow-wrap:break-word;text-align:center}
  #ed-audio-det .ed-aud-topo button.sel{background:rgba(20,184,166,.30);box-shadow:inset 0 0 0 1px rgba(45,212,191,.9);color:#fff}
  @media(max-width:640px){#ed-audio-det .ed-aud-topo{grid-template-columns:1fr}}
  #ed-audio-det .ed-aud-op{display:flex;gap:12px;align-items:flex-start;padding:10px 12px;border:1px solid var(--line,#2a2838);border-radius:14px;margin:8px 0}
  #ed-audio-det .ed-aud-op>label.chk{display:flex;gap:10px;align-items:flex-start;flex:1 1 auto;cursor:pointer;font-size:15px}
  #ed-audio-det .ed-aud-op input[type=checkbox]{width:20px;height:20px;flex:0 0 auto;margin-top:2px}
  #ed-audio-det .ed-aud-op small{margin:2px 0 0}
  #ed-audio-det .ed-aud-op .field{flex:0 0 150px}
  #ed-audio-det .row{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;align-items:end;margin:10px 0}
  #ed-audio-det select,#ed-audio-det input[type=number]{width:100%;box-sizing:border-box}
  #ed-audio-det button.sec{padding:12px 20px;font-size:15px;line-height:1.25;border-radius:14px}
  @media(max-width:640px){body #ed-audio-det{width:92vw;padding:18px}#ed-audio-det .ed-aud-op{flex-wrap:wrap}#ed-audio-det .ed-aud-op .field{flex:1 1 140px}}
  .ed-acoes{display:flex;flex-wrap:nowrap;gap:8px;align-items:center;width:100%}
  .ed-acoes button{display:grid;place-items:center;flex:1 1 0;min-width:0;max-width:72px;height:42px;padding:0;border-radius:14px}
  .ed-acoes svg{width:24px;height:24px}
  @media(max-width:700px){.ed-ajustes button span.rot{display:none}.ed-ajustes button{padding:6px}}
  /* lote 70: linha do tempo completa */
  .ed-faixas{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0 0}
  .ed-faixas small{margin-right:2px}
  .ed-faixas button{padding:6px 13px;font-size:13.5px;border-radius:999px}
  .ed-faixas button.off{opacity:.45;text-decoration:line-through}
  .ed-faixas .sep{width:1px;height:22px;background:var(--line,#2a2838)}
  #ed-menu-linha{position:fixed;z-index:82;min-width:240px;max-width:300px;padding:10px;border-radius:16px;background:#1d1b29;border:1px solid rgba(167,139,250,.55);box-shadow:0 18px 50px rgba(0,0,0,.6);color:#fff}
  #ed-menu-linha b{display:block;font-size:14px;margin:2px 4px 2px}
  #ed-menu-linha small{display:block;color:var(--mute,#9a98ad);margin:0 4px 8px;font-size:12.5px}
  #ed-menu-linha button{display:block;width:100%;text-align:left;margin:4px 0;padding:9px 12px;border-radius:12px;font-size:14.5px}
  #ed-menu-linha button:disabled{opacity:.45;cursor:default}
  #ed-menu-linha input[type=text]{width:100%;box-sizing:border-box;padding:10px;border-radius:10px;margin:4px 0;background:#0b0a12;color:#fff;border:1px solid var(--line,#2a2838);font:inherit}
  #ed-menu-linha .cores{display:flex;gap:8px;margin:6px 4px}
  #ed-menu-linha .cores button{width:30px;height:30px;padding:0;border-radius:50%;border:2px solid transparent}
  #ed-menu-linha .cores button.sel{border-color:#fff}
  .ed-marc{position:absolute;top:1px;width:14px;height:24px;margin-left:-7px;cursor:ew-resize;z-index:8;padding:0;background:none;border:0;box-shadow:none}
  .ed-marc i{display:block;width:11px;height:11px;margin:1px auto 0;border-radius:3px;transform:rotate(45deg);border:1.5px solid #fff}
  .ed-marc::after{content:"";position:absolute;left:50%;top:13px;bottom:-2px;width:2px;margin-left:-1px;background:inherit}
  .ed-inout{position:absolute;top:26px;bottom:0;background:rgba(52,211,153,.10);border-left:2px solid #34d399;border-right:2px solid #34d399;z-index:1;pointer-events:none}
  .ed-inout i{position:absolute;top:0;width:12px;height:18px;background:#34d399;color:#06281c;font-size:10px;font-weight:700;line-height:18px;text-align:center;pointer-events:auto;cursor:ew-resize;font-style:normal}
  .ed-inout .p-in{left:-2px;border-radius:0 0 6px 0}.ed-inout .p-out{right:-2px;border-radius:0 0 0 6px}
  .ed-ajf{position:absolute;height:24px;border-radius:7px;border:2px solid transparent;background:linear-gradient(90deg,#b45309,#d97706);cursor:grab;overflow:hidden;box-sizing:border-box;font-size:11px;line-height:20px;padding:0 12px;white-space:nowrap;text-overflow:ellipsis;color:#fff;z-index:3}
  .ed-ajf.sel{border-color:#fff}.ed-ajf.arrastando{opacity:.75;z-index:5}
  .ed-ajf .ed-h{width:10px;background:rgba(255,255,255,.55);z-index:2}
  .ed-corpo.sem-legenda .ed-lg,.ed-corpo.sem-audio .ed-mus,.ed-corpo.sem-camadas .ed-cam[data-faixa="camadas"],.ed-corpo.sem-v2 .ed-cam[data-faixa="v2"],.ed-corpo.sem-v3 .ed-cam[data-faixa="v3"],.ed-corpo.sem-a3 .ed-a3{opacity:.30}
  .ed-a3{position:absolute;top:232px;height:24px;border-radius:7px;border:2px solid transparent;background:#155e75;cursor:grab;overflow:hidden;box-sizing:border-box;font-size:11px;line-height:20px;padding:0 14px;white-space:nowrap;text-overflow:ellipsis;color:#fff;z-index:3}
  .ed-a3.sel{border-color:#fff}.ed-a3.arrastando{opacity:.75;z-index:5}
  .ed-a3 .ed-h{width:10px;background:rgba(255,255,255,.55);z-index:2}
  .ed-pista{position:absolute;left:0;right:0;height:26px;border-top:1px dashed rgba(255,255,255,.07);pointer-events:none}
  .ed-antes-depois{display:flex;gap:10px;margin:8px 0}
  .ed-antes-depois figure{margin:0;flex:1}
  .ed-antes-depois img{width:100%;border-radius:10px;display:block}
  .ed-antes-depois figcaption{font-size:12px;text-align:center;color:var(--mute,#9a98ad)}
  .ed-pista b{position:sticky;left:4px;font-size:10px;color:rgba(255,255,255,.45);background:rgba(14,13,22,.75);padding:1px 5px;border-radius:5px}
  .ed-linha.soltando{outline:2px dashed var(--p1,#8b5cf6);outline-offset:-6px}
  /* lote 71 */
  .ed-bloco.buraco{background:repeating-linear-gradient(45deg,#17151f 0 10px,#211e30 10px 20px);border-style:dashed}
  .ed-bloco.grupo{box-shadow:0 0 0 2px #34d399}
  .ed-onda{position:absolute;left:10px;right:10px;bottom:16px;height:22px;width:calc(100% - 20px);pointer-events:none;opacity:.85}
  .ed-mus .ed-onda{left:12px;right:12px;bottom:1px;height:20px;width:calc(100% - 24px);opacity:.55}
  .ed-guia-snap{position:absolute;top:0;bottom:0;width:2px;background:#34d399;z-index:9;pointer-events:none;display:none}
  .ed-faixas button.destino{outline:2px solid #34d399;outline-offset:1px}
  .ed-faixas button.solo{box-shadow:inset 0 0 0 2px #f59e0b}
  .ed-kf{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
  .ed-kf button{padding:5px 10px;font-size:12.5px;border-radius:999px}`;
  document.head.appendChild(css);

  async function api(url, opc) { try { return await (await fetch(url, opc)).json(); } catch { return {erro: 'sem resposta do painel'}; } }

  /* ---------------- montagem da tela ---------------- */
  function montar() {
    raiz.innerHTML = `<div class="ed">
      <small>Toque no <b>+</b> de um clipe (ou arraste da biblioteca) para colocá-lo na linha do tempo. Arraste as pontas roxas para aparar, o bloco para reordenar, <b>Alt+arrastar</b> desliza o conteúdo (slip) e <b>Shift+arrastar</b> empurra os vizinhos (slide). <b>Botão direito</b> num bloco abre o menu; clique duplo abre as configurações. <b>M</b> marca um ponto, <b>I</b>/<b>O</b> marcam entrada e saída, <b>Ctrl+roda</b> dá zoom. Arrastar <b>gruda</b> (snap) nas bordas, no cursor e nos marcadores. <b>Alt+arrastar o losango</b> ajusta o corte entre dois trechos (roll). Arrastar clipe da biblioteca <b>insere empurrando</b>; com <b>Shift</b> sobrescreve por cima e com <b>Alt</b> substitui o trecho mantendo a duração. Espaço toca/pausa, <b>S</b> divide no cursor, <b>Delete</b> remove fechando o buraco (extract) e <b>Shift+Delete</b> remove deixando buraco (lift).</small>
      <div class="ed-proj">
        <button type="button" class="sec" id="ed-undo" disabled title="Ctrl+Z">↶ Desfazer</button>
        <button type="button" class="sec" id="ed-redo" disabled title="Ctrl+Y">↷ Refazer</button>
        <label class="field">Nome do projeto<input id="ed-pnome" maxlength="60" placeholder="ex.: cinta gestante"></label>
        <button type="button" id="ed-psalvar" title="Ctrl+S">Salvar projeto</button>
        <label class="field">Projetos salvos<select id="ed-plista"></select></label>
        <button type="button" class="sec" id="ed-pabrir">Abrir</button>
        <button type="button" class="sec" id="ed-papagar">Apagar</button>
        <button type="button" class="sec" id="ed-pnovo">Novo projeto</button>
        <small id="ed-pstatus"></small>
      </div>
      <div id="ed-recuperar"></div>
      <details class="mais" id="ed-atalhos"><summary>Atalhos do teclado e do mouse</summary>
      <input type="search" id="ed-atalhos-busca" placeholder="Procurar um atalho… (ex.: marcador, zoom, buraco)">
      <div class="atalhos-corpo">
      <h4>Reprodução</h4><table>
        <tr><td><kbd>Espaço</kbd></td><td>tocar e pausar</td></tr>
        <tr><td><kbd>←</kbd> <kbd>→</kbd></td><td>mover o cursor 0,1 segundo para trás / para frente</td></tr>
        <tr><td><kbd>Shift</kbd>+<kbd>←</kbd> <kbd>Shift</kbd>+<kbd>→</kbd></td><td>mover o cursor 1 segundo de cada vez</td></tr>
        <tr><td><kbd>Home</kbd></td><td>voltar ao início do vídeo</td></tr>
        <tr><td><kbd>End</kbd></td><td>ir ao fim do vídeo</td></tr>
      </table>
      <h4>Linha do tempo</h4><table>
        <tr><td><kbd>M</kbd></td><td>marcador colorido no cursor (clique nele para voltar; botão direito para nota e cor)</td></tr>
        <tr><td><kbd>I</kbd></td><td>entrada (In) no cursor</td></tr>
        <tr><td><kbd>O</kbd></td><td>saída (Out) no cursor — tocando, ele volta sozinho para a entrada</td></tr>
        <tr><td><kbd>+</kbd> <kbd>−</kbd></td><td>zoom da linha do tempo (aproximar / afastar)</td></tr>
        <tr><td><kbd>?</kbd></td><td>abrir esta lista de atalhos</td></tr>
        <tr><td><kbd>Esc</kbd></td><td>tirar a seleção, fechar menu e fechar a gaveta aberta</td></tr>
      </table>
      <h4>Corte e trechos</h4><table>
        <tr><td><kbd>S</kbd></td><td>dividir o trecho no cursor (navalha)</td></tr>
        <tr><td><kbd>Delete</kbd> ou <kbd>Backspace</kbd></td><td>remover o selecionado fechando o buraco (extract) — vale para o grupo selecionado</td></tr>
        <tr><td><kbd>Shift</kbd>+<kbd>Delete</kbd> ou <kbd>Shift</kbd>+<kbd>Backspace</kbd></td><td>remover deixando buraco (lift: tela preta e silêncio no lugar)</td></tr>
        <tr><td><kbd>Ctrl</kbd>+<kbd>D</kbd></td><td>duplicar o selecionado — vale para o grupo selecionado</td></tr>
      </table>
      <h4>Camadas e legenda</h4><table>
        <tr><td><kbd>L</kbd></td><td>nova legenda no cursor</td></tr>
        <tr><td><kbd>T</kbd></td><td>novo texto no cursor</td></tr>
        <tr><td><kbd>Enter</kbd></td><td>confirmar o texto ou a legenda que você está escrevendo no bloco</td></tr>
      </table>
      <h4>Projeto</h4><table>
        <tr><td><kbd>Ctrl</kbd>+<kbd>S</kbd></td><td>salvar o projeto</td></tr>
        <tr><td><kbd>Enter</kbd> no nome</td><td>salvar o projeto com o nome digitado</td></tr>
        <tr><td><kbd>Ctrl</kbd>+<kbd>Z</kbd></td><td>desfazer</td></tr>
        <tr><td><kbd>Ctrl</kbd>+<kbd>Y</kbd> ou <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd></td><td>refazer</td></tr>
      </table>
      <h4>Mouse + tecla</h4><table>
        <tr><td>clique na régua</td><td>colocar o cursor naquele ponto</td></tr>
        <tr><td>arrastar bloco</td><td>mudar a ordem dos trechos (e mover camada, legenda, áudio e ajuste)</td></tr>
        <tr><td>arrastar as bordas</td><td>aparar o trecho, a camada, a legenda ou o áudio (trim)</td></tr>
        <tr><td>botão direito num bloco</td><td>menu: dividir, duplicar, mover, velocidade, filtro, transição, remover, selecionar daqui para frente/trás</td></tr>
        <tr><td>botão direito na régua</td><td>menu: marcador, In, Out, cortar fora do In–Out, nova legenda/texto/ajuste, zoom</td></tr>
        <tr><td>botão direito num chip de faixa</td><td>travar a faixa, solo (só ela) e definir o destino do item novo</td></tr>
        <tr><td>botão direito num marcador</td><td>nota, cor, ir para ele e remover</td></tr>
        <tr><td>clique duplo num trecho</td><td>abrir Filtros, efeito e volume</td></tr>
        <tr><td>clique duplo em camada/legenda</td><td>escrever direto no bloco</td></tr>
        <tr><td>clique duplo no áudio / marcador</td><td>abrir a gaveta Áudio / o menu do marcador</td></tr>
        <tr><td><kbd>Ctrl</kbd>+roda do mouse</td><td>zoom da linha do tempo onde o mouse está</td></tr>
        <tr><td><kbd>Shift</kbd>+clique num trecho</td><td>selecionar vários trechos (clique de novo tira da seleção)</td></tr>
        <tr><td><kbd>Alt</kbd>+arrastar trecho</td><td>slip: desliza o conteúdo, a duração e a posição ficam</td></tr>
        <tr><td><kbd>Shift</kbd>+arrastar trecho</td><td>slide: move o trecho empurrando os vizinhos, o total fica</td></tr>
        <tr><td><kbd>Alt</kbd>+arrastar borda ou losango</td><td>roll: ajusta o corte entre dois trechos, a duração total fica</td></tr>
        <tr><td>arrastar clipe da biblioteca</td><td>insert: insere na posição empurrando o resto para frente</td></tr>
        <tr><td><kbd>Shift</kbd>+soltar clipe</td><td>overwrite: coloca o clipe por cima do que já existe</td></tr>
        <tr><td><kbd>Alt</kbd>+soltar clipe</td><td>replace: substitui o trecho mantendo a duração</td></tr>
        <tr><td>arrastar marcador / alças I e O</td><td>mover o marcador e ajustar a entrada e a saída</td></tr>
        <tr><td>clique num chip de faixa</td><td>ligar / desligar a faixa na prévia e no vídeo final</td></tr>
        <tr><td>remover fundo / melhorar</td><td>no painel do trecho, do PiP ou da foto selecionada: um toque, com antes/depois</td></tr>
        <tr><td>faixas V2 / V3 / A3</td><td>vídeo ou foto empilhado por cima do V1 (V3 por cima do V2) e outro áudio com volume próprio — botões + Vídeo V2, + Vídeo V3 e + Áudio A3 no painel Adicionar ao vídeo, à direita da prévia</td></tr>
        <tr><td>Produto (FERRAMENTAS ou MÍDIA)</td><td>colar o link do produto para abrir o anúncio e coletar com um clique nos favoritos, links das fotos, Ctrl+V ou arrastar da página (fotos tratadas, original guardado), modelo Vídeo de produto 10s e legenda pronta; músicas seguras ficam na gaveta ÁUDIO</td></tr>
        <tr><td>clique no losango</td><td>menu da transição: remover ou trocar o efeito; arrastar as bordas muda a duração</td></tr>
        <tr><td>coluna Ajuste (ao lado da prévia)</td><td>um sistema só: clique num trecho = ajuste só dele; clique no bloco laranja (+ Ajuste sobre trechos, no painel Adicionar ao vídeo, cria a camada) = ajuste sobre os trechos embaixo dela. Brilho, contraste, saturação, sépia, contra a luz, borrado, nitidez, preto e branco, vinheta, negativo, verde, pixelado, vermelho, rosé e magenta, com intensidade no controle vertical; o título em cima da coluna mostra o escopo</td></tr>
        <tr><td>Menu do Seu Jeito (topo)</td><td>1 · Criar com ajuda: Assistente criativo e Minha chave de IA · 2 · Vender e postar: O que vende e Distribuir · 3 · Efeitos por cima do vídeo: Efeitos 3D e Elemento 3D · 4 · Créditos: Ver créditos — Esc ou o X fecha o menu</td></tr>
        <tr><td>Adicionar ao vídeo (à direita da prévia)</td><td>1 · Camadas sobre o vídeo: + Balão, + Forma, + Foto e + Ajuste sobre trechos · 2 · Faixas empilhadas: + Vídeo V2, + Vídeo V3 e + Áudio A3 — nasce no cursor; Acabamento fica logo abaixo, em aba que abre e fecha no título</td></tr>
      <tr><td>BIBLIOTECA PRONTA (barra do Editor)</td><td>1 · Modelos por público e objetivo (aplicam ao modelo 10s) · 2 · Fontes do Windows · 3 · Sons gerados no Painel, sem direitos de terceiros · 4 · Elementos desenhados aqui como camadas editáveis — busca no topo, Esc ou o X fecha</td></tr>
      </table>
      <p><small>Os atalhos de tecla valem com o Editor aberto e sem estar digitando num campo. Arrastar gruda (snap) nas bordas, no cursor e nos marcadores; aparar com o ripple ligado puxa o resto junto — os dois ligam e desligam no painel Linha do tempo, no meio da tela (3 · Ao arrastar).</small></p></div></details>
      <div class="ed-lib" id="ed-lib"></div>
      <div class="ed-meio">
        <div class="ed-prev">
          <div class="ed-ajustes-caixa"><div id="ed-ajuste-escopo" role="status">Ajuste deste trecho</div>
          <div class="ed-ajustes" id="ed-ajustes" role="group" aria-label="Ajuste: vale para o trecho selecionado ou para a camada sobre os trechos"></div></div>
          <div class="ed-prev-centro"><canvas id="ed-cv"></canvas>
            <div class="ed-ctrl"><button type="button" id="ed-play">▶ Tocar</button><span id="ed-tempo">0:00.0 / 0:00.0</span></div></div>
          <div class="ed-ajuste-vert"><label for="ed-ajuste">Ajuste</label>
            <input type="range" id="ed-ajuste" aria-label="Intensidade do ajuste selecionado">
            <span class="nome" id="ed-ajuste-nome">Brilho</span></div>
        </div>
        <div class="ed-centro">
          <div class="ed-painel" id="ed-painel-linha">
            <b class="titulo">Linha do tempo</b>
            <small>Controles das faixas, logo acima da linha.</small>
            <div class="ed-faixas" id="ed-faixas"></div>
            <label class="field ed-zoom-linha">Zoom da linha do tempo<input type="range" id="ed-zoom" min="15" max="200" value="60"></label>
          </div>
        </div>
        <div class="ed-lado">
          <div class="ed-insp" id="ed-insp"></div>
          <div class="ed-adicionar" id="ed-adicionar">
            <b class="titulo">Adicionar ao vídeo</b>
            <small>Nasce no cursor da linha do tempo. Depois é só arrastar o bloco.</small>
            <h4>1 · Camadas sobre o vídeo</h4>
            <div class="grade"><button type="button" class="sec" data-cam="balao">+ Balão</button><button type="button" class="sec" data-cam="forma">+ Forma</button><button type="button" class="sec" data-cam="foto">+ Foto</button><button type="button" class="sec" data-cam="ajuste" title="Ajuste sobre os trechos (camada): bloco na linha do tempo; cor e efeito na mesma coluna Ajuste ao lado da prévia">+ Ajuste sobre trechos</button></div>
            <h4>2 · Faixas empilhadas</h4>
            <div class="grade"><button type="button" class="sec" data-cam="v2" title="Vídeo ou foto na faixa V2, por cima do V1">+ Vídeo V2</button><button type="button" class="sec" data-cam="v3" title="Vídeo ou foto na faixa V3, por cima do V2">+ Vídeo V3</button><button type="button" class="sec" data-cam="a3" title="Outro áudio na faixa A3, com volume próprio">+ Áudio A3</button></div>
          </div>
          <div id="ed-acabamento-lugar"></div>
        </div>
      </div>
      <div id="ed-leg-det" class="gaveta-legenda">
        <div class="gaveta-cabecalho"><h3>Legenda</h3>
          <button type="button" class="sec gaveta-x" id="ed-leg-fechar" title="Fechar" aria-label="Fechar">✕</button></div>
        <div class="ed-lgp">
        <h4>1 · Criar legendas</h4>
        <div class="row"><button type="button" class="sec" data-leg="nova">+ Legenda no cursor</button>
          <button type="button" class="sec" data-leg="srt">Importar arquivo .srt (substitui as atuais)</button><input type="file" id="ed-srt" accept=".srt,.vtt,text/plain" hidden>
          <button type="button" class="sec" data-leg="limpar">Remover todas</button>
          <label class="chk"><input type="checkbox" id="ed-guias"> Guias Shopee/Instagram (área segura)</label></div>
        <h4>2 · Legenda pela voz</h4>
        <small>Usa a narração do bloco verde (grave em <b>GRAVAR ÁUDIO</b> ou procure em <b>ÁUDIO</b>). Cole abaixo o texto que você falou — uma frase por linha — e o painel encaixa cada frase nas pausas da gravação. Sem texto, ele transcreve neste PC com o modelo Whisper que já está aqui (nada é baixado nem cobrado; cerca de 12 segundos por minuto de áudio). Se um dia o modelo sair da pasta modelos, ele volta a pedir o texto colado. Depois é só conferir: texto e tempos ficam editáveis, no estilo grande para 45+.</small>
        <textarea id="ed-leg-voz-txt" rows="3" placeholder="Cole aqui o texto falado, uma frase por linha"></textarea>
        <div class="row"><button type="button" data-leg="voz">Criar legenda da voz</button>
          <small id="ed-leg-voz-status"></small></div>
        <h4>3 · Digitar o texto e distribuir no tempo</h4>
          <small>Uma legenda por linha. O painel divide o tempo conforme o tamanho de cada frase; depois você ajusta na linha do tempo.</small>
          <textarea id="ed-leg-txt" rows="4" placeholder="Alivie a dor nas costas na gravidez&#10;Cinta com apoio firme e macio&#10;Peça o seu tamanho"></textarea>
          <div class="row"><label class="field">Começa em (s)<input type="number" id="ed-leg-de" value="0" min="0" step="0.5"></label>
            <label class="field">Termina em (s)<input type="number" id="ed-leg-ate" min="1" step="0.5" placeholder="fim do vídeo"></label>
            <button type="button" data-leg="distribuir">Criar legendas</button></div>
        <h4>4 · Ajustar os tempos</h4>
        <div class="row"><label class="field">Mover todas as legendas (s)<input type="number" id="ed-leg-desl" value="0" step="0.1"></label><button type="button" class="sec" data-leg="deslocar">Mover</button></div>
        <div class="ed-estilo-unico"><b>5 · Estilo de todas as legendas</b><small>Combinações prontas primeiro; depois afine letra, posição e fundo.</small>
          <div class="row"><button type="button" class="sec" data-leg="p45">Grande e contrastada (recomendada)</button><button type="button" class="sec" data-leg="pdisc">Discreta</button></div>
          <div id="ed-es"></div></div>
        </div>
      </div>
      <div id="ed-trans-det" class="gaveta-transicao">
        <div class="gaveta-cabecalho"><h3>Transição</h3>
          <button type="button" class="sec gaveta-x" id="ed-trans-fechar" title="Fechar" aria-label="Fechar">✕</button></div>
        <div id="ed-trans-corpo"></div>
      </div>
      <div id="ed-audio-det" class="gaveta-audio">
        <div class="gaveta-cabecalho"><h3>Áudio</h3>
          <button type="button" class="sec gaveta-x" id="ed-audio-fechar" title="Fechar" aria-label="Fechar">✕</button></div>
        <div id="ed-audio-corpo"></div>
      </div>
      <div class="ed-linha" id="ed-linha"><div class="ed-corpo" id="ed-corpo"><div class="ed-regua" id="ed-regua"></div><div id="ed-inout"></div><div id="ed-faixa"></div><div class="ed-pista" style="top:116px"><b>V2</b></div><div class="ed-pista" style="top:144px"><b>V3</b></div><div class="ed-pista" style="top:172px"><b>CC</b></div><div class="ed-pista" style="top:202px"><b>A2</b></div><div class="ed-pista" style="top:230px"><b>A3</b></div><div class="ed-pista" style="top:258px"><b>Camadas</b></div><div id="ed-legendas"></div><div id="ed-musica-faixa"></div><div id="ed-a3-faixa"></div><div id="ed-camadas"></div><div id="ed-ajustes-faixa"></div><div id="ed-marcadores"></div><div class="ed-guia-snap" id="ed-guia"></div><div class="ed-cursor" id="ed-cursor"></div></div></div>
      <div class="ed-painel" id="ed-painel-pronto">
        <b class="titulo">Vídeo pronto</b>
        <small>Formato e compartilhamento, no fim do caminho.</small>
        <div class="ed-barra">
          <label class="field">Proporção<select id="ed-asp">${ASPECTOS.map(([v, t]) => `<option value="${v}">${esc(t)}</option>`).join('')}</select></label>
          <label class="field">Ajuste ao quadro<select id="ed-modo"><option value="borrar">Fundo desfocado (como no 9:16)</option><option value="cobrir">Preencher (corta as bordas)</option><option value="inteiro">Inteiro (barras pretas)</option></select></label>
          <label class="field">Áudio escolhido (pasta de músicas)<select id="ed-mus"><option value="">Sem áudio</option></select></label>
          <label class="field">Compartilhar em<select id="ed-qual"><option value="rascunho">Rascunho (rápido, metade do tamanho)</option><option value="normal" selected>Normal</option><option value="melhor">Melhor qualidade (mais lento)</option></select></label>
          <button type="button" id="ed-exp" title="Exporta o vídeo para compartilhar">Compartilhar</button>
        </div>
          </div>
    </div>`;
    ['lib', 'cv', 'play', 'tempo', 'insp', 'asp', 'modo', 'zoom', 'exp', 'undo', 'redo', 'pnome', 'psalvar', 'plista', 'pabrir', 'papagar', 'pnovo', 'pstatus', 'recuperar', 'mus', 'qual', 'linha', 'corpo', 'regua', 'faixa', 'legendas', 'musica-faixa', 'a3-faixa', 'camadas', 'ajustes-faixa', 'marcadores', 'inout', 'faixas', 'cursor', 'guia', 'ajustes', 'ajuste', 'ajuste-nome', 'ajuste-escopo', 'trans-det', 'trans-corpo', 'trans-fechar', 'audio-det', 'audio-corpo', 'audio-fechar'].forEach(k => { el[k] = document.getElementById('ed-' + k); });
    ctx = el.cv.getContext('2d');
    montarAjustes();
    vid = document.createElement('video'); vid.preload = 'auto'; vid.playsInline = true;
    vidT = document.createElement('video'); vidT.preload = 'auto'; vidT.playsInline = true; vidT.muted = true;
    el.asp.onchange = () => { E.aspecto = el.asp.value; tamanhoTela(); desenhar(); };
    el.modo.onchange = () => { E.modo = el.modo.value; desenhar(); };
    let zoomPendente = false;
    el.zoom.oninput = () => { E.pps = +el.zoom.value;
      if (!zoomPendente) { zoomPendente = true;
        requestAnimationFrame(() => { zoomPendente = false; renderLinha(); }); } };
    el.play.onclick = alternar;
    raiz.querySelectorAll('#ed-adicionar').forEach(f => { f.onclick = e => { const t = e.target.closest('[data-cam]')?.dataset.cam; if (!t) return;
      if (t === 'v2' || t === 'v3') novaCamada('pip', undefined, t);
      else if (t === 'a3') novaAudio3();
      else novaCamada(t); }; });
    el.exp.onclick = exportar;
    el.undo.onclick = desfazer; el.redo.onclick = refazer; el.psalvar.onclick = salvarProjeto; el.papagar.onclick = apagarProjeto;
    el.pabrir.onclick = () => abrirProjeto(el.plista.value); el.pnovo.onclick = novoProjeto;
    el.pnome.onkeydown = e => { if (e.key === 'Enter') salvarProjeto(); };
    const noEditor = e => raiz.contains(e.target) || (e.target.closest && e.target.closest('#ed-leg-det, #ed-trans-det, #ed-audio-det, #ed-produto-det'));
    document.addEventListener('change', e => { if (noEditor(e)) confirmar(); });  // terminou de mexer num controle
    document.addEventListener('input', e => { if (noEditor(e)) { clearTimeout(tConf); tConf = setTimeout(confirmar, 700); } });  // digitando ou arrastando um controle
    document.addEventListener('pointerup', () => { if (det.open) setTimeout(confirmar, 30); });
    el.srt = document.getElementById('ed-srt');
    document.getElementById('ed-leg-fechar').onclick = () => document.getElementById('ed-leg-det').classList.remove('aberto');
    el['trans-fechar'].onclick = fecharTransicao;
    el['audio-fechar'].onclick = fecharAudio;
    el['audio-det'].addEventListener('click', cliqueAudio);
    el['audio-det'].addEventListener('change', mudaAudio);
    el['audio-det'].addEventListener('input', mudaAudio);
    el['trans-det'].addEventListener('click', e => {
      const j = e.target.closest('[data-juncao]');
      if (j) { abrirTransicao(+j.dataset.juncao, true); return; }
      if (e.target.closest('[data-a="vertrans"]')) {
        const i = transAlvo(); if (i < 1) return;
        ir(Math.max(0, inicio(i) - 0.3)); if (!E.tocando) alternar();
      }
    });
    el['trans-det'].addEventListener('change', e => {
      const tr = e.target.dataset.tr; if (!tr) return;
      const i = transAlvo(), s = E.segs[i]; if (!s) return;
      s[tr] = tr === 'trans_dur' ? parseFloat(e.target.value) : e.target.value;
      if (E.tocando) alternar();
      tudo(); ir(inicio(i) + tdur(i) / 2);
    });
    montarEstilo();
    document.addEventListener('click', e => {
      const a = e.target.closest && e.target.closest('[data-leg]')?.dataset.leg; if (!a) return;
      if (a === 'srt') return el.srt.click();
      if (a === 'voz') return legendaDaVoz89();
      if (a === 'distribuir') return distribuirTexto();
      if (a === 'nova') {
        if (!total()) return aviso('Coloque um clipe na linha do tempo primeiro.', true);
        const ini = clamp(E.t, 0, Math.max(0, total() - 0.5)), c = {id: ++E.n, ini, fim: Math.min(total(), ini + 2.5), texto: ''};
        E.legendas.push(c); ordenarLeg(c.id); document.getElementById('ed-leg-det').classList.remove('aberto'); tudo(); focarInlineLeg(); return;
      }
      if (a === 'limpar') { E.legendas = []; E.selLeg = -1; return tudo(); }
      if (a === 'deslocar') {
        const d = parseFloat(document.getElementById('ed-leg-desl').value) || 0;
        E.legendas.forEach(c => { const dur = c.fim - c.ini; c.ini = Math.max(0, c.ini + d); c.fim = c.ini + dur; });
        return tudo();
      }
      if (a === 'p45') Object.assign(E.estiloLeg, ESTILO0);
      if (a === 'pdisc') Object.assign(E.estiloLeg, {tam: 56, esp: 4, caixa: false, pos: 'base', dy: 0, larg: 84, negrito: true});
      sincEstilo(); renderLegendas();
    });
    document.addEventListener('input', e => {
      const k = e.target.dataset && e.target.dataset.es; if (!k) return;
      const t = e.target; E.estiloLeg[k] = t.type === 'checkbox' ? t.checked : t.type === 'range' ? parseFloat(t.value) : t.value;
      if (k === 'caixa') sincEstilo();
      renderLegendas(); atualizarAvisosLeg();
    });
    el.srt.onchange = async e => {
      const f = e.target.files[0]; if (!f) return;
      const lista = lerSRT(await f.text()); e.target.value = '';
      if (!lista.length) return aviso('Não encontrei legendas nesse arquivo.', true);
      E.legendas = lista.slice(0, 200).map(x => ({id: ++E.n, ...x})); E.selLeg = -1;
      aviso(`${lista.length} legendas importadas (as anteriores foram substituídas).`); document.getElementById('ed-leg-det').classList.remove('aberto'); tudo();
    };
    document.getElementById('ed-guias').onchange = ev => { E.guias = ev.target.checked; _ultimoDesenho = ''; desenhar(); };
    E.audio = new Audio(); E.audio.loop = true;
    el.mus.onchange = () => {
      E.musica = el.mus.value; E.musIni = 0; E.musFim = null; E.musPecas = null; E.selMus = false; E.selPeca = 0; E.audio.pause();
      renderMusica(); renderCamadas();
      if (E.musica) { E.audio.src = '/musicas/' + encodeURIComponent(E.musica); E.audio.volume = clamp(E.mvol / 100, 0, 1); if (E.tocando) E.audio.play().catch(() => {}); }
    };
    el.qual.onchange = () => { E.qual = el.qual.value; };
    api('/api/editor/luts').then(l => { E.luts = Array.isArray(l) ? l : []; });
    api('/api/musicas').then(l => { E.musicasLista = Array.isArray(l) ? l : []; el.mus.innerHTML = '<option value="">Sem áudio</option>' + (Array.isArray(l) ? l : []).map(n => `<option value="${esc(n)}">${esc(n)}</option>`).join(''); });
    const buscaAtalhos = raiz.querySelector('#ed-atalhos-busca');
    if (buscaAtalhos) buscaAtalhos.oninput = () => {
      const termo = buscaAtalhos.value.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
      raiz.querySelectorAll('#ed-atalhos table').forEach(tab => {
        let visiveis = 0;
        tab.querySelectorAll('tr').forEach(tr => {
          const texto = tr.textContent.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
          const mostra = !termo || texto.includes(termo);
          tr.style.display = mostra ? '' : 'none';
          if (mostra) visiveis++;
        });
        tab.style.display = visiveis ? '' : 'none';
        const titulo = tab.previousElementSibling;
        if (titulo && titulo.tagName === 'H4') titulo.style.display = visiveis ? '' : 'none';
      });
    };
    el.regua.onpointerdown = el.corpo.onpointerdown = buscarPorClique;
    montarFaixas(); montarArrasteExterno();
    el.linha.addEventListener('contextmenu', menuBotaoDireito);
    el.linha.addEventListener('dblclick', cliqueDuplo);
    el.linha.addEventListener('wheel', e => {
      if (!e.ctrlKey) return;
      e.preventDefault();
      const r = el.corpo.getBoundingClientRect(), t = (e.clientX - r.left) / E.pps;
      E.pps = clamp(E.pps * (e.deltaY < 0 ? 1.2 : 1 / 1.2), 15, 200);
      el.zoom.value = E.pps; renderLinha();
      el.linha.scrollLeft = Math.max(0, t * E.pps - (e.clientX - el.linha.getBoundingClientRect().left));
    }, {passive: false});
    tamanhoTela(); carregarClipes(); renderInsp(); renderLinha(); requestAnimationFrame(laco);
    E.ultimo = JSON.stringify(estado()); E.salvo = E.ultimo; mostrarStatus(); listarProjetos(); verificarAuto();
  }

  function tamanhoTela() {
    const [a, b] = E.aspecto.split(':').map(Number), r = a / b;
    el.cv.width = r >= 1 ? 384 : Math.round(320 * r);
    el.cv.height = r >= 1 ? Math.round(384 / r) : 320;
  }

  async function carregarClipes() {
    const lista = await api('/api/clipes');
    E.lista = Array.isArray(lista) ? lista : [];
    Promise.all([api('/api/circulos'), api('/api/fotos')]).then(([a, b]) => { E.fotos = [...new Set([...(Array.isArray(a) ? a : []), ...(Array.isArray(b) ? b : [])])]; });
    const ultimos = E.lista.slice(0, 5);  // a lista vem do mais novo para o mais velho
    el.lib.innerHTML = ultimos.length ? ultimos.map(f => `<button type="button" draggable="true" data-clip="${esc(f)}" title="${esc(nome(f))} — clique para adicionar no fim ou arraste para a linha do tempo"><img src="/poster/${encodeURIComponent(f)}" alt="" loading="lazy" onerror="this.style.visibility='hidden'"><b>+</b></button>`).join('')
      + `<span style="align-self:center"><small>Últimos 5 de ${E.lista.length}. Não achou o seu?</small><br><button type="button" class="sec" data-abrir-pasta>Abrir pasta</button></span>`
      : '<small>Nenhum vídeo gerado ainda.</small>';
    el.lib.onclick = async e => {
      if (e.target.closest('[data-abrir-pasta]')) return api('/api/abrir');
      const b = e.target.closest('[data-clip]'); if (b) adicionar(b.dataset.clip);
    };
    el.lib.querySelectorAll('[data-clip]').forEach(b => {
      b.ondragstart = e => { e.dataTransfer.setData('text/painel-clip', b.dataset.clip); e.dataTransfer.effectAllowed = 'copy'; };
    });
  }

  async function adicionar(clip, indice, inserir) {
    if (!podeEditar('video')) return;
    if (!E.info[clip]) {
      const r = await api('/api/editor/info?n=' + encodeURIComponent(clip));
      if (r.erro || !r.dur) return aviso('Não consegui ler esse vídeo.', true);
      E.info[clip] = r;
    }
    const onde = indice === undefined ? E.segs.length : clamp(indice, 0, E.segs.length);
    if (inserir && onde < E.segs.length) deslocarDepois(inicio(onde), E.info[clip].dur);
    E.segs.splice(onde, 0, {clip, ini: 0, fim: E.info[clip].dur, vel: 1, trans: 'corte', trans_dur: 0.5, ...FX0});
    E.sel = onde; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.selAj = -1;
    tudo();
  }

  /* forma de onda: picos vindos do servidor (cache), desenhados no bloco */
  const ondasPintadas = new Map();
  function desenharOnda(cv, tipo, nomeArq, de, ate) {
    if (!cv || !nomeArq) return;
    const chave = tipo + ':' + nomeArq;
    const pintar = dados => {
      if (!dados || !dados.picos || !dados.dur) return;
      const w = cv.width = Math.max(20, cv.clientWidth || 120), h = cv.height = 22;
      const chavePintura = chave + '|' + de + '|' + ate + '|' + w;
      let fora = ondasPintadas.get(chavePintura);
      if (!fora) {
        fora = document.createElement('canvas'); fora.width = w; fora.height = h;
        const g = fora.getContext('2d');
        g.fillStyle = 'rgba(52,211,153,.9)';
        const n = dados.picos.length, a = clamp(de / dados.dur, 0, 1), b = clamp(ate / dados.dur, a, 1);
        for (let x = 0; x < w; x += 2) {
          const p = dados.picos[Math.min(n - 1, Math.floor((a + (b - a) * x / w) * n))] || 0;
          const alt = Math.max(1, p * (h - 2));
          g.fillRect(x, (h - alt) / 2, 1.4, alt);
        }
        if (ondasPintadas.size > 80) ondasPintadas.clear();
        ondasPintadas.set(chavePintura, fora);
      }
      cv.getContext('2d').drawImage(fora, 0, 0);
    };
    if (E.ondas.has(chave)) return pintar(E.ondas.get(chave));
    api('/api/editor/onda?tipo=' + tipo + '&n=' + encodeURIComponent(nomeArq)).then(d => {
      E.ondas.set(chave, d && d.picos ? d : null); pintar(E.ondas.get(chave));
    });
  }
  function pintarOndas() {
    el.faixa.querySelectorAll('.ed-bloco').forEach(b => {
      const s = E.segs[+b.dataset.i], cv = b.querySelector('.ed-onda');
      if (s && !s.buraco && cv) desenharOnda(cv, 'clipe', s.clip, s.ini, s.fim);
    });
    const caixa = el['musica-faixa'];
    if (caixa && E.musica) caixa.querySelectorAll('.ed-mus').forEach(b => {
      const p = pecasMus()[+b.dataset.peca], cv = b.querySelector('.ed-onda');
      if (p && cv) desenharOnda(cv, 'musica', E.musica, p.fonte, p.fonte + (p.fim - p.ini));
    });
  }

  /* ---------------- linha do tempo ---------------- */
  function renderLinha() {
    el.faixa.innerHTML = E.segs.map((s, i) => {
      const w = dur(s) * E.pps;
      return `<div class="ed-bloco${s.buraco ? ' buraco' : ''}${(E.selGrupo || []).includes(i) ? ' grupo' : ''}${i === E.sel && E.selCam < 0 && E.selLeg < 0 && !E.selMus ? ' sel' : ''}" data-i="${i}" style="left:${inicio(i) * E.pps}px;width:${w}px;z-index:${i + 1};${s.buraco ? '' : `background-image:url('/poster/${encodeURIComponent(s.clip)}')`}" title="${s.buraco ? 'Buraco (lift): tela preta e silêncio aqui' : 'Arraste para reordenar · pontas aparando · Alt+arrastar slip · Shift+clique seleciona vários'}"><i class="ed-h esq" data-h="esq"></i>${s.buraco ? '' : '<canvas class="ed-onda"></canvas>'}<span>${esc(rotulo(s))}</span><i class="ed-h dir" data-h="dir"></i></div>`;
    }).join('') + E.segs.map((s, i) => i === 0 || !tdur(i) ? '' :
      `<div class="ed-trans-faixa" data-tf="${i}" style="left:${inicio(i) * E.pps}px;width:${tdur(i) * E.pps}px" title="Transição de ${tdur(i).toFixed(1).replace('.', ',')} s — arraste as bordas para aumentar ou diminuir"><i class="ed-h esq" data-h="esq"></i><i class="ed-h dir" data-h="dir"></i></div>`).join('')
      + E.segs.map((s, i) => i === 0 ? '' :
      `<button type="button" class="ed-juncao${tdur(i) ? ' ativa' : ''}${i === E.sel && E.selCam < 0 && E.selLeg < 0 && !E.selMus ? ' sel' : ''}" data-j="${i}" style="left:${(inicio(i) + tdur(i) / 2) * E.pps}px" title="Transição entre o trecho ${i} e o ${i + 1}${tdur(i) ? ': ' + rotuloTrans(s) : ' (corte seco)'} — clique para remover ou trocar${tdur(i) ? '; arraste para ajustar a duração' : ''}" aria-label="Transição entre o trecho ${i} e o ${i + 1}"></button>`).join('');
    const x = total() * E.pps;
    el.corpo.style.width = Math.max(x + 240, el.linha.clientWidth) + 'px';
    const passo = E.pps >= 90 ? 1 : E.pps >= 40 ? 2 : E.pps >= 22 ? 5 : 10, fim = Math.ceil((x + 240) / E.pps);
    let r = ''; for (let s = 0; s <= fim; s += passo) r += `<span style="left:${s * E.pps}px">${fmtTC(s).slice(3, 8)}</span>`;
    el.regua.innerHTML = r;
    el.faixa.querySelectorAll('.ed-bloco').forEach(b => { b.onpointerdown = e => iniciarArraste(e, +b.dataset.i); });
    el.faixa.querySelectorAll('.ed-juncao').forEach(b => {
      b.onpointerdown = e => iniciarArrasteJuncao(e, +b.dataset.j, b);
      b.onclick = e => e.stopPropagation();
    });
    el.faixa.querySelectorAll('.ed-trans-faixa').forEach(b => {
      b.onpointerdown = e => iniciarArrasteJuncao(e, +b.dataset.tf, b);
    });
    renderLegendas();
    renderMusica();
    renderA3();
    renderCamadas();
    renderAjustesFaixa();
    renderMarcadores();
    renderInOut();
    aplicarFaixas();
    cursor();
    pintarOndas();
  }


  /* ---------------- losango: menu calmo + arrastar a duracao ---------------- */
  function fecharMenuJuncao() {
    const m = document.getElementById('ed-menu-juncao');
    if (m) m.remove();
  }

  function abrirMenuJuncao(i, ancora) {
    fecharMenuJuncao();
    const s = E.segs[i]; if (!s) return;
    E.sel = i; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.transSel = i;
    renderInsp(); marcar();
    const td = tdur(i);
    const m = document.createElement('div');
    m.id = 'ed-menu-juncao';
    m.setAttribute('role', 'menu');
    m.innerHTML = `<b>Transição: trecho ${i} → ${i + 1}</b>`
      + `<small>${td ? esc(rotuloTrans(s)) + ' · ' + td.toFixed(1).replace('.', ',') + ' s — arraste as bordas rosas para ajustar' : 'Corte seco, sem transição'}</small>`
      + `<button type="button" class="sec" data-menu="remover"${td ? '' : ' disabled'}>Remover transição</button>`
      + `<button type="button" class="sec" data-menu="trocar">Trocar efeito</button>`
      + `<button type="button" class="sec" data-menu="fechar">Fechar</button>`;
    document.body.appendChild(m);
    const r = ancora.getBoundingClientRect();
    m.style.left = clamp(r.left + r.width / 2 - m.offsetWidth / 2, 8, Math.max(8, innerWidth - m.offsetWidth - 8)) + 'px';
    m.style.top = (r.bottom + 10 + m.offsetHeight > innerHeight - 8 ? Math.max(8, r.top - m.offsetHeight - 10) : r.bottom + 10) + 'px';
    m.onpointerdown = e => e.stopPropagation();
    m.onclick = e => {
      const a = e.target.closest('[data-menu]')?.dataset.menu; if (!a) return;
      fecharMenuJuncao();
      if (a === 'remover') { s.trans = 'corte'; tudo(); }
      if (a === 'trocar') abrirTransicao(i, true);
    };
  }

  document.addEventListener('pointerdown', e => {
    if (!e.target.closest || !e.target.closest('#ed-menu-juncao, .ed-juncao, .ed-trans-faixa')) fecharMenuJuncao();
  }, true);

  function iniciarArrasteJuncao(e, i, bloco) {
    e.preventDefault(); e.stopPropagation();
    if (e.altKey && podeEditar('video')) {  // roll pelo losango
      const ant = E.segs[i - 1], prox = E.segs[i];
      if (!ant || !prox || ant.buraco || prox.buraco) return;
      const x0 = e.clientX, fim0 = ant.fim, ini0 = prox.ini, largAnt = E.info[ant.clip]?.dur ?? ant.fim;
      try { bloco.setPointerCapture(e.pointerId); } catch {}
      bloco.onpointermove = ev => {
        let ds = (ev.clientX - x0) / E.pps;
        ds = clamp(ds, -(fim0 - ant.ini - 0.2) / ant.vel, (largAnt - fim0) / ant.vel);
        ds = clamp(ds, -ini0 / prox.vel, (prox.fim - ini0 - 0.2) / prox.vel);
        ant.fim = fim0 + ds * ant.vel; prox.ini = ini0 + ds * prox.vel;
        ajustarPosicoes();
      };
      bloco.onpointerup = () => { bloco.onpointermove = bloco.onpointerup = null;
        aviso('Roll: corte entre os trechos ajustado, duração total igual.'); tudo(); };
      return;
    }
    const s = E.segs[i]; if (!s) return;
    const h = e.target.dataset.h, x0 = e.clientX, orig = tdur(i);
    const limite = Math.min(2, Math.min(dur(E.segs[i - 1]), dur(s)) * 0.9);
    let moveu = false;
    E.sel = i; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.transSel = i;
    try { bloco.setPointerCapture(e.pointerId); } catch {}
    bloco.onpointermove = ev => {
      const ds = (ev.clientX - x0) / E.pps;
      if (!orig) return;  // corte seco: sem duracao para arrastar
      if (!moveu && Math.abs(ev.clientX - x0) < 4) return;
      moveu = true; fecharMenuJuncao();
      // borda esquerda para fora aumenta; borda direita para fora aumenta;
      // arrastar o losango para a direita aumenta
      const nova = h === 'esq' ? orig - ds : orig + ds;
      s.trans_dur = Math.round(clamp(nova, 0.1, limite) * 100) / 100;
      ajustarPosicoes(); renderTrans();
    };
    bloco.onpointerup = () => {
      bloco.onpointermove = bloco.onpointerup = null;
      if (moveu) { tudo(); ir(inicio(i) + tdur(i) / 2); }
      else abrirMenuJuncao(i, bloco);
    };
  }


  /* ---------------- audio escolhido como bloco(s) na linha do tempo ----------------
     Um bloco so (musIni..musFim) ou varios pedacos depois de dividir no cursor:
     cada pedaco sabe de onde vem no arquivo (fonte). Remover um pedaco puxa os
     seguintes para tras, sem buraco (ripple delete). */
  const pecasMus = () => {
    if (!E.musica || !total()) return [];
    if (Array.isArray(E.musPecas) && E.musPecas.length) return E.musPecas;
    return [{ini: clamp(E.musIni || 0, 0, Math.max(0, total() - 0.1)), fim: musFimEfetivo(), fonte: 0}];
  };
  const sincPecas = () => {  // musIni/musFim acompanham as pontas de fora dos pedacos
    const p = pecasMus(); if (!p.length) return;
    E.musIni = p[0].ini;
    E.musFim = p[p.length - 1].fim >= total() - 0.05 ? null : p[p.length - 1].fim;
  };

  function renderMusica() {
    const caixa = el['musica-faixa']; if (!caixa) return;
    const pecas = pecasMus();
    if (!pecas.length) { caixa.innerHTML = ''; return; }
    caixa.innerHTML = pecas.map((p, i) =>
      `<div class="ed-mus${E.selMus && i === E.selPeca ? ' sel' : ''}" data-peca="${i}" style="left:${p.ini * E.pps}px;width:${Math.max(18, (p.fim - p.ini) * E.pps)}px" title="Áudio escolhido${pecas.length > 1 ? ' (pedaço ' + (i + 1) + ' de ' + pecas.length + ')' : ''} — clique para ajustar, dividir no cursor (S) ou remover puxando o resto (Delete); arraste o bloco para mover e as bordas para ajustar o tempo"><i class="ed-h esq" data-h="esq"></i><canvas class="ed-onda"></canvas>♪ ${esc(E.musica)} · ${p.ini.toFixed(1).replace('.', ',')}–${p.fim.toFixed(1).replace('.', ',')} s<i class="ed-h dir" data-h="dir"></i></div>`).join('');
    caixa.querySelectorAll('.ed-mus').forEach(b => {
      b.onpointerdown = e => iniciarArrasteMusica(e, b, +b.dataset.peca);
    });
  }

  function iniciarArrasteMusica(e, bloco, idx) {
    e.preventDefault(); e.stopPropagation();
    if (!podeEditar('audio')) return;
    const h = e.target.dataset.h, x0 = e.clientX, max = total();
    const orig = pecasMus().map(p => ({...p}));
    E.selMus = true; E.selPeca = idx; E.selCam = -1; E.selLeg = -1; renderInsp(); marcar();
    try { bloco.setPointerCapture(e.pointerId); } catch {}
    bloco.onpointermove = ev => {
      const ds = (ev.clientX - x0) / E.pps;
      const pecas = orig.map(p => ({...p}));
      if (h === 'esq' || h === 'dir') {  // borda de um pedaco, sem passar do vizinho
        const p = pecas[idx];
        const antes = idx > 0 ? pecas[idx - 1].fim : 0;
        const depois = idx < pecas.length - 1 ? pecas[idx + 1].ini : max;
        if (h === 'esq') { const novo = clamp(orig[idx].ini + ds, antes, orig[idx].fim - 0.3); p.fonte = Math.max(0, orig[idx].fonte + (novo - orig[idx].ini)); p.ini = novo; }
        else p.fim = clamp(orig[idx].fim + ds, orig[idx].ini + 0.3, depois);
      } else {  // corpo: move o bloco inteiro, pedacos juntos (com snap)
        const ini0 = orig[0].ini, fim0 = orig[orig.length - 1].fim;
        const d = clamp(snapT(ini0 + ds) - ini0, -ini0, Math.max(-ini0, max - fim0));
        pecas.forEach(p => { p.ini += d; p.fim += d; });
        bloco.classList.add('arrastando');
      }
      E.musPecas = pecas; sincPecas();
      const p = pecas[idx];
      bloco.style.left = p.ini * E.pps + 'px';
      bloco.style.width = Math.max(18, (p.fim - p.ini) * E.pps) + 'px';
      renderInsp();
    };
    bloco.onpointerup = () => {
      bloco.onpointermove = bloco.onpointerup = null;
      sincPecas(); tudo();
    };
  }

  function dividirMusica() {  // corte no cursor, dentro do pedaco que o cursor atravessa
    const pecas = pecasMus().map(p => ({...p}));
    const i = pecas.findIndex(p => E.t > p.ini + 0.15 && E.t < p.fim - 0.15);
    if (i < 0) return aviso('Coloque o cursor dentro do bloco verde de áudio (longe das pontas) para dividir.', true);
    const p = pecas[i];
    pecas.splice(i, 1, {...p, fim: E.t}, {ini: E.t, fim: p.fim, fonte: p.fonte + (E.t - p.ini)});
    E.musPecas = pecas; E.selMus = true; E.selPeca = i + 1; sincPecas();
    aviso('Áudio dividido no cursor. Delete remove o pedaço selecionado e puxa o resto, sem buraco.');
    tudo();
  }

  function rippleMusica() {  // remove o pedaco selecionado e puxa os seguintes
    const pecas = pecasMus().map(p => ({...p}));
    if (!pecas.length) return;
    if (pecas.length === 1) return removerMusica();
    const i = clamp(E.selPeca || 0, 0, pecas.length - 1);
    const dur = pecas[i].fim - pecas[i].ini;
    pecas.splice(i, 1);
    pecas.forEach((p, k) => { if (k >= i) { p.ini -= dur; p.fim -= dur; } });
    E.musPecas = pecas; E.selPeca = Math.min(i, pecas.length - 1); sincPecas();
    aviso('Pedaço removido e o resto puxado, sem buraco.');
    tudo();
  }

  function removerMusica() {
    E.musica = ''; E.musIni = 0; E.musFim = null; E.musPecas = null; E.selMus = false; E.selPeca = 0;
    if (E.audio) E.audio.pause();
    ['ed-mus', 'm-mus'].forEach(id => { const s = document.getElementById(id); if (s) s.value = ''; });
    tudo();
  }

  function inspMusica() {
    const pecas = pecasMus(), i = clamp(E.selPeca || 0, 0, Math.max(0, pecas.length - 1));
    const p = pecas[i] || {ini: 0, fim: 0};
    el.insp.innerHTML = `<b>Áudio escolhido</b>
      <p><small>${esc(E.musica)}${pecas.length > 1 ? ` — pedaço ${i + 1} de ${pecas.length}` : ''} — arraste o bloco verde na linha do tempo para mover e as bordas para ajustar o tempo. Tratamentos na gaveta ÁUDIO.</small></p>
      <div class="ed-grupo"><b>1 · Quando toca</b><div class="row">
      <label class="field">Começa no segundo<input type="number" min="0" step="0.1" data-mus="ini" value="${p.ini.toFixed(1)}"></label>
      <label class="field">Termina no segundo<input type="number" min="0" step="0.1" data-mus="fim" value="${p.fim.toFixed(1)}"></label>
      <span class="calc">toca por <b data-calc="dur">${(p.fim - p.ini).toFixed(1).replace('.', ',')}s</b></span></div></div>
      <div class="ed-grupo"><b>2 · Volume</b><div class="row"><label class="field">Volume do áudio escolhido<input type="range" min="0" max="200" step="5" data-mus="vol" value="${E.mvol}"></label></div>
      <small>Limpeza, voz e ducking ficam na gaveta ÁUDIO.</small></div>
      <div class="row"><button type="button" class="sec" data-a="dividir-musica">Dividir no cursor (S)</button>
      <button type="button" class="sec" data-a="ripple-musica">Remover pedaço e puxar o resto (Delete)</button></div>
      <div class="row"><button type="button" class="sec" data-a="remover-musica">Remover áudio escolhido</button></div>`;
    el.insp.oninput = ev => {
      const k = ev.target.dataset.mus; if (!k) return;
      const v = parseFloat(ev.target.value); if (isNaN(v)) return;
      if (k === 'vol') { E.mvol = v; if (E.audio) E.audio.volume = clamp(v / 100, 0, 1); return; }
      const lista = pecasMus().map(x => ({...x})), q = lista[i]; if (!q) return;
      if (k === 'ini') { const novo = clamp(v, i > 0 ? lista[i - 1].fim : 0, q.fim - 0.3); q.fonte = Math.max(0, q.fonte + (novo - q.ini)); q.ini = novo; }
      if (k === 'fim') q.fim = clamp(v, q.ini + 0.3, i < lista.length - 1 ? lista[i + 1].ini : total());
      E.musPecas = lista; sincPecas(); renderMusica();
    };
    el.insp.onchange = () => { sincPecas(); tudo(); };
    el.insp.onclick = ev => {
      if (ev.target.closest('[data-a="remover-musica"]')) removerMusica();
      else if (ev.target.closest('[data-a="dividir-musica"]')) dividirMusica();
      else if (ev.target.closest('[data-a="ripple-musica"]')) rippleMusica();
    };
  }

  /* ---------------- gaveta Audio: escolher + tratamentos selecionaveis ----------------
     Extrair e Gravar continuam nos botoes da barra (um lugar so para cada coisa);
     aqui fica escolher musica/narracao e ligar os tratamentos do Compartilhar. */
  const opAudio = (chave, titulo, ajuda, extra) => `
    <div class="ed-aud-op"><label class="chk"><input type="checkbox" data-aud="${chave}"${E.audioCfg[chave] ? ' checked' : ''}>
      <span><b>${titulo}</b><small>${ajuda}</small></span></label>${extra || ''}</div>`;
  const selAudio = (chave, rotulo, opcoes, dono) =>
    `<label class="field">${rotulo}<select data-aud="${chave}"${dono && !E.audioCfg[dono] ? ' disabled' : ''}>${opcoes.map(([v, t]) =>
      `<option value="${v}"${String(E.audioCfg[chave]) === String(v) ? ' selected' : ''}>${t}</option>`).join('')}</select></label>`;

  async function renderAudio() {
    const corpo = el['audio-corpo']; if (!corpo) return;
    await estadoVoz89();
    const listaSeg = await api('/api/musicas-seguras');
    const nomes = (listaSeg && Array.isArray(listaSeg.suas))
      ? listaSeg.suas.map(f => f.nome) : [];  // seguras tem secao propria abaixo
    corpo.innerHTML = `
      <small>A prévia é aproximada: os tratamentos valem de verdade no <b>Compartilhar</b> e no MP3, que são a referência.</small>
      <h4>1 · Música e narração</h4>
      <small>${E.musica ? 'Escolhido agora: <b>' + esc(E.musica) + '</b> (bloco verde na linha do tempo; volume clicando no bloco).' : 'Nenhum áudio escolhido. Toque num arquivo da pasta de músicas — ou procure um áudio em qualquer pasta do computador — para ele virar o bloco verde na linha do tempo.'}
      Para tirar o som de um vídeo ou gravar sua voz, use <b>EXTRAIR ÁUDIO</b> e <b>GRAVAR ÁUDIO</b> na barra de ícones.</small>
      <div class="ed-aud-topo">
        <button type="button" class="sec${!E.musica ? ' sel' : ''}" data-mus-escolha="">Sem áudio</button>
        <button type="button" class="sec" data-aud-acao="procurar" title="Abrir uma pasta do computador e escolher um áudio (música ou narração)">Procurar áudio no computador</button>
      </div>
      ${nomes.length ? `<div class="ed-aud-lista">
        ${nomes.map(n => `<button type="button" class="sec${n === E.musica ? ' sel' : ''}" data-mus-escolha="${esc(n)}" title="${esc(n)}">♪ ${esc(n)}</button>`).join('')}
      </div>` : '<small>Nenhum arquivo na pasta de músicas ainda. Use <b>Procurar áudio no computador</b> ou grave sua narração.</small>'}
      <small>Para dividir o bloco verde ou remover um pedaço puxando o resto, clique no bloco na linha do tempo (ou botão direito nele): as ações moram lá, num lugar só.</small>
      <div id="ed-seguras"></div>
      <h4>2 · Limpeza</h4>
      <div class="row">${selAudio('alvo', 'Limpeza e voz valem para', [['voz', 'Voz dos clipes'], ['escolhido', 'Áudio escolhido (narração)'], ['ambos', 'Os dois']])}</div>
      ${opAudio('ruido', 'Redução de ruído', 'Tira o chiado de fundo (ventilador, rua, microfone).',
        selAudio('ruido_nivel', 'Intensidade', [['leve', 'Leve'], ['medio', 'Média'], ['forte', 'Forte']], 'ruido'))}
      ${opAudio('gate', 'Noise Gate (porta de ruído)', 'Fecha o som nos trechos bem baixinhos, entre uma fala e outra.')}
      ${opAudio('silencio', 'Encurtar silêncios', 'Pausas longas da narração escolhida ficam curtinhas e o resto é puxado, sem mudar o tamanho do bloco nem tirar a voz dos clipes do lugar do vídeo.',
        `<label class="field">Pausa maior que (s)<input type="number" data-aud="silencio_de" min="0.5" max="5" step="0.1" value="${E.audioCfg.silencio_de}"${E.audioCfg.silencio ? '' : ' disabled'}></label>
         <label class="field">Vira (s)<input type="number" data-aud="silencio_para" min="0.05" max="2" step="0.05" value="${E.audioCfg.silencio_para}"${E.audioCfg.silencio ? '' : ' disabled'}></label>`)}
      ${opAudio('fades', 'Fades rápidos nas pontas', 'O bloco verde entra e sai suave, sem clique nem corte seco.',
        selAudio('fade_ms', 'Duração', [[100, '100 ms'], [250, '250 ms'], [500, '500 ms']], 'fades'))}
      ${htmlLimpeza89()}
      <h4>3 · Voz</h4>
      ${opAudio('eq', 'Equalização de voz clara', 'Corta o grave que embolada (90 Hz) e levanta a presença da fala.')}
      ${opAudio('comp', 'Compressão', 'Deixa a voz mais parelha: parte baixa sobe, parte alta segura.')}
      ${opAudio('deesser', 'De-esser', 'Amacia o “s” e o “ch” que espetam no ouvido.')}
      <h4>4 · Trilha e finalização</h4>
      ${opAudio('ducking', 'Auto-ducking (música abaixa na fala)', 'A música de fundo abaixa sozinha quando a voz dos clipes fala, e volta depois.',
        selAudio('duck_nivel', 'Quanto abaixa', [['leve', 'Pouco'], ['medio', 'Médio'], ['forte', 'Muito']], 'ducking'))}
      ${opAudio('loudness', 'Volume final parelho (loudness)', 'Ajusta o vídeo inteiro para −16 LUFS (o padrão das redes sociais), por último, depois de tudo.')}
      <div class="row">${selAudio('mp3_fonte', 'Exportar MP3 de', [['final', 'Áudio final do vídeo'], ['escolhido', 'Só o áudio escolhido tratado']])}
      ${selAudio('mp3_kbps', 'Qualidade do MP3', [[128, '128 kbps (menor)'], [192, '192 kbps (melhor)']])}
      <button type="button" data-aud-acao="mp3">Exportar MP3</button></div>
      <small id="ed-audio-status">O MP3 nasce na pasta <b>musicas/exports</b>, com nome novo a cada vez (nunca sobrescreve).</small>
      ${htmlNarracao89()}`;
    preencherSeguras();
  }

  function luzAudio(ligada) {
    const b = document.querySelector('[data-barra="audio"]') || document.querySelector('[data-barra="musica"]');
    if (b) b.classList.toggle('aceso', !!ligada);
  }
  function abrirAudio() { renderAudio(); const d = el['audio-det']; if (d) d.classList.add('aberto'); luzAudio(true); }
  function fecharAudio() { const d = el['audio-det']; if (d) d.classList.remove('aberto'); luzAudio(false); }

  function cliqueAudio(e) {
    const vozAcao = e.target.closest('[data-voz-acao]')?.dataset.vozAcao;
    if (vozAcao) return cliqueVoz89(vozAcao);
    const escolha = e.target.closest('[data-mus-escolha]');
    if (escolha) {
      const nome = escolha.dataset.musEscolha;
      ['ed-mus', 'm-mus'].forEach(id => {
        const s = document.getElementById(id); if (!s) return;
        if (nome && ![...s.options].some(o => o.value === nome)) s.add(new Option(nome, nome));
        s.value = nome; s.dispatchEvent(new Event('change', {bubbles: true}));
      });
      renderAudio(); confirmar();
      return;
    }
    const acao = e.target.closest('[data-aud-acao]')?.dataset.audAcao;
    if (acao === 'procurar') {
      // mesmo import do "Escolher arquivo" (painel.html): seletor nativo de
      // qualquer pasta, converte para mp3 se preciso e vira o bloco verde
      if (window.PainelImportar && PainelImportar.procurarAudio) PainelImportar.procurarAudio();
      else aviso('Não consegui abrir o seletor de áudio. Recarregue a página (Ctrl+F5) e tente de novo.', true);
    }
    else if (acao === 'dividir') dividirMusica();
    else if (acao === 'ripple') rippleMusica();
    else if (acao === 'mp3') exportarMp3();
  }

  function mudaAudio(e) {
    const campoVoz = e.target.dataset && e.target.dataset.vozCampo;
    if (campoVoz) { voz89()[campoVoz] = e.target.value; return; }
    const k = e.target.dataset && e.target.dataset.aud; if (!k) return;
    const t = e.target;
    if (t.type === 'checkbox') { E.audioCfg[k] = t.checked; renderAudio(); }
    else if (k === 'mp3_kbps' || k === 'fade_ms') E.audioCfg[k] = parseInt(t.value, 10);
    else if (k === 'silencio_de' || k === 'silencio_para') E.audioCfg[k] = parseFloat(t.value) || AUDIO0[k];
    else E.audioCfg[k] = t.value;
  }

  const payloadAudio = () => ({
    segmentos: segsParaExportar(),
    camadas: E.camadas.filter(c => faixaEfetiva(faixaCam(c)))
      .sort((a, b) => ({v2: 0, v3: 1, camadas: 2}[faixaCam(a)] - {v2: 0, v3: 1, camadas: 2}[faixaCam(b)]))
      .map(payloadCam), aspecto: E.aspecto, modo: E.modo,
    audios_extra: faixaEfetiva('a3') ? (E.audios3 || []).map(a => ({arquivo: a.arquivo, ini: a.ini, fim: a.fim, fonte: a.fonte || 0, vol: a.vol ?? 80})) : [],
    musica: faixaEfetiva('audio') ? E.musica : '', musica_ini: E.musIni || 0, musica_fim: E.musFim,
    musica_pecas: faixaEfetiva('audio') ? pecasMus().map(p => ({...p})) : [], mvol: E.mvol, qualidade: E.qual,
    legendas: faixaEfetiva('legenda') ? E.legendas.map(({ini, fim, texto}) => ({ini, fim, texto})) : [], estilo_leg: E.estiloLeg,
    audio: {...E.audioCfg}});

  async function exportarMp3() {
    const status = document.getElementById('ed-audio-status');
    if (!E.segs.length) return aviso('Coloque um clipe na linha do tempo primeiro.', true);
    if (E.audioCfg.mp3_fonte === 'escolhido' && !E.musica) return aviso('Escolha uma música ou narração primeiro.', true);
    if (status) status.textContent = 'Gerando o MP3…';
    const r = await api('/api/editor/exportar-mp3', {method: 'POST',
      body: JSON.stringify({...payloadAudio(), mp3_kbps: E.audioCfg.mp3_kbps, mp3_fonte: E.audioCfg.mp3_fonte})});
    if (r.erro) { if (status) status.textContent = 'Não consegui gerar: ' + r.erro; return aviso('Erro: ' + r.erro, true); }
    if (status) status.innerHTML = `Pronto: <b>${esc(r.nome)}</b> na pasta <b>${esc(r.pasta)}</b> (${r.kbps} kbps).`;
    aviso('MP3 pronto: ' + r.nome + ' (pasta ' + r.pasta + ')');
  }

  /* ---------------- etapa 3 voz (lote 89) ----------------
     Legenda pela voz, limpeza antes/depois e narracao gerada local.
     Tudo sugestao editavel, neste PC, sem custo escondido. */
  const voz89 = () => (E.voz89 = E.voz89 || {limpo: '', limpoInfo: '', textoNarr: '',
    vozSel: '', vel: 0, gerada: '', status: '', estado: null});
  async function estadoVoz89() {
    const v = voz89();
    if (!v.estado) v.estado = await api('/api/voz/estado');
    return v.estado;
  }
  function usarAudio89(nome) {
    ['ed-mus', 'm-mus'].forEach(id => {
      const s = document.getElementById(id); if (!s) return;
      if (nome && ![...s.options].some(o => o.value === nome)) s.add(new Option(nome, nome));
      s.value = nome; s.dispatchEvent(new Event('change', {bubbles: true}));
    });
    confirmar();
  }
  async function legendaDaVoz89() {
    if (!total()) return aviso('Coloque um clipe na linha do tempo primeiro.', true);
    if (!E.musica) return aviso('Escolha ou grave a narração primeiro: ela é o bloco verde (GRAVAR ÁUDIO na barra, ou ÁUDIO → Procurar áudio). Depois volte aqui.', true);
    const caixa = document.getElementById('ed-leg-voz-txt');
    const status = document.getElementById('ed-leg-voz-status');
    if (status) status.textContent = (caixa && caixa.value.trim()) ? 'Ouvindo as pausas da sua gravação…' : 'Transcrevendo neste PC… cerca de 12 segundos por minuto de áudio.';
    const r = await api('/api/voz/legenda', {method: 'POST',
      body: JSON.stringify({musica: E.musica, texto: caixa ? caixa.value : '',
        desloc: E.musIni || 0})});
    if (r.erro) { if (status) status.textContent = r.erro; return aviso(r.erro, true); }
    E.legendas = (r.legendas || []).map(x => ({id: ++E.n, ini: x.ini, fim: x.fim, texto: x.texto}));
    E.selLeg = -1;
    Object.assign(E.estiloLeg, ESTILO0);  // grande e contrastada, para 45+
    sincEstilo();
    document.getElementById('ed-leg-det').classList.remove('aberto');
    tudo();
    aviso(E.legendas.length + ' legendas criadas (' + (r.origem || 'pela voz') +
      '). Confira e ajuste texto e tempos na linha do tempo — está tudo editável.');
  }
  function htmlLimpeza89() {
    const v = voz89();
    return `<div class="ed-aud-op" style="display:block"><span><b>Ouvir antes / depois da limpeza</b>
      <small>Gera um arquivo novo com os tratamentos marcados acima (ruído, pausa longa, voz e volume parelho). O original fica guardado, sem tocar.</small></span>
      <div class="row"><button type="button" class="sec" data-voz-acao="limpar">Gerar o limpo e ouvir</button>
      ${v.limpo ? `<button type="button" data-voz-acao="usar-limpo">Usar o limpo no lugar</button>
      <button type="button" class="sec" data-voz-acao="apagar-limpo">Apagar o limpo</button>` : ''}</div>
      ${E.musica ? `<small>Original: <b>${esc(E.musica)}</b></small><br><audio controls preload="none" src="/musicas/${encodeURIComponent(E.musica)}" style="width:100%"></audio>` : '<small>Escolha a narração no grupo 1 primeiro.</small>'}
      ${v.limpo ? `<small>Limpo: <b>${esc(v.limpo)}</b> ${esc(v.limpoInfo)}</small><br><audio controls preload="none" src="/musicas/${encodeURIComponent(v.limpo)}" style="width:100%"></audio>` : ''}
      <small data-voz-status>${esc(v.status || '')}</small></div>`;
  }
  function htmlNarracao89() {
    const v = voz89(), est = v.estado || {};
    const vozes = est.vozes_windows || [];
    return `<h4>5 · Voz narrada gerada (sem gravar)</h4>
      <small>${esc(est.narracao_resumo || 'Voz gerada do próprio Windows, sem custo. Não é a sua voz clonada.')}
      Voz de IA com a sua chave (Minha chave de IA) entra depois por aqui — nada é chamado nem cobrado sem você clicar e confirmar o custo antes.</small>
      <textarea data-voz-campo="textoNarr" rows="3" style="width:100%;box-sizing:border-box"
        placeholder="Escreva a narração. Ex.: Olha esse apoio para a barriga, firme e macio.">${esc(v.textoNarr)}</textarea>
      <div class="row"><label class="field">Voz do Windows<select data-voz-campo="vozSel">
        <option value="">Automática (português, se houver)</option>
        ${vozes.map(x => `<option value="${esc(x.nome)}"${x.nome === v.vozSel ? ' selected' : ''}>${esc(x.nome)} (${esc(x.cultura)})</option>`).join('')}
        </select></label>
      <label class="field">Velocidade<select data-voz-campo="vel">
        ${[[-2, 'Bem devagar'], [-1, 'Devagar'], [0, 'Normal'], [1, 'Rápida']].map(([n, t]) =>
          `<option value="${n}"${+v.vel === n ? ' selected' : ''}>${t}</option>`).join('')}
        </select></label>
      <button type="button" data-voz-acao="narrar">Gerar narração (voz gerada)</button>
      ${v.gerada ? `<button type="button" class="sec" data-voz-acao="apagar-gerada">Apagar a gerada</button>` : ''}</div>
      <small>Depois de gerar, ela vira o bloco verde e você pode criar a legenda dela na gaveta LEGENDA → “Legenda pela voz”. O arquivo fica na pasta de músicas e pode ser apagado aqui.</small>`;
  }
  async function cliqueVoz89(acao) {
    const v = voz89();
    const dizer = t => { v.status = t; const s = document.querySelector('[data-voz-status]');
      if (s) s.textContent = t; };
    if (acao === 'limpar') {
      if (!E.musica) return aviso('Escolha a narração no grupo 1 primeiro.', true);
      const c = E.audioCfg;
      if (!(c.ruido || c.gate || c.silencio || c.eq || c.comp || c.deesser || c.loudness))
        return aviso('Marque pelo menos um tratamento acima (sugestão: Redução de ruído + Encurtar silêncios + Volume final parelho) e toque de novo.', true);
      dizer('Limpando…');
      const r = await api('/api/voz/limpar-previa', {method: 'POST',
        body: JSON.stringify({musica: E.musica, audio: {...E.audioCfg}})});
      if (r.erro) { dizer(r.erro); return aviso(r.erro, true); }
      v.limpo = r.nome;
      v.limpoInfo = '(' + String(r.dur_antes).replace('.', ',') + 's → ' +
        String(r.dur_depois).replace('.', ',') + 's' +
        (r.volume_antes != null && r.volume_depois != null
          ? ', volume médio ' + String(r.volume_antes).replace('.', ',') + ' dB → ' +
            String(r.volume_depois).replace('.', ',') + ' dB' : '') + ')';
      v.status = 'Pronto: ouça o original e o limpo. Gostou? “Usar o limpo no lugar”.';
      renderAudio();
    }
    else if (acao === 'usar-limpo' && v.limpo) {
      usarAudio89(v.limpo);
      aviso('Áudio limpo no bloco verde. O original continua guardado na pasta de músicas.');
      renderAudio();
    }
    else if (acao === 'apagar-limpo' || acao === 'apagar-gerada') {
      const nome = acao === 'apagar-limpo' ? v.limpo : v.gerada;
      const r = await api('/api/voz/apagar', {method: 'POST', body: JSON.stringify({nome})});
      if (r.erro) return aviso(r.erro, true);
      if (acao === 'apagar-limpo') { v.limpo = ''; v.limpoInfo = ''; } else v.gerada = '';
      v.status = 'Apagado: ' + nome;
      renderAudio();
    }
    else if (acao === 'narrar') {
      dizer('Gerando a narração com a voz do Windows…');
      const r = await api('/api/voz/narrar', {method: 'POST',
        body: JSON.stringify({texto: v.textoNarr, voz: v.vozSel, velocidade: +v.vel})});
      if (r.erro) { dizer(r.erro); return aviso(r.erro, true); }
      v.gerada = r.nome;
      v.status = 'Narração pronta: ' + r.nome + ' (' + r.rotulo + ').';
      usarAudio89(r.nome);
      aviso('Narração gerada no bloco verde (' + r.rotulo + '). Ouça e ajuste o volume clicando no bloco.');
      renderAudio();
    }
  }

  /* ---------------- camadas na linha do tempo ---------------- */
  const rotuloCam = c => TIPOS[c.tipo] + (c.tipo === 'foto' && c.foto ? ': ' + c.foto : '');
  function focarInlineCam() { const x = el.camadas.querySelector(`[data-inline-cam="${E.selCam}"]`); if (x) { x.focus(); x.select(); } }
  function focarInlineLeg() { const x = el.legendas.querySelector(`[data-inline-leg="${E.selLeg}"]`); if (x) { x.focus(); x.select(); } }

  /* ---------------- faixa A3: outro audio, volume proprio ---------------- */
  function pausarA3() { (E.audios3El || new Map()).forEach(a => { try { a.pause(); } catch {} }); }
  async function novaAudio3(quando) {
    if (!podeEditar('a3')) return;
    if (!E.segs.length) return aviso('Coloque pelo menos um clipe na linha do tempo primeiro.', true);
    if (!E.musicasLista.length) {
      const l = await api('/api/musicas'); E.musicasLista = Array.isArray(l) ? l : [];
    }
    const arquivo = E.musica || E.musicasLista[0];
    if (!arquivo) { aviso('Nenhum áudio na pasta de músicas ainda — procure um na gaveta ÁUDIO.', true); return abrirAudio(); }
    const ini = clamp(quando === undefined ? E.t : quando, 0, Math.max(0, total() - 0.5));
    E.audios3.push({id: ++E.n, arquivo, ini, fim: Math.min(total(), ini + 3), fonte: 0, vol: 80});
    E.selA3 = E.audios3.length - 1; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.selAj = -1;
    tudo();
    aviso('Áudio na faixa A3 — arraste o bloco, ajuste o volume ao lado. Ele mistura com A1 e A2 no vídeo final.');
  }
  function renderA3() {
    const caixa = el['a3-faixa']; if (!caixa) return;
    caixa.innerHTML = (E.audios3 || []).map((a, i) =>
      `<div class="ed-a3${i === E.selA3 ? ' sel' : ''}" data-a3="${i}" style="left:${a.ini * E.pps}px;width:${Math.max(18, (a.fim - a.ini) * E.pps)}px" title="A3 — arraste o bloco para mover e as bordas para ajustar o tempo"><i class="ed-h esq" data-h="esq"></i>♪ A3 · ${esc(a.arquivo)} · ${a.ini.toFixed(1).replace('.', ',')}–${a.fim.toFixed(1).replace('.', ',')} s<i class="ed-h dir" data-h="dir"></i></div>`).join('');
    caixa.querySelectorAll('.ed-a3').forEach(b => { b.onpointerdown = e => iniciarArrasteA3(e, +b.dataset.a3); });
  }
  function iniciarArrasteA3(e, i) {
    if (e.button !== 0) return;
    e.preventDefault(); e.stopPropagation();
    if (!podeEditar('a3')) return;
    const a = E.audios3[i], h = e.target.dataset.h, x0 = e.clientX, orig = {...a}, bloco = e.currentTarget, max = total();
    E.selA3 = i; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.selAj = -1; renderInsp(); marcar();
    try { bloco.setPointerCapture(e.pointerId); } catch {}
    bloco.onpointermove = ev => {
      const ds = (ev.clientX - x0) / E.pps, d = orig.fim - orig.ini;
      if (h === 'esq') { const novo = clamp(snapT(orig.ini + ds), 0, orig.fim - 0.3);
        a.fonte = Math.max(0, orig.fonte + (novo - orig.ini)); a.ini = novo; }
      else if (h === 'dir') a.fim = clamp(snapT(orig.fim + ds), orig.ini + 0.3, Math.max(orig.ini + 0.3, max));
      else { a.ini = clamp(snapT(orig.ini + ds), 0, Math.max(0, max - d)); a.fim = a.ini + d; bloco.classList.add('arrastando'); }
      bloco.style.left = a.ini * E.pps + 'px';
      bloco.style.width = Math.max(18, (a.fim - a.ini) * E.pps) + 'px';
      renderInsp();
    };
    bloco.onpointerup = () => { bloco.onpointermove = bloco.onpointerup = null; tudo(); };
  }
  function inspA3() {
    const a = E.audios3[E.selA3];
    const nomes = [...new Set([a.arquivo, ...E.musicasLista].filter(Boolean))];
    el.insp.innerHTML = `<b>Áudio A3</b>
      <div class="ed-grupo"><b>1 · Qual áudio</b><small>Ele toca junto com a voz dos clipes (A1) e o áudio escolhido (A2), cada um com seu volume.</small>
      <div class="row"><label class="field">Arquivo<select data-a3k="arquivo">${nomes.map(n => `<option value="${esc(n)}"${n === a.arquivo ? ' selected' : ''}>${esc(n)}</option>`).join('')}</select></label></div></div>
      <div class="ed-grupo"><b>2 · Quando toca</b><div class="row">
      <label class="field">Começa no segundo<input type="number" min="0" step="0.1" data-a3k="ini" value="${a.ini.toFixed(1)}"></label>
      <label class="field">Termina no segundo<input type="number" min="0" step="0.1" data-a3k="fim" value="${a.fim.toFixed(1)}"></label>
      <span class="calc">toca por <b data-calc="dur">${(a.fim - a.ini).toFixed(1).replace('.', ',')}s</b></span></div></div>
      <div class="ed-grupo"><b>3 · Volume</b><div class="row"><label class="field">Volume do A3 (%)<input type="range" min="0" max="200" step="5" data-a3k="vol" value="${a.vol ?? 80}"></label></div></div>
      <div class="row"><button type="button" class="sec" data-a="duplicar">Duplicar</button>
      <button type="button" class="sec" data-a="remover">Remover</button></div>`;
    el.insp.onchange = null;
    el.insp.oninput = ev => {
      const k = ev.target.dataset.a3k; if (!k) return;
      if (k === 'arquivo') { a.arquivo = ev.target.value; a.fonte = 0; pausarA3(); renderA3(); sincA3(true); return; }
      const v = parseFloat(ev.target.value); if (isNaN(v)) return;
      if (k === 'ini') { const novo = clamp(v, 0, a.fim - 0.3); a.fonte = Math.max(0, (a.fonte || 0) + (novo - a.ini)); a.ini = novo; }
      if (k === 'fim') a.fim = clamp(v, a.ini + 0.3, total());
      if (k === 'vol') a.vol = v;
      const d = el.insp.querySelector('[data-calc="dur"]');
      if (d) d.textContent = (a.fim - a.ini).toFixed(1).replace('.', ',') + 's';
      renderA3(); sincA3(true);
    };
    el.insp.onclick = ev => { const x = ev.target.closest('[data-a]')?.dataset.a; if (x) acao(x); };
  }
  function sincA3(forcar) {
    if (!E.audios3El) E.audios3El = new Map();
    (E.audios3 || []).forEach(a => {
      let elA = E.audios3El.get(a.id);
      if (!elA) { elA = new Audio(); elA.loop = true; E.audios3El.set(a.id, elA); }
      if (elA.dataset.arq !== a.arquivo) { elA.dataset.arq = a.arquivo;
        elA.src = '/musicas/' + encodeURIComponent(a.arquivo); }
      const ativo = faixaEfetiva('a3') && E.t >= a.ini && E.t <= a.fim;
      if (!ativo) { if (!elA.paused) elA.pause(); return; }
      const esperado = (a.fonte || 0) + (E.t - a.ini);
      elA.volume = clamp((a.vol ?? 80) / 100, 0, 1);
      if (forcar || Math.abs(elA.currentTime - esperado) > 0.4) {
        try { elA.currentTime = esperado; } catch {}
      }
      if (E.tocando && elA.paused) elA.play().catch(() => {});
      if (!E.tocando && !elA.paused) elA.pause();
    });
  }


  /* lote 78: remover fundo + melhorar imagem (um toque, antes/depois) */
  async function falarTratar(rota, corpo) {
    return api(rota, {method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(corpo)});
  }
  function acompanharTratar(job, caixa, aoPronto) {
    const mostrar = txt => { const s = caixa && caixa.querySelector('[data-tratar-status]');
      if (s) s.textContent = txt; };
    mostrar('Começando…');
    const timer = setInterval(async () => {
      const r = await falarTratar('/api/ferramentas/video-status', {job});
      if (r.erro && r.status !== 'erro') { clearInterval(timer); mostrar(r.erro); return; }
      mostrar((r.status || '') + '… ' + (r.pct || 0) + '%');
      if (r.status === 'erro') { clearInterval(timer); mostrar('Não deu: ' + (r.erro || '')); }
      else if (r.status === 'pronto') { clearInterval(timer); aoPronto(r.resultado || {}); }
    }, 800);
  }
  const htmlAntesDepois = r => `<div class="ed-antes-depois">
    <figure><img src="${esc(r.antes)}" alt="Antes"><figcaption>Antes</figcaption></figure>
    <figure><img src="${esc(r.depois)}" alt="Depois"><figcaption>Depois</figcaption></figure></div>
    <small>${esc(r.como || '')}</small>`;
  async function tratarFoto(c, modo, caixa) {
    const s = caixa && caixa.querySelector('[data-tratar-status]');
    if (s) s.textContent = modo === 'fundo' ? 'Removendo o fundo da foto…' : 'Melhorando a foto…';
    const r = await falarTratar('/api/ferramentas/foto-tratar',
      {foto: c.foto, modo, forte: !!(caixa && caixa.querySelector('[data-tratar-forte]')?.checked),
       ampliar: !!(caixa && caixa.querySelector('[data-tratar-ampliar]')?.checked), tol: c.fundo_tol || 0.18});
    if (r.erro) { if (s) s.textContent = r.erro; return; }
    const antiga = c.foto;
    c.foto = r.nome;
    if (modo === 'fundo') { c.espessura = 0; c.redondo = 0; }
    if (!E.fotos.includes(r.nome)) E.fotos.unshift(r.nome);
    E.imgs.clear();
    if (caixa) caixa.innerHTML = htmlAntesDepois(r)
      + `<p><small>Pronto: <b>${esc(r.nome)}</b> no lugar da foto (a original ${esc(antiga)} ficou guardada). Ctrl+Z desfaz.</small></p>`;
    renderCamadas(); cursor(); confirmar();
    aviso(modo === 'fundo' ? 'Fundo removido — a foto agora é transparente sobre o vídeo.'
      : 'Foto melhorada: nitidez, menos ruído e cor/luz.');
  }
  async function tratarVideoPedido(pedido, caixa, aoPronto) {
    const r = await falarTratar('/api/ferramentas/tratar-aplicar', pedido);
    if (r.erro) { const s = caixa && caixa.querySelector('[data-tratar-status]');
      if (s) s.textContent = r.erro; return; }
    acompanharTratar(r.job, caixa, aoPronto);
  }

  const TOPO_FAIXA = {v2: 118, v3: 146};
  const faixaCam = c => (c.faixa === 'v2' || c.faixa === 'v3') ? c.faixa : 'camadas';
  function renderCamadas() {
    const fim = [];  // pista livre dentro da faixa Camadas, para nao se sobreporem
    E.camadas.map((c, i) => i).filter(i => faixaCam(E.camadas[i]) === 'camadas')
      .sort((a, b) => E.camadas[a].t0 - E.camadas[b].t0).forEach(i => {
      const c = E.camadas[i]; let l = fim.findIndex(f => f <= c.t0 + 1e-6);
      if (l < 0) { l = fim.length; fim.push(0); }
      fim[l] = c.t0 + c.dur; c._lane = l;
    });
    el.camadas.innerHTML = E.camadas.map((c, i) => { const fx = faixaCam(c);
      const topo = fx === 'camadas' ? 260 + (c._lane || 0) * 28 : TOPO_FAIXA[fx];
      const rot = (fx === 'camadas' ? '' : fx.toUpperCase() + ' · ') + rotuloCam(c);
      return `<div class="ed-cam${i === E.selCam ? ' sel' : ''}" data-c="${i}" data-faixa="${fx}" style="left:${c.t0 * E.pps}px;width:${Math.max(18, c.dur * E.pps)}px;top:${topo}px;background:${COR_CAM[c.tipo]}" title="${TIPOS[c.tipo]}${fx === 'camadas' ? '' : ' na faixa ' + fx.toUpperCase()} — arraste o bloco para mover e as bordas para ajustar o tempo"><i class="ed-h esq" data-h="esq"></i>${(c.tipo === 'texto' || c.tipo === 'balao') ? `<input class="ed-inline" data-inline-cam="${i}" maxlength="80" value="${esc(c.texto)}" placeholder="Escreva aqui" title="Escreva direto na linha do tempo">` : esc(rot)}<i class="ed-h dir" data-h="dir"></i></div>`; }).join('');
    E._topAjuste = 260 + Math.max(1, fim.length) * 28 + 2;
    el.corpo.style.height = (E._topAjuste + (E.ajustesFaixa.length ? 32 : 4)) + 'px';
    el.camadas.querySelectorAll('.ed-cam').forEach(b => { b.onpointerdown = e => iniciarArrasteCam(e, +b.dataset.c); });
    el.camadas.querySelectorAll('[data-inline-cam]').forEach(x => {
      x.onpointerdown = e => { e.stopPropagation(); E.selCam = +x.dataset.inlineCam; E.selLeg = -1; E.selMus = false; renderInsp(); marcar(); };
      x.oninput = () => { E.camadas[+x.dataset.inlineCam].texto = x.value; cursor(); };
      x.onkeydown = e => { if (e.key === 'Enter') x.blur(); e.stopPropagation(); };
    });
  }

  /* ---------------- legendas ---------------- */
  const bandaCam = c => { const y = c.pos === 'personalizado' ? c.y : c.pos === 'centro' ? 50 : /topo/.test(c.pos) ? 10 : 80; return y < 30 ? 'topo' : y < 65 ? 'meio' : 'base'; };

  function avisosLeg(c) {  // conselhos para a legenda ficar fácil de ler
    const a = [], d = c.fim - c.ini, t = (c.texto || '').replace(/\s+/g, ' ').trim();
    if (d < 1.2) a.push('Muito curta: dá pouco tempo para ler (o ideal é pelo menos 1,2 s).');
    if (t.length / Math.max(d, 0.1) > 16) a.push('Rápida demais para ler com calma (mais de 16 letras por segundo).');
    if (t.length > 84) a.push('Texto longo: divida em duas legendas.');
    E.legendas.forEach(o => { if (o !== c && o.ini < c.fim - 0.01 && o.fim > c.ini + 0.01) a.push('Aparece ao mesmo tempo que outra legenda.'); });
    E.camadas.forEach(l => { if (l.t0 < c.fim && l.t0 + l.dur > c.ini && bandaCam(l) === E.estiloLeg.pos) a.push(`Pode cobrir ${TIPOS[l.tipo]} que aparece na mesma região da tela.`); });
    return [...new Set(a)];
  }

  function renderLegendas() {
    el.legendas.innerHTML = E.legendas.map((c, i) => `<div class="ed-lg${i === E.selLeg ? ' sel' : ''}${avisosLeg(c).length ? ' alerta' : ''}" data-l="${i}" style="left:${c.ini * E.pps}px;width:${Math.max(18, (c.fim - c.ini) * E.pps)}px" title="Legenda — arraste o bloco para mover e as bordas para ajustar o tempo"><i class="ed-h esq" data-h="esq"></i><input class="ed-inline" data-inline-leg="${i}" maxlength="200" value="${esc(c.texto)}" placeholder="Escreva a legenda aqui" title="Escreva direto na linha do tempo"><i class="ed-h dir" data-h="dir"></i></div>`).join('');
    el.legendas.querySelectorAll('.ed-lg').forEach(b => { b.onpointerdown = e => iniciarArrasteLeg(e, +b.dataset.l); });
    el.legendas.querySelectorAll('[data-inline-leg]').forEach(x => {
      x.onpointerdown = e => { e.stopPropagation(); E.selLeg = +x.dataset.inlineLeg; E.selCam = -1; E.selMus = false; renderInsp(); marcar(); };
      x.oninput = () => { E.legendas[+x.dataset.inlineLeg].texto = x.value; atualizarAvisosLeg(); cursor(); };
      x.onkeydown = e => { if (e.key === 'Enter') x.blur(); e.stopPropagation(); };
    });
  }

  function ordenarLeg(id) { E.legendas.sort((a, b) => a.ini - b.ini); if (id) E.selLeg = E.legendas.findIndex(x => x.id === id); }

  function iniciarArrasteLeg(e, i) {
    if (e.target.closest('input')) return;
    e.preventDefault(); e.stopPropagation();
    if (!podeEditar('legenda')) return;
    const c = E.legendas[i], h = e.target.dataset.h, x0 = e.clientX, orig = {ini: c.ini, fim: c.fim}, bloco = e.currentTarget, max = total();
    E.selLeg = i; E.selCam = -1; E.selMus = false; renderInsp(); marcar();
    bloco.setPointerCapture(e.pointerId);
    bloco.onpointermove = ev => {
      const ds = (ev.clientX - x0) / E.pps, d = orig.fim - orig.ini;
      if (h === 'esq') c.ini = clamp(snapT(orig.ini + ds), 0, orig.fim - 0.3);
      else if (h === 'dir') c.fim = clamp(snapT(orig.fim + ds), orig.ini + 0.3, Math.max(orig.ini + 0.3, max));
      else { c.ini = clamp(snapT(orig.ini + ds), 0, Math.max(0, max - d)); c.fim = c.ini + d; bloco.classList.add('arrastando'); }
      bloco.style.left = c.ini * E.pps + 'px'; bloco.style.width = Math.max(18, (c.fim - c.ini) * E.pps) + 'px';
      atualizarAvisosLeg();
    };
    bloco.onpointerup = () => { bloco.onpointermove = bloco.onpointerup = null; ordenarLeg(c.id); tudo(); };
  }

  function atualizarAvisosLeg() {
    const c = E.legendas[E.selLeg], caixa = el.insp.querySelector('.ed-avisos'); if (!c || !caixa) return;
    const av = avisosLeg(c);
    caixa.innerHTML = av.length ? av.map(x => `<p>⚠ ${esc(x)}</p>`).join('') : '<p class="ok">✓ Fácil de ler.</p>';
    el.insp.querySelectorAll('[data-k=ini]').forEach(x => { x.value = c.ini.toFixed(2); });
    el.insp.querySelectorAll('[data-k=fim]').forEach(x => { x.value = c.fim.toFixed(2); });
  }

  function inspLeg() {
    const c = E.legendas[E.selLeg];
    el.insp.innerHTML = `<b>Legenda ${E.selLeg + 1}</b>
      <div class="ed-grupo"><b>1 · O texto</b><small>Escreva direto no bloco amarelo da legenda, na linha do tempo. O estilo de todas fica na gaveta LEGENDA.</small></div>
      <div class="ed-grupo"><b>2 · Quando aparece</b><div class="row">
      <label class="field">Começa no segundo<input data-k="ini" type="number" min="0" step="0.1" value="${c.ini.toFixed(1)}"></label>
      <label class="field">Termina no segundo<input data-k="fim" type="number" min="0" step="0.1" value="${c.fim.toFixed(1)}"></label>
      <span class="calc">fica <b data-calc="dur">${(c.fim - c.ini).toFixed(1).replace('.', ',')}s</b> na tela</span></div></div>
      <div class="ed-avisos"></div>
      <div class="row"><button type="button" class="sec" data-a="dividir">Dividir no cursor</button><button type="button" class="sec" data-a="duplicar">Duplicar</button><button type="button" class="sec" data-a="remover">Remover</button></div>`;
    sincEstilo();
    atualizarAvisosLeg();
    el.insp.oninput = ev => {
      const k = ev.target.dataset.k; if (!k) return;
      const v = k === 'texto' ? ev.target.value : parseFloat(ev.target.value);
      if (k !== 'texto' && isNaN(v)) return;
      c[k] = v; if (c.fim < c.ini + 0.3) c.fim = c.ini + 0.3;
      const d = el.insp.querySelector('[data-calc="dur"]');
      if (d) d.textContent = (c.fim - c.ini).toFixed(1).replace('.', ',') + 's';
      renderLegendas(); marcar(); atualizarAvisosLeg(); cursor();
    };
    el.insp.onchange = () => { ordenarLeg(c.id); tudo(); };
    el.insp.onclick = ev => { const a = ev.target.closest('[data-a]')?.dataset.a; if (a) acao(a); };
    if (!c.texto) focarInlineLeg();
  }

  function acaoLeg(a) {
    const c = E.legendas[E.selLeg]; if (!c) return;
    if (a === 'remover') { E.legendas.splice(E.selLeg, 1); E.selLeg = -1; }
    if (a === 'duplicar') {
      const d = c.fim - c.ini, ini = Math.min(c.fim + 0.05, Math.max(0, total() - 0.3));
      E.legendas.push({...c, id: ++E.n, ini, fim: Math.min(total(), ini + d)}); ordenarLeg(E.n);
    }
    if (a === 'dividir') {
      if (E.t <= c.ini + 0.3 || E.t >= c.fim - 0.3) return aviso('Coloque o cursor dentro da legenda (longe das pontas) para dividir.', true);
      const p = c.texto.split(' '), meio = Math.ceil(p.length / 2), fim = c.fim;
      c.fim = E.t; c.texto = p.slice(0, meio).join(' ');
      E.legendas.push({id: ++E.n, ini: E.t, fim, texto: p.slice(meio).join(' ')}); ordenarLeg(c.id);
    }
    tudo();
  }

  function lerSRT(txt) {  // lê arquivos .srt e .vtt
    const out = [], tempo = (h, m, s, ms) => (+h || 0) * 3600 + (+m) * 60 + (+s) + (+String(ms).padEnd(3, '0').slice(0, 3)) / 1000;
    txt.replace(/^\uFEFF/, '').replace(/\r/g, '').split(/\n\s*\n/).forEach(b => {
      const l = b.trim().split('\n'), i = l.findIndex(x => x.includes('-->')); if (i < 0) return;
      const m = l[i].match(/(?:(\d+):)?(\d+):(\d+)[,.](\d+)\s*-->\s*(?:(\d+):)?(\d+):(\d+)[,.](\d+)/); if (!m) return;
      const texto = l.slice(i + 1).join('\n').replace(/<[^>]+>/g, '').trim();
      if (texto) out.push({ini: tempo(m[1], m[2], m[3], m[4]), fim: tempo(m[5], m[6], m[7], m[8]), texto});
    });
    return out;
  }

  function distribuirTexto() {
    const linhas = document.getElementById('ed-leg-txt').value.split('\n').map(x => x.trim()).filter(Boolean);
    if (!linhas.length) return aviso('Digite pelo menos uma frase (uma por linha).', true);
    if (!total()) return aviso('Coloque um clipe na linha do tempo primeiro.', true);
    const de = clamp(parseFloat(document.getElementById('ed-leg-de').value) || 0, 0, total() - 0.5);
    const ate = clamp(parseFloat(document.getElementById('ed-leg-ate').value) || total(), de + 0.5, total());
    const peso = linhas.map(l => Math.max(l.length, 12)), soma = peso.reduce((a, b) => a + b, 0), span = ate - de;
    let durs = peso.map(p => Math.max(1.2, span * p / soma)); const f = span / durs.reduce((a, b) => a + b, 0); durs = durs.map(d => d * f);
    let t = de;
    E.legendas = linhas.map((texto, i) => { const ini = t; t += durs[i]; return {id: ++E.n, ini, fim: Math.max(ini + 0.3, t - 0.05), texto}; });
    E.selLeg = -1; aviso(`${linhas.length} legendas criadas. Ajuste o tempo na linha do tempo.`); document.getElementById('ed-leg-det').classList.remove('aberto'); tudo();
  }

  const campoEs = (k, rot, tipo, extra = '') => `<label class="field">${rot}<input data-es="${k}" type="${tipo}" ${extra}></label>`;
  function montarEstilo() {
    const caixaEs = document.getElementById('ed-es'); if (!caixaEs) return;
    caixaEs.innerHTML = '<div class="ed-grupo"><b>Letra</b><div class="row">'
      + `<label class="field">Fonte (Biblioteca → Fontes)<select data-es="fonte">${FONTES_BIB.map(f => `<option value="${f[0]}">${f[1]}</option>`).join('')}</select></label>`
      + campoEs('tam', 'Tamanho da letra', 'range', 'min="40" max="140" step="2"')
      + campoEs('cor', 'Cor da letra', 'color')
      + `<label class="chk"><input type="checkbox" data-es="negrito"> Negrito</label>`
      + campoEs('contorno', 'Cor do contorno', 'color') + campoEs('esp', 'Espessura do contorno', 'range', 'min="0" max="14" step="1"')
      + '</div><small>Espessura 0 = sem contorno.</small></div>'
      + '<div class="ed-grupo"><b>Onde fica</b><div class="row">'
      + `<label class="field">Posição<select data-es="pos"><option value="topo">Em cima</option><option value="meio">No meio</option><option value="base">Embaixo</option></select></label>`
      + campoEs('dy', 'Subir/descer (%)', 'range', 'min="-30" max="30" step="1"')
      + campoEs('larg', 'Largura máxima (%)', 'range', 'min="50" max="95" step="1"')
      + '</div></div>'
      + '<div class="ed-grupo"><b>Fundo e animação</b><div class="row">'
      + `<label class="chk"><input type="checkbox" data-es="caixa"> Fundo da legenda</label>` + campoEs('cor_caixa', 'Cor da caixa', 'color') + campoEs('op_caixa', 'Opacidade da caixa (%)', 'range', 'min="0" max="100" step="5"')
      + `<label class="field">Entrada e saída<select data-es="anim"><option value="nenhuma">Sem animação</option><option value="fade">Transição suave</option></select></label>`
      + '</div><small>Sem fundo, a cor e a opacidade da caixa ficam desligadas junto.</small></div>';
    sincEstilo();
  }
  function sincEstilo() { document.querySelectorAll('[data-es]').forEach(x => { const v = E.estiloLeg[x.dataset.es]; if (x.type === 'checkbox') x.checked = !!v; else x.value = v;
      if (x.dataset.es === 'cor_caixa' || x.dataset.es === 'op_caixa') x.disabled = !E.estiloLeg.caixa; }); }

  const imagemLeg = texto => {  // o desenho da legenda vem do servidor (igual ao vídeo final)
    const chave = JSON.stringify([texto, E.estiloLeg, E.aspecto]);
    let r = E.imgsLeg.get(chave);
    if (!r) {
      if (E.imgsLeg.size > 200) E.imgsLeg.clear();
      r = {img: new Image(), ok: false}; E.imgsLeg.set(chave, r);
      api('/api/editor/legenda', {method: 'POST', body: JSON.stringify({texto, estilo: E.estiloLeg, aspecto: E.aspecto})}).then(j => { if (j.url) { r.img.onload = () => { r.ok = true; }; r.img.src = j.url; } });
    }
    return r.ok ? r.img : null;
  };

  function desenharLegendas() {
    const cw = el.cv.width, ch = el.cv.height, k = cw / TAM[E.aspecto][0], est = E.estiloLeg;
    const c = [...E.legendas].reverse().find(x => x.texto.trim() && E.t >= x.ini && E.t <= x.fim);  // se duas coincidem, vale a mais nova
    const img = c && imagemLeg(c.texto);
    if (img) {
      const w = img.naturalWidth * k, h = img.naturalHeight * k, cy = clamp((POSL[est.pos] + est.dy / 100) * ch, h / 2, ch - h / 2);
      let a = 1;
      if (est.anim === 'fade') a = Math.min(1, (E.t - c.ini) / 0.15, (c.fim - E.t) / 0.15);
      ctx.globalAlpha = clamp(a, 0, 1); ctx.drawImage(img, (cw - w) / 2, cy - h / 2, w, h); ctx.globalAlpha = 1;
    }
  }

  function marcar() {
    el.faixa.querySelectorAll('.ed-bloco').forEach((b, i) => b.classList.toggle('sel', i === E.sel && E.selCam < 0 && E.selLeg < 0 && !E.selMus));
    el['musica-faixa'].querySelectorAll('.ed-mus').forEach((b, i) => b.classList.toggle('sel', !!E.selMus && i === E.selPeca));
    el.legendas.querySelectorAll('.ed-lg').forEach((b, i) => b.classList.toggle('sel', i === E.selLeg));
    el.camadas.querySelectorAll('.ed-cam').forEach((b, i) => b.classList.toggle('sel', i === E.selCam));
    const cx3 = el['a3-faixa']; if (cx3) cx3.querySelectorAll('.ed-a3').forEach((b, i) => b.classList.toggle('sel', i === E.selA3));
    const cx = el['ajustes-faixa'];
    if (cx) cx.querySelectorAll('.ed-ajf').forEach((b, i) => b.classList.toggle('sel', i === E.selAj));
  }

  async function infoClip(clip) {
    if (!E.info[clip]) { const r = await api('/api/editor/info?n=' + encodeURIComponent(clip)); if (r.erro || !r.dur) return null; E.info[clip] = r; }
    return E.info[clip];
  }

  async function novaCamada(tipo, quando, faixa) {
    if (tipo === 'ajuste') return novaAjuste(quando);
    if (!podeEditar(faixa === 'v2' || faixa === 'v3' ? faixa : 'camadas')) return;
    if (!E.segs.length) return aviso('Coloque pelo menos um clipe na linha do tempo primeiro.', true);
    const c = {id: ++E.n, tipo, faixa: faixa === 'v2' || faixa === 'v3' ? faixa : 'camadas', t0: clamp(quando === undefined ? E.t : quando, 0, Math.max(0, total() - 0.5)), dur: 3, entrada: tipo === 'texto' ? 'fade' : 'pop', saida: 'fade', opac: 100, x: 50, y: 50, sem: false, ...PADRAO_CAM[tipo]};
    if (c.faixa !== 'camadas' && tipo === 'pip') Object.assign(c, {tam: 640, pos: 'centro', redondo: 0, espessura: 0, entrada: 'fade'});
    c.dur = Math.max(0.5, Math.min(3, total() - c.t0));
    if (['texto', 'balao', 'forma'].includes(tipo)) c.fonte = E.fontePadrao || 'arial';
    if (tipo === 'foto') c.foto = E.fotos[0] || '';
    if (tipo === 'pip') {
      c.clip = E.segs[Math.max(0, E.sel)].clip;
      const m = await infoClip(c.clip); if (!m) return aviso('Não consegui ler esse vídeo.', true);
      c.ini = 0; c.fim = m.dur; c.dur = Math.max(0.5, Math.min(c.dur, m.dur));
    }
    E.camadas.push(c); E.selCam = E.camadas.length - 1; E.selAj = -1; E.selA3 = -1;
    tudo(); if (tipo === 'texto' || tipo === 'balao') focarInlineCam();
  }

  function iniciarArrasteCam(e, i) {
    if (e.target.closest('input')) return;
    e.preventDefault(); e.stopPropagation();
    const c = E.camadas[i];
    if (!podeEditar(faixaCam(c))) return;
    const h = e.target.dataset.h, x0 = e.clientX, orig = {t0: c.t0, dur: c.dur, ini: c.ini}, bloco = e.currentTarget, max = total();
    const limite = c.tipo === 'pip' ? (c.fim - c.ini) / c.vel : 600;
    E.selCam = i; E.selLeg = -1; E.selMus = false; E.selAj = -1; renderInsp(); marcar();
    bloco.setPointerCapture(e.pointerId);
    bloco.onpointermove = ev => {
      const ds = (ev.clientX - x0) / E.pps;
      if (h === 'esq') { const t0 = clamp(snapT(orig.t0 + ds), c.tipo === 'pip' ? Math.max(0, orig.t0 - orig.ini / c.vel) : 0, orig.t0 + orig.dur - 0.3); c.dur = orig.dur - (t0 - orig.t0); c.t0 = t0; if (c.tipo === 'pip') c.ini = orig.ini + (t0 - orig.t0) * c.vel; }
      else if (h === 'dir') c.dur = clamp(snapT(orig.t0 + orig.dur + ds) - c.t0, 0.3, Math.min(limite, Math.max(0.3, max - c.t0)));
      else { c.t0 = clamp(snapT(orig.t0 + ds), 0, Math.max(0, max - c.dur)); bloco.classList.add('arrastando'); }
      bloco.style.left = c.t0 * E.pps + 'px'; bloco.style.width = Math.max(18, c.dur * E.pps) + 'px';
      renderInsp();
    };
    bloco.onpointerup = () => { bloco.onpointermove = bloco.onpointerup = null; tudo(); };
  }

  const campo = (c, k, rot, tipo = 'text', extra = '') => `<label class="field">${rot}<input data-k="${k}" type="${tipo}" value="${esc(String(c[k] ?? ''))}" ${extra}></label>`;
  const seletor = (c, k, rot, ops) => `<label class="field">${rot}<select data-k="${k}">${ops.map(([v, t]) => `<option value="${esc(v)}"${String(c[k]) === String(v) ? ' selected' : ''}>${esc(t)}</option>`).join('')}</select></label>`;

  function inspCam() {
    const c = E.camadas[E.selCam];
    const f = (k, r, t, x) => campo(c, k, r, t, x), s = (k, r, o) => seletor(c, k, r, o);
    if (['texto', 'balao', 'forma'].includes(c.tipo) && !c.fonte) c.fonte = E.fontePadrao || 'arial';
    const fonteSel = ['texto', 'balao', 'forma'].includes(c.tipo)
      ? s('fonte', 'Fonte (Biblioteca)', FONTES_BIB.map(x => [x[0], x[1]])) : '';
    const sem = `<label class="chk"><input type="checkbox" data-k="sem"${c.sem ? ' checked' : ''}> sem cor</label>`;
    const cores = f('contorno', 'Contorno', 'color') + f('espessura', 'Espessura', 'number', 'min="0" max="30"');
    const estiloUnico = campos => `<div class="ed-estilo-unico"><b>Estilo</b><div class="row">${campos}</div></div>`;
    let corpo = '', estilo = '';
    if (c.tipo === 'texto') { corpo = '<p><small>Escreva direto no bloco do texto, na linha do tempo.</small></p>'; estilo = fonteSel + f('tam', 'Tamanho', 'number', 'min="20" max="400"') + f('cor_texto', 'Cor do texto', 'color') + cores; }
    if (c.tipo === 'balao') { corpo = '<p><small>Escreva direto no bloco do balão, na linha do tempo.</small></p>' + s('ponta', 'Ponta', [['baixo-esq', 'Baixo à esquerda'], ['baixo-dir', 'Baixo à direita'], ['cima-esq', 'Cima à esquerda'], ['cima-dir', 'Cima à direita'], ['sem', 'Sem ponta']]);
      estilo = fonteSel + f('tam', 'Tamanho', 'number', 'min="20" max="300"') + f('cor_texto', 'Cor do texto', 'color') + f('enche', 'Encher', 'color') + sem + cores; }
    if (c.tipo === 'forma') { corpo = s('forma', 'Forma / elemento', [['retangulo', 'Retângulo'], ['arredondado', 'Retângulo arredondado'], ['circulo', 'Círculo'], ['pentagono', 'Pentágono'], ['estrela', 'Estrela'], ['linha', 'Linha'], ['seta-direita', 'Seta para a direita'], ['seta-baixo', 'Seta para baixo'], ['seta-cima', 'Seta para cima'], ['selo', 'Selo (redondo serrilhado)'], ['coracao', 'Coração'], ['certo', 'Certo (check no círculo)'], ['moldura', 'Moldura'], ['faixa', 'Faixa (banner)'], ['losango', 'Losango'], ['nuvem', 'Nuvem'], ['pata', 'Patinha do pet'], ['gota', 'Gota']])
      + f('texto', 'Texto no elemento (opcional)', 'text', 'maxlength="60"');
      estilo = fonteSel + f('tam', 'Tamanho', 'number', 'min="20" max="1500"') + f('enche', 'Encher', 'color') + f('cor_texto', 'Cor do texto', 'color') + sem + cores + (c.forma === 'arredondado' ? f('redondo', 'Redondo (px)', 'number', 'min="0" max="300"') : ''); }
    if (c.tipo === 'foto') { corpo = s('foto', 'Foto', [['', 'Escolha a foto...'], ...E.fotos.map(n => [n, n])]);
      estilo = f('tam', 'Largura', 'number', 'min="20" max="1500"') + f('redondo', 'Redondo (px)', 'number', 'min="0" max="300"') + cores; }
    if (c.tipo === 'pip') {
      // numeros limpos: 1,8 e nao 1.8005000000000037
      ['t0', 'dur', 'ini', 'fim'].forEach(k => { c[k] = Math.round((+c[k] || 0) * 10) / 10; });
      if (c.entrada === 'pop') c.entrada = 'fade';  // no PiP, pop sempre foi fade
      const seg = v => v.toFixed(1).replace('.', ',') + 's';
      const fn = (k, r) => `<label class="field">${r}<input data-k="${k}" type="number" min="0" step="0.1" value="${c[k].toFixed(1)}"></label>`;
      const grupo = (titulo, dentro, nota) => `<div class="ed-grupo"><b>${titulo}</b>${nota ? `<small>${nota}</small>` : ''}<div class="row">${dentro}</div></div>`;
      corpo = grupo('1 · Qual vídeo',
          s('clip', 'Vídeo do PiP', [...new Set([c.clip, ...E.lista.slice(0, 5)].filter(Boolean))].map(n => [n, nome(n)]))
          + fn('ini', 'Começa no segundo') + fn('fim', 'Termina no segundo')
          + `<span class="calc">trecho de <b data-calc="trecho">${seg(Math.max(0, (c.fim - c.ini) / c.vel))}</b></span>`
          + s('vel', 'Velocidade', VELS.map(v => [v, v + 'x'])),
          'O pedaço desse vídeo que vai aparecer por cima.')
        + grupo('2 · Quando aparece',
          fn('t0', 'Aparece no segundo') + fn('dur', 'Fica por (s)')
          + `<span class="calc">some no segundo <b data-calc="some">${seg(c.t0 + c.dur)}</b></span>`
          + s('entrada', 'Como entra', [['fade', 'Aparecer (fade)'], ['nenhuma', 'Sem animação']])
          + s('saida', 'Como sai', [['fade', 'Sumir (fade)'], ['nenhuma', 'Sem animação']]))
        + grupo('3 · Onde e tamanho',
          s('pos', 'Posição', POS)
          + (c.pos === 'personalizado' ? f('x', 'X (%)', 'number', 'min="0" max="100"') + f('y', 'Y (%)', 'number', 'min="0" max="100"') : '')
          + f('tam', 'Largura', 'number', 'min="40" max="1500"')
          + f('redondo', 'Cantos redondos (px)', 'number', 'min="0" max="300"')
          + f('contorno', 'Cor do contorno', 'color')
          + f('espessura', 'Espessura do contorno', 'number', 'min="0" max="30"'),
          'Espessura 0 = sem contorno.')
        + `<div class="ed-grupo"><b>Combinações prontas</b><small>Um toque ajusta posição, largura e entrada juntos. Depois é só afinar.</small>
          <div class="ed-presets">
            <button type="button" class="sec" data-pip-preset="canto-pequeno">Canto pequeno</button>
            <button type="button" class="sec" data-pip-preset="canto-grande">Canto grande</button>
            <button type="button" class="sec" data-pip-preset="embaixo-grande">Embaixo grande</button>
          </div></div>`
        + grupo('4 · Som e transparência',
          `<label class="chk"><input type="checkbox" data-k="som"${c.som ? ' checked' : ''}> Com som</label>
           <label class="field">Volume do PiP (%)<input data-k="vol" type="range" min="0" max="200" step="5" value="${c.vol ?? 100}"${c.som ? '' : ' disabled'}></label>`
          + `<label class="field">Opacidade<input data-k="opac" type="range" min="10" max="100" step="5" value="${c.opac}"></label>`,
          c.som ? '' : 'Sem som: o volume fica desligado junto.');
    }
    if (c.tipo !== 'pip') {
      ['t0', 'dur'].forEach(k => { c[k] = Math.round((+c[k] || 0) * 10) / 10; });
      const seg = v => v.toFixed(1).replace('.', ',') + 's';
      const fn = (k, r) => `<label class="field">${r}<input data-k="${k}" type="number" min="0" step="0.1" value="${c[k].toFixed(1)}"></label>`;
      const grupo = (titulo, dentro, nota) => `<div class="ed-grupo"><b>${titulo}</b>${nota ? `<small>${nota}</small>` : ''}<div class="row">${dentro}</div></div>`;
      const oque = {texto: '1 · O texto', balao: '1 · O balão', forma: '1 · A forma', foto: '1 · A foto'}[c.tipo];
      corpo = grupo(oque, corpo)
        + grupo('2 · Quando aparece',
            fn('t0', 'Aparece no segundo') + fn('dur', 'Fica por (s)')
            + `<span class="calc">some no segundo <b data-calc="some">${seg(c.t0 + c.dur)}</b></span>`
            + s('entrada', 'Como entra', [['fade', 'Aparecer (fade)'], ['pop', 'Surgir (pulinho)'], ['nenhuma', 'Sem animação']])
            + s('saida', 'Como sai', [['fade', 'Sumir (fade)'], ['nenhuma', 'Sem animação']]))
        + grupo('3 · Onde e tamanho',
            s('pos', 'Posição', POS)
            + (c.pos === 'personalizado' ? f('x', 'X (%)', 'number', 'min="0" max="100"') + f('y', 'Y (%)', 'number', 'min="0" max="100"') : '')
            + estilo,
            'Espessura 0 = sem contorno.' + (c.sem !== undefined ? ' “Sem cor” desliga o preenchimento.' : ''))
        + grupo('4 · Transparência',
            `<label class="field">Opacidade<input data-k="opac" type="range" min="10" max="100" step="5" value="${c.opac}"></label>`);
    }
    const comum = '';
    if (c.tipo === 'pip' || c.tipo === 'foto') {
      corpo = `<div class="ed-grupo"><b>Faixa (empilhamento)</b><small>V2 fica por cima do vídeo principal; V3, por cima do V2; Camadas, por cima de tudo.</small><div class="row">${s('faixa', 'Faixa', [['v2', 'V2 Vídeo'], ['v3', 'V3 Vídeo'], ['camadas', 'Camadas']])}</div></div>` + corpo;
    }
    const grupoTratar = (c.tipo === 'pip' || c.tipo === 'foto') ? `<details class="mais ed-grupo"><summary>Remover fundo e melhorar</summary>
      <small>${c.tipo === 'foto' ? 'Um toque: a foto fica transparente sobre o vídeo, ou mais nítida e viva. A original fica guardada.'
        : 'Um toque: gera um vídeo transparente (sem fundo) ou melhorado e troca aqui. O original fica guardado.'}</small>
      <div class="row">
      <button type="button" class="sec" data-tratar="fundo">✂ Remover fundo</button>
      <button type="button" class="sec" data-tratar="melhorar">✨ Melhorar imagem</button>
      <label class="chk"><input type="checkbox" data-tratar-forte> forte</label>
      <label class="chk"><input type="checkbox" data-tratar-ampliar> ampliar 2x</label>
      ${c.tipo === 'pip' ? '<label class="chk"><input type="checkbox" data-tratar-pesado> segmentação pesada (quadro a quadro, demora)</label>' : ''}
      </div><div data-tratar-caixa><small data-tratar-status></small></div></details>` : '';
    el.insp.innerHTML = `<b>${TIPOS[c.tipo]} ${E.selCam + 1}</b>${corpo}${grupoTratar}
      ${'<div class="ed-grupo"><b>5 · Animação</b><small>Keyframe guarda opacidade e posição num ponto; entre dois pontos, muda sozinho.</small>'}
      <div class="row"><button type="button" class="sec" data-kf-cam>+ Keyframe no cursor (opacidade e posição)</button></div>
      <div class="ed-kf">${(c.kf || []).map((p, k) =>
        `<button type="button" class="sec" data-kf-cam-rem="${k}" title="Clique para remover">◆ ${fmt(p.t)} · ${Math.round(p.opac)}% · ${Math.round(p.x)},${Math.round(p.y)} ✕</button>`).join('')}
        ${(c.kf || []).length ? '<small>Entre os pontos, opacidade e posição mudam sozinhas.</small>' : '<small>Sem keyframes: fica parado onde está.</small>'}</div></div>
      <div class="row"><button type="button" class="sec" data-a="duplicar">Duplicar</button><button type="button" class="sec" data-a="remover">Remover</button></div>`;
    el.insp.onchange = null;
    el.insp.oninput = async ev => {
      const k = ev.target.dataset.k; if (!k) return;
      const t = ev.target, v = t.type === 'checkbox' ? t.checked : (t.type === 'number' || t.type === 'range') ? parseFloat(t.value) : t.value;
      if (typeof v === 'number' && isNaN(v)) return;
      c[k] = (k === 'vel') ? +v : v;
      if (k === 'clip') { const m = await infoClip(c.clip); if (m) { c.ini = 0; c.fim = m.dur; c.dur = Math.min(c.dur, m.dur); } }
      if (c.tipo === 'pip') { const m = E.info[c.clip]; if (m) { c.ini = clamp(c.ini, 0, m.dur - 0.2); c.fim = clamp(c.fim, c.ini + 0.2, m.dur); c.dur = Math.min(c.dur, (c.fim - c.ini) / c.vel); } }
      if (['pos', 'forma', 'clip', 'sem', 'som', 'faixa'].includes(k)) inspCam();
      { const so = el.insp.querySelector('[data-calc="some"]');
        if (so) so.textContent = Math.max(0, c.t0 + c.dur).toFixed(1).replace('.', ',') + 's'; }
      if (c.tipo === 'pip') {
        const seg = v => Math.max(0, v).toFixed(1).replace('.', ',') + 's';
        const tr = el.insp.querySelector('[data-calc="trecho"]'), so = el.insp.querySelector('[data-calc="some"]');
        if (tr) tr.textContent = seg((c.fim - c.ini) / c.vel);
        if (so) so.textContent = seg(c.t0 + c.dur);
        ['ini', 'fim', 't0', 'dur'].forEach(x => { const i = el.insp.querySelector(`[data-k="${x}"]`); if (i && i !== t) i.value = (+c[x]).toFixed(1); });
      }
      renderCamadas(); sincPips(true); cursor();
    };
    el.insp.onclick = ev => {
      const modoTratar = ev.target.closest('[data-tratar]')?.dataset.tratar;
      if (modoTratar) {
        const caixa = el.insp.querySelector('[data-tratar-caixa]');
        if (c.tipo === 'foto') { tratarFoto(c, modoTratar, el.insp); return; }
        const pedido = {clipe: c.clip, ini: c.ini, fim: c.fim, modo: modoTratar,
          tol: c.fundo_tol || 0.18, cor: c.fundo_cor || '',
          forte: !!el.insp.querySelector('[data-tratar-forte]')?.checked,
          ampliar: !!el.insp.querySelector('[data-tratar-ampliar]')?.checked,
          pesado: !!el.insp.querySelector('[data-tratar-pesado]')?.checked};
        const status = caixa.querySelector('[data-tratar-status]');
        status.textContent = 'Tirando um quadro para o antes/depois…';
        falarTratar('/api/ferramentas/tratar-previa', pedido).then(r => {
          if (r.erro) { status.textContent = r.erro; return; }
          if (r.cor) c.fundo_cor = r.cor;
          caixa.innerHTML = htmlAntesDepois(r)
            + `<p><small>${modoTratar === 'fundo'
                ? 'Tempo estimado: cerca de ' + (pedido.pesado ? r.estimativa_pesado_seg : r.estimativa_chroma_seg) + ' s.'
                : 'Tempo estimado: cerca de ' + r.estimativa_seg + ' s.'}</small></p>`
            + '<div class="row"><button type="button" data-tratar-aplicar>Aplicar de verdade</button></div>'
            + '<small data-tratar-status></small>';
          caixa.querySelector('[data-tratar-aplicar]').onclick = () => {
            tratarVideoPedido({...pedido, cor: c.fundo_cor || ''}, caixa, res => {
              c.clip = res.nome; c.ini = 0;
              infoClip(res.nome).then(m => { if (m) { c.fim = Math.min(m.dur, c.dur * c.vel); c.dur = Math.min(c.dur, m.dur); }
                E.pips.delete(c.id); tudo();
                aviso(modoTratar === 'fundo' ? 'Fundo removido: vídeo transparente no lugar. Ctrl+Z desfaz.'
                  : 'Imagem melhorada no lugar. Ctrl+Z desfaz.'); });
            });
          };
        });
        return;
      }
      const preset = ev.target.closest('[data-pip-preset]')?.dataset.pipPreset;
      if (preset && c.tipo === 'pip') {
        const combos = {
          'canto-pequeno': {pos: 'dir-base', tam: 260, redondo: 24, entrada: 'fade', saida: 'fade'},
          'canto-grande': {pos: 'dir-base', tam: 420, redondo: 32, entrada: 'fade', saida: 'fade'},
          'embaixo-grande': {pos: 'base', tam: 640, redondo: 32, entrada: 'fade', saida: 'fade'}};
        Object.assign(c, combos[preset]); inspCam(); renderCamadas(); sincPips(true); cursor(); confirmar();
        aviso('Combinação aplicada: posição, largura e entrada juntas. Afine do seu jeito.');
        return;
      }
      if (ev.target.closest('[data-kf-cam]')) {
        const u = clamp(E.t - c.t0, 0, c.dur);
        const [fx, fy] = c.pos === 'personalizado' ? [c.x, c.y]
          : [REL[c.pos][0] * 100, REL[c.pos][1] * 100];
        c.pos = 'personalizado'; c.x = fx; c.y = fy;
        c.kf = [...(c.kf || []).filter(p => Math.abs(p.t - u) > 0.05),
          {t: Math.round(u * 100) / 100, opac: c.opac, x: fx, y: fy}].sort((a, b) => a.t - b.t);
        inspCam(); confirmar();
        aviso('Keyframe em ' + fmt(u) + '. Mova o cursor, mude opacidade/posição (X/Y) e crie outro ponto.');
        return;
      }
      const rem = ev.target.closest('[data-kf-cam-rem]');
      if (rem) { c.kf.splice(+rem.dataset.kfCamRem, 1); inspCam(); confirmar(); return; }
      const a = ev.target.closest('[data-a]')?.dataset.a; if (a) acao(a);
    };
  }

  // atualiza os blocos no lugar (sem recriar), para o arraste não perder o mouse
  function ajustarPosicoes() {
    el.faixa.querySelectorAll('.ed-bloco').forEach((b, i) => {
      const s = E.segs[i];
      b.style.left = inicio(i) * E.pps + 'px'; b.style.width = dur(s) * E.pps + 'px'; b.querySelector('span').textContent = rotulo(s);
    });
    el.faixa.querySelectorAll('.ed-juncao').forEach(b => { const i = +b.dataset.j; b.style.left = (inicio(i) + tdur(i) / 2) * E.pps + 'px'; });
    el.faixa.querySelectorAll('.ed-trans-faixa').forEach(b => { const i = +b.dataset.tf; b.style.left = inicio(i) * E.pps + 'px'; b.style.width = tdur(i) * E.pps + 'px'; });
    el.corpo.style.width = Math.max(total() * E.pps + 240, el.linha.clientWidth) + 'px';
    cursor();
  }

  function cursor() {
    el.cursor.style.left = E.t * E.pps + 'px';
    const io = (E.entrada !== null && E.saida !== null && E.saida > E.entrada)
      ? ` · In–Out ${fmt(E.saida - E.entrada)}` : '';
    el.tempo.textContent = `${fmtTC(E.t)} / ${fmtTC(total())}${io}`;
    el.tempo.title = 'Tempo em horas:minutos:segundos:quadros (30 quadros por segundo)';
  }

  function buscarPorClique(e) {
    if (e.target.closest('.ed-bloco, .ed-cam, .ed-lg, .ed-juncao, .ed-trans-faixa, .ed-mus, .ed-marc, .ed-ajf, .ed-inout i')) return;
    const r = el.corpo.getBoundingClientRect();
    ir((e.clientX - r.left) / E.pps);
  }

  function iniciarArraste(e, i) {
    e.preventDefault(); e.stopPropagation();
    if (e.shiftKey && !e.target.dataset.h) {  // selecionar varios trechos
      E.selGrupo = (E.selGrupo || []).includes(i)
        ? E.selGrupo.filter(k => k !== i) : [...(E.selGrupo || []), i].sort((a, b) => a - b);
      E.sel = i; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.selAj = -1;
      renderLinha(); renderInsp(); confirmar();
      aviso(E.selGrupo.length + ' trecho(s) selecionado(s) — Delete remove todos, Ctrl+D duplica todos.');
      return;
    }
    if (!podeEditar('video')) return;
    const s = E.segs[i], h = e.target.dataset.h, x0 = e.clientX, orig = {ini: s.ini, fim: s.fim, durGap: s.durGap}, bloco = e.currentTarget;
    const larg = E.info[s.clip]?.dur ?? s.fim;
    const durOrig = dur(s), fimOrig = inicio(i) + durOrig;
    const modo = h && e.altKey ? 'roll' : !h && e.altKey ? 'slip' : !h && e.shiftKey ? 'slide' : '';
    const vizRoll = modo === 'roll' ? (h === 'dir' ? i + 1 : i - 1) : -1;
    const viz = modo === 'slide' ? {
      ant: E.segs[i - 1] ? {fim: E.segs[i - 1].fim, vel: E.segs[i - 1].vel, ini: E.segs[i - 1].ini,
        larg: E.info[E.segs[i - 1].clip]?.dur ?? E.segs[i - 1].fim} : null,
      prox: E.segs[i + 1] ? {ini: E.segs[i + 1].ini, vel: E.segs[i + 1].vel, fim: E.segs[i + 1].fim} : null} : null;
    let moveu = false;
    E.sel = i; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.selAj = -1; renderInsp(); marcar();
    bloco.setPointerCapture(e.pointerId);
    bloco.onpointermove = ev => {
      const dx = ev.clientX - x0;
      if (modo === 'roll') {  // Alt+borda: ajusta o corte entre dois trechos, total igual
        const outro = E.segs[vizRoll];
        if (!outro || s.buraco || outro.buraco) return;
        let ds = dx / E.pps;
        const ant = h === 'dir' ? s : outro, prox = h === 'dir' ? outro : s;
        const largAnt = E.info[ant.clip]?.dur ?? ant.fim;
        ds = clamp(ds, -(ant.fim - ant.ini - 0.2) / ant.vel, (largAnt - ant.fim) / ant.vel);
        ds = clamp(ds, -prox.ini / prox.vel, (prox.fim - prox.ini - 0.2) / prox.vel);
        if (!ant._roll0) { ant._roll0 = ant.fim; prox._roll0 = prox.ini; }
        ant.fim = ant._roll0 + ds * ant.vel; prox.ini = prox._roll0 + ds * prox.vel;
        moveu = Math.abs(dx) > 3; ajustarPosicoes(); renderInsp();
      } else if (h) {  // aparar pelas pontas (com snap na borda)
        const ds = dx / E.pps;
        if (s.buraco) {
          if (h === 'dir') s.durGap = clamp(snapT(fimOrig + ds) - inicio(i), 0.2, 600);
          moveu = true; ajustarPosicoes(); renderInsp();
        } else if (h === 'esq') {
          const borda = snapT(inicio(i) + ds);
          s.ini = clamp(orig.ini + (borda - inicio(i)) * s.vel, 0, s.fim - 0.2);
          moveu = true; ajustarPosicoes(); renderInsp();
        } else {
          const borda = snapT(fimOrig + ds);
          s.fim = clamp(orig.fim + (borda - fimOrig) * s.vel, s.ini + 0.2, larg);
          moveu = true; ajustarPosicoes(); renderInsp();
        }
      } else if (modo === 'slip') {  // Alt: desliza o conteudo, duracao e posicao ficam
        const ds = clamp(dx / E.pps * s.vel, -orig.ini, larg - orig.fim);
        s.ini = orig.ini + ds; s.fim = orig.fim + ds;
        moveu = Math.abs(dx) > 3; ajustarPosicoes(); renderInsp();
        if (E.seg === i) ir(E.t);
      } else if (modo === 'slide') {  // Shift: move empurrando os vizinhos, total fica
        let ds = dx / E.pps;
        if (viz.ant) ds = clamp(ds, -(viz.ant.fim - viz.ant.ini - 0.2) / viz.ant.vel, (viz.ant.larg - viz.ant.fim) / viz.ant.vel);
        else ds = clamp(ds, -(orig.fim - orig.ini - 0.2) / s.vel, (larg - orig.fim) / s.vel);
        if (viz.prox) ds = clamp(ds, -viz.prox.ini / viz.prox.vel, (viz.prox.fim - viz.prox.ini - 0.2) / viz.prox.vel);
        else ds = clamp(ds, -orig.ini / s.vel, (orig.fim - orig.ini - 0.2) / s.vel);
        if (viz.ant) E.segs[i - 1].fim = viz.ant.fim + ds * viz.ant.vel;
        else s.fim = clamp(orig.fim + ds * s.vel, orig.ini + 0.2, larg);
        if (viz.prox) E.segs[i + 1].ini = viz.prox.ini + ds * viz.prox.vel;
        else s.ini = clamp(orig.ini + ds * s.vel, 0, orig.fim - 0.2);
        moveu = Math.abs(dx) > 3; ajustarPosicoes(); renderInsp();
      } else if (Math.abs(dx) > 5 || moveu) {  // reordenar arrastando o bloco
        moveu = true; bloco.classList.add('arrastando'); bloco.style.transform = `translateX(${dx}px)`;
      }
    };
    bloco.onpointerup = ev => {
      bloco.onpointermove = bloco.onpointerup = null; esconderGuia();
      E.segs.forEach(o => delete o._roll0);
      if (h && E.ripple && Math.abs(dur(s) - durOrig) > 0.001) deslocarDepois(fimOrig, dur(s) - durOrig);
      if (modo && moveu) aviso(modo === 'slip' ? 'Slip: conteúdo deslizado, duração do trecho igual.'
        : modo === 'roll' ? 'Roll: corte entre os trechos ajustado, duração total igual.'
        : 'Slide: trecho movido empurrando os vizinhos.');
      if (!h && !modo && moveu) {
        const J = juncoes();
        const centro = inicio(i) * E.pps + dur(s) * E.pps / 2 + (ev.clientX - x0);
        let novo = 0;
        E.segs.forEach((o, k) => { if (k !== i && centro > inicio(k) * E.pps + dur(o) * E.pps / 2) novo++; });
        E.segs.splice(i, 1); E.segs.splice(novo, 0, s); aplicarJuncoes(J); E.sel = novo;
      } else if (!h && !moveu) {
        const r = el.corpo.getBoundingClientRect(); ir((ev.clientX - r.left) / E.pps);
        const agora = Date.now();
        if (E._cliqueBloco && E._cliqueBloco.i === i && agora - E._cliqueBloco.t < 450) {
          E._cliqueBloco = null; E.fxAberto = true;
          setTimeout(() => { renderInsp(); el.insp.scrollIntoView({behavior: 'smooth', block: 'center'}); }, 30);
        } else E._cliqueBloco = {i, t: agora};
      }
      tudo();
    };
  }


  /* ---------------- lote 70: menu, marcadores, In/Out, faixas, ajuste ---------------- */
  const CORES_MARC = ['#f43f5e', '#f59e0b', '#34d399', '#38bdf8', '#a78bfa', '#f472b6'];
  function fecharMenuLinha() { const m = document.getElementById('ed-menu-linha'); if (m) m.remove(); }
  function abrirMenuLinha(x, y, titulo, sub, itens) {
    fecharMenuLinha(); fecharMenuJuncao();
    const m = document.createElement('div');
    m.id = 'ed-menu-linha'; m.setAttribute('role', 'menu');
    m.innerHTML = `<b>${esc(titulo)}</b>${sub ? `<small>${esc(sub)}</small>` : ''}`
      + itens.map((it, k) => `<button type="button" class="sec" data-ml="${k}"${it.dis ? ' disabled' : ''}>${esc(it.rot)}</button>`).join('');
    document.body.appendChild(m);
    m.style.left = clamp(x, 8, Math.max(8, innerWidth - m.offsetWidth - 8)) + 'px';
    m.style.top = clamp(y, 8, Math.max(8, innerHeight - m.offsetHeight - 8)) + 'px';
    m.onpointerdown = e => e.stopPropagation();
    m.onclick = e => {
      const b = e.target.closest('[data-ml]'); if (!b) return;
      const it = itens[+b.dataset.ml]; fecharMenuLinha(); if (it && it.fn) it.fn();
    };
    return m;
  }
  document.addEventListener('pointerdown', e => {
    if (!e.target.closest || !e.target.closest('#ed-menu-linha')) fecharMenuLinha();
  }, true);

  function tempoDoEvento(e) {
    const r = el.corpo.getBoundingClientRect();
    return clamp((e.clientX - r.left) / E.pps, 0, total());
  }

  function menuBotaoDireito(e) {
    e.preventDefault(); e.stopPropagation();
    const t = tempoDoEvento(e), x = e.clientX, y = e.clientY;
    const bloco = e.target.closest('.ed-bloco'), cam = e.target.closest('.ed-cam'),
      lg = e.target.closest('.ed-lg'), mus = e.target.closest('.ed-mus'),
      ajf = e.target.closest('.ed-ajf'), marc = e.target.closest('.ed-marc'), a3b = e.target.closest('.ed-a3');
    if (marc) return menuMarcador(+marc.dataset.m, x, y);
    if (bloco) {
      const i = +bloco.dataset.i, s = E.segs[i];
      E.sel = i; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.selAj = -1; renderInsp(); marcar();
      return abrirMenuLinha(x, y, `Trecho ${i + 1}: ${nome(s.clip)}`,
        `${fmt(dur(s))} · velocidade ${s.vel}x · Alt+arrastar = slip · Shift+arrastar = slide`, [
        {rot: 'Dividir no cursor (S)', fn: () => acao('dividir')},
        {rot: 'Duplicar (Ctrl+D)', fn: () => acao('duplicar')},
        {rot: 'Mover para a esquerda', dis: i === 0, fn: () => acao('esq')},
        {rot: 'Mover para a direita', dis: i === E.segs.length - 1, fn: () => acao('dir')},
        {rot: 'Velocidade…', fn: () => abrirMenuLinha(x, y, 'Velocidade do trecho', '', VELS.map(v => ({
          rot: v + 'x' + (v === s.vel ? '  ✓' : ''), fn: () => { s.vel = v; tudo(); }})))},
        {rot: 'Filtros, efeito e volume…', fn: () => { E.fxAberto = true; renderInsp();
          el.insp.scrollIntoView({behavior: 'smooth', block: 'center'}); }},
        {rot: 'Transição para este trecho…', dis: i === 0, fn: () => abrirTransicao(i, true)},
        {rot: 'Ajuste sobre este trecho (camada)', fn: () => novaAjuste(inicio(i), dur(s))},
        {rot: '✂ Remover fundo (vira V2 transparente)…', dis: !!s.buraco, fn: () => {
          renderInsp(); el.insp.querySelector('[data-tratar-trecho="fundo"]')?.click();
          el.insp.scrollIntoView({behavior: 'smooth', block: 'center'}); }},
        {rot: '✨ Melhorar imagem deste trecho…', dis: !!s.buraco, fn: () => {
          renderInsp(); el.insp.querySelector('[data-tratar-trecho="melhorar"]')?.click();
          el.insp.scrollIntoView({behavior: 'smooth', block: 'center'}); }},
        {rot: 'Selecionar daqui para a frente', fn: () => selecionarFaixa(i, 1)},
        {rot: 'Selecionar daqui para trás', fn: () => selecionarFaixa(i, -1)},
        {rot: 'Trocar o clipe (mesma duração)…', dis: !!s.buraco, fn: () => menuTrocar(i, x, y)},
        {rot: 'Rampa de velocidade (acelera/desacelera)…', dis: !!s.buraco, fn: () => menuRampa(i, x, y)},
        {rot: 'Lift: remover deixando buraco (Shift+Delete)', dis: !!s.buraco, fn: () => acao('lift')},
        {rot: 'Extract: remover fechando o buraco (Delete)', fn: () => acao('remover')},
      ]);
    }
    if (cam) {
      const i = +cam.dataset.c, c = E.camadas[i];
      E.selCam = i; E.selLeg = -1; E.selMus = false; E.selAj = -1; renderInsp(); marcar();
      return abrirMenuLinha(x, y, `${TIPOS[c.tipo]} ${i + 1}`, `${fmt(c.t0)} · dura ${fmt(c.dur)}`, [
        ...((c.tipo === 'pip' || c.tipo === 'foto') ? [
          {rot: '✂ Remover fundo…', fn: () => { renderInsp();
            el.insp.querySelector('[data-tratar="fundo"]')?.click();
            el.insp.scrollIntoView({behavior: 'smooth', block: 'center'}); }},
          {rot: '✨ Melhorar imagem…', fn: () => { renderInsp();
            el.insp.querySelector('[data-tratar="melhorar"]')?.click();
            el.insp.scrollIntoView({behavior: 'smooth', block: 'center'}); }},
        ] : []),
        {rot: 'Duplicar', fn: () => acao('duplicar')},
        {rot: 'Trazer para o cursor', fn: () => { c.t0 = clamp(E.t, 0, Math.max(0, total() - c.dur)); tudo(); }},
        {rot: 'Remover (Delete)', fn: () => acao('remover')},
      ]);
    }
    if (lg) {
      const i = +lg.dataset.l, c = E.legendas[i];
      E.selLeg = i; E.selCam = -1; E.selMus = false; E.selAj = -1; renderInsp(); marcar();
      return abrirMenuLinha(x, y, `Legenda ${i + 1}`, `${fmt(c.ini)} – ${fmt(c.fim)}`, [
        {rot: 'Editar o texto no bloco', fn: () => focarInlineLeg()},
        {rot: 'Duplicar', fn: () => acao('duplicar')},
        {rot: 'Dividir em duas', fn: () => acao('dividir')},
        {rot: 'Remover (Delete)', fn: () => acao('remover')},
      ]);
    }
    if (mus) {
      E.selMus = true; E.selPeca = +mus.dataset.peca; E.selCam = -1; E.selLeg = -1; E.selAj = -1; renderInsp(); marcar();
      return abrirMenuLinha(x, y, 'Áudio escolhido', E.musica, [
        {rot: 'Dividir no cursor (S)', fn: () => acao('dividir')},
        {rot: 'Tratamentos de áudio…', fn: () => abrirAudio()},
        {rot: 'Remover pedaço puxando o resto (Delete)', fn: () => acao('remover')},
      ]);
    }
    if (a3b) {
      const i = +a3b.dataset.a3, a3 = E.audios3[i];
      E.selA3 = i; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.selAj = -1; renderInsp(); marcar();
      return abrirMenuLinha(x, y, 'Áudio A3', a3.arquivo, [
        {rot: 'Duplicar', fn: () => acao('duplicar')},
        {rot: 'Remover (Delete)', fn: () => acao('remover')},
      ]);
    }
    if (ajf) {
      const i = +ajf.dataset.aj, c = E.ajustesFaixa[i];
      E.selAj = i; E.selCam = -1; E.selLeg = -1; E.selMus = false; renderInsp(); marcar();
      return abrirMenuLinha(x, y, 'Ajuste sobre os trechos — camada', `${fmt(c.t0)} · dura ${fmt(c.dur)} — cor e efeito na coluna Ajuste ao lado da prévia`, [
        {rot: 'Duplicar', fn: () => acao('duplicar')},
        {rot: 'Cobrir o vídeo todo', fn: () => { c.t0 = 0; c.dur = total(); tudo(); }},
        {rot: 'Remover (Delete)', fn: () => acao('remover')},
      ]);
    }
    ir(t);
    abrirMenuLinha(x, y, `Ponto ${fmtTC(t)}`, 'O cursor foi para cá', [
      {rot: 'Marcador aqui (M)', fn: () => addMarcador(t)},
      {rot: 'Entrada aqui — In (I)', fn: () => marcarInOut('entrada', t)},
      {rot: 'Saída aqui — Out (O)', fn: () => marcarInOut('saida', t)},
      {rot: 'Cortar fora do In–Out', dis: !(E.entrada !== null && E.saida !== null && E.saida > E.entrada),
        fn: () => cortarInOut()},
      {rot: 'Limpar In/Out', dis: E.entrada === null && E.saida === null,
        fn: () => { E.entrada = E.saida = null; renderInOut(); cursor(); confirmar(); }},
      {rot: 'Nova legenda aqui', fn: () => { ir(t); raiz.querySelector('[data-leg=nova]').click(); }},
      {rot: 'Novo texto aqui', fn: () => { ir(t); novaCamada('texto'); }},
      {rot: 'Ajuste sobre os trechos aqui (camada)', fn: () => novaAjuste(t)},
      {rot: 'Vídeo na faixa V2 aqui', fn: () => novaCamada('pip', t, 'v2')},
      {rot: 'Vídeo na faixa V3 aqui', fn: () => novaCamada('pip', t, 'v3')},
      {rot: 'Áudio na faixa A3 aqui', fn: () => novaAudio3(t)},
      {rot: 'Zoom: ajustar à tela', fn: () => zoomAjustar()},
    ]);
  }

  function selecionarFaixa(i, dir) {
    E.selGrupo = E.segs.map((_, k) => k).filter(k => dir > 0 ? k >= i : k <= i);
    E.sel = i; renderLinha(); renderInsp(); confirmar();
    aviso(E.selGrupo.length + ' trecho(s) selecionado(s) — Delete remove todos, Ctrl+D duplica todos, Esc limpa.');
  }
  function menuTrocar(i, x, y) {
    const ultimos = (E.lista || []).slice(0, 5);
    if (!ultimos.length) return aviso('Nenhum clipe na biblioteca para trocar.', true);
    abrirMenuLinha(x, y, 'Trocar o clipe do trecho ' + (i + 1),
      'Mesma duração e mesmos ajustes; só muda o vídeo.', ultimos.map(f => ({
        rot: nome(f), fn: () => substituirClipe(i, f)})));
  }
  async function substituirClipe(i, clip) {
    if (!podeEditar('video')) return;
    const s = E.segs[i]; if (!s || s.buraco) return;
    if (!E.info[clip]) { const r = await api('/api/editor/info?n=' + encodeURIComponent(clip));
      if (r.erro || !r.dur) return aviso('Não consegui ler esse vídeo.', true); E.info[clip] = r; }
    const precisa = dur(s) * s.vel, fonte = E.info[clip].dur;
    s.clip = clip; s.ini = 0; s.fim = Math.min(fonte, precisa);
    tudo();
    aviso(fonte >= precisa ? 'Clipe trocado, mesma duração.'
      : 'Clipe trocado, mas ele é mais curto: o trecho encolheu para ' + fmt(dur(s)) + '.');
  }
  function menuRampa(i, x, y) {
    abrirMenuLinha(x, y, 'Rampa de velocidade', 'Divide o trecho em 5 fatias com a velocidade mudando aos poucos.', [
      {rot: 'Acelerar: 0,5x → 2x', fn: () => aplicarRampa(i, 0.5, 2)},
      {rot: 'Desacelerar: 2x → 0,5x', fn: () => aplicarRampa(i, 2, 0.5)},
      {rot: 'Acelerar leve: 1x → 2x', fn: () => aplicarRampa(i, 1, 2)},
      {rot: 'Desacelerar leve: 1x → 0,5x', fn: () => aplicarRampa(i, 1, 0.5)},
      {rot: 'Lento no meio: 2x → 0,5x → 2x', fn: () => aplicarRampa(i, 2, 2, 0.5)},
    ]);
  }
  function aplicarRampa(i, v0, v1, vMeio) {
    if (!podeEditar('video')) return;
    const s = E.segs[i]; if (!s || s.buraco) return;
    const J = juncoes(), n = 5, fatia = (s.fim - s.ini) / n, novos = [];
    for (let k = 0; k < n; k++) {
      const p = k / (n - 1);
      const vel = vMeio !== undefined
        ? (p < 0.5 ? v0 + (vMeio - v0) * p * 2 : vMeio + (v1 - vMeio) * (p - 0.5) * 2)
        : v0 + (v1 - v0) * p;
      novos.push({...s, ini: s.ini + fatia * k, fim: s.ini + fatia * (k + 1),
        vel: Math.round(vel * 100) / 100, trans: k === 0 ? s.trans : 'corte'});
    }
    E.segs.splice(i, 1, ...novos);
    for (let k = 0; k < n - 1; k++) J.splice(i + 1, 0, {trans: 'corte', trans_dur: 0.5});
    aplicarJuncoes(J); E.sel = i; E.selGrupo = [];
    tudo(); aviso('Rampa aplicada: 5 fatias, de ' + v0 + 'x a ' + v1 + 'x. Ctrl+Z desfaz.');
  }
  async function sobrescreverClipe(clip, t) {  // overwrite: por cima do que existe
    if (!podeEditar('video')) return;
    if (!E.info[clip]) { const r = await api('/api/editor/info?n=' + encodeURIComponent(clip));
      if (r.erro || !r.dur) return aviso('Não consegui ler esse vídeo.', true); E.info[clip] = r; }
    const fonte = E.info[clip].dur, de = clamp(t, 0, total()), ate = de + fonte;
    const novos = [], novasJ = [];
    E.segs.forEach((s, i) => {
      const iniT = inicio(i), fimT = iniT + dur(s);
      if (fimT <= de || iniT >= ate) { novos.push(s); novasJ.push(juncoes()[i]); return; }
      if (iniT < de - 0.1) { novos.push(s.buraco ? {...s, durGap: de - iniT}
        : {...s, fim: s.fim - (fimT - de) * s.vel}); novasJ.push(juncoes()[i]); }
      if (fimT > ate + 0.1) { novos.push(s.buraco ? {...s, durGap: fimT - ate}
        : {...s, ini: s.ini + (ate - iniT) * s.vel, trans: 'corte'}); novasJ.push({trans: 'corte', trans_dur: 0.5}); }
    });
    let pos = novos.length, acc = 0;
    novos.forEach((s, i) => { if (acc + dur(s) <= de + 0.001) pos = i + 1; acc += dur(s); });
    novos.splice(pos, 0, {clip, ini: 0, fim: fonte, vel: 1, trans: 'corte', trans_dur: 0.5, ...FX0});
    novasJ.splice(pos, 0, {trans: 'corte', trans_dur: 0.5});
    E.segs = novos; aplicarJuncoes(novasJ); E.sel = pos; E.selGrupo = [];
    tudo(); aviso('Sobrescrito (overwrite) em ' + fmtTC(de) + '. Ctrl+Z desfaz.');
  }

  function cliqueDuplo(e) {
    const bloco = e.target.closest('.ed-bloco'), cam = e.target.closest('.ed-cam'),
      lg = e.target.closest('.ed-lg'), mus = e.target.closest('.ed-mus'),
      marc = e.target.closest('.ed-marc');
    if (marc) return menuMarcador(+marc.dataset.m, e.clientX, e.clientY);
    if (bloco) {
      E.sel = +bloco.dataset.i; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.selAj = -1;
      E.fxAberto = true; renderInsp(); marcar();
      el.insp.scrollIntoView({behavior: 'smooth', block: 'center'});
    } else if (cam) { E.selCam = +cam.dataset.c; E.selLeg = -1; E.selMus = false; renderInsp(); marcar(); focarInlineCam(); }
    else if (lg) { E.selLeg = +lg.dataset.l; E.selCam = -1; E.selMus = false; renderInsp(); marcar(); focarInlineLeg(); }
    else if (mus) abrirAudio();
  }

  /* marcadores coloridos com nota */
  function addMarcador(t) {
    if (!total()) return aviso('Coloque um clipe na linha do tempo primeiro.', true);
    const m = {t: clamp(t === undefined ? E.t : t, 0, total()),
      cor: CORES_MARC[E.marcadores.length % CORES_MARC.length], nota: ''};
    E.marcadores.push(m); E.marcadores.sort((a, b) => a.t - b.t);
    renderMarcadores(); confirmar();
    aviso('Marcador em ' + fmtTC(m.t) + ' — clique nele para voltar aqui; botão direito para nota e cor.');
    return m;
  }
  function renderMarcadores() {
    const caixa = el.marcadores; if (!caixa) return;
    caixa.innerHTML = E.marcadores.map((m, i) =>
      `<button type="button" class="ed-marc" data-m="${i}" style="left:${m.t * E.pps}px;background:${m.cor}"
        title="Marcador ${fmtTC(m.t)}${m.nota ? ' — ' + esc(m.nota) : ''} (arraste para mover; botão direito para nota/cor/remover)"><i style="background:${m.cor}"></i></button>`).join('');
    caixa.querySelectorAll('.ed-marc').forEach(b => {
      b.onpointerdown = e => {
        if (e.button !== 0) return;
        e.preventDefault(); e.stopPropagation();
        const m = E.marcadores[+b.dataset.m], x0 = e.clientX, orig = m.t; let moveu = false;
        b.setPointerCapture(e.pointerId);
        b.onpointermove = ev => {
          if (Math.abs(ev.clientX - x0) < 3 && !moveu) return;
          moveu = true; m.t = clamp(snapT(orig + (ev.clientX - x0) / E.pps), 0, total());
          b.style.left = m.t * E.pps + 'px';
        };
        b.onpointerup = () => {
          b.onpointermove = b.onpointerup = null;
          E.marcadores.sort((a, c) => a.t - c.t); renderMarcadores(); confirmar();
          if (!moveu) ir(m.t);
        };
      };
    });
  }
  function menuMarcador(i, x, y) {
    const m = E.marcadores[i]; if (!m) return;
    const menu = abrirMenuLinha(x, y, 'Marcador ' + fmtTC(m.t), '', [
      {rot: 'Ir para o marcador', fn: () => ir(m.t)},
      {rot: 'Remover marcador', fn: () => { E.marcadores.splice(i, 1); renderMarcadores(); confirmar(); }},
    ]);
    const nota = document.createElement('input');
    nota.type = 'text'; nota.maxLength = 80; nota.placeholder = 'Nota (ex.: aqui entra o preço)';
    nota.value = m.nota || '';
    nota.oninput = () => { m.nota = nota.value; confirmar(); };
    nota.onchange = () => renderMarcadores();
    menu.insertBefore(nota, menu.querySelector('[data-ml]'));
    const cores = document.createElement('div'); cores.className = 'cores';
    cores.innerHTML = CORES_MARC.map(c =>
      `<button type="button" data-cor="${c}" style="background:${c}" class="${c === m.cor ? 'sel' : ''}" aria-label="Cor do marcador"></button>`).join('');
    cores.onclick = e => {
      const b = e.target.closest('[data-cor]'); if (!b) return;
      m.cor = b.dataset.cor; renderMarcadores(); confirmar();
      cores.querySelectorAll('button').forEach(o => o.classList.toggle('sel', o.dataset.cor === m.cor));
    };
    menu.insertBefore(cores, menu.querySelector('[data-ml]'));
  }

  /* In / Out */
  function marcarInOut(qual, t) {
    if (!total()) return aviso('Coloque um clipe na linha do tempo primeiro.', true);
    E[qual] = clamp(t === undefined ? E.t : t, 0, total());
    if (E.entrada !== null && E.saida !== null && E.saida <= E.entrada) {
      if (qual === 'entrada') E.saida = Math.min(total(), E.entrada + 0.5);
      else E.entrada = Math.max(0, E.saida - 0.5);
    }
    renderInOut(); cursor(); confirmar();
    aviso((qual === 'entrada' ? 'Entrada (In) em ' : 'Saída (Out) em ') + fmtTC(E[qual])
      + (E.entrada !== null && E.saida !== null ? ' — tocando, ele volta sozinho para a entrada.' : ''));
  }
  function renderInOut() {
    const caixa = el.inout; if (!caixa) return;
    if (E.entrada === null || E.saida === null || E.saida <= E.entrada) { caixa.innerHTML = ''; return; }
    caixa.innerHTML = `<div class="ed-inout" style="left:${E.entrada * E.pps}px;width:${(E.saida - E.entrada) * E.pps}px"
      title="Trecho In–Out: ${fmt(E.saida - E.entrada)}"><i class="p-in" data-io="entrada">I</i><i class="p-out" data-io="saida">O</i></div>`;
    caixa.querySelectorAll('[data-io]').forEach(p => {
      p.onpointerdown = e => {
        if (e.button !== 0) return;
        e.preventDefault(); e.stopPropagation();
        const qual = p.dataset.io, x0 = e.clientX, orig = E[qual];
        p.setPointerCapture(e.pointerId);
        p.onpointermove = ev => {
          const novo = clamp(orig + (ev.clientX - x0) / E.pps, 0, total());
          E[qual] = qual === 'entrada' ? Math.min(novo, E.saida - 0.3) : Math.max(novo, E.entrada + 0.3);
          renderInOut(); cursor();
        };
        p.onpointerup = () => { confirmar(); };
      };
    });
  }
  function cortarInOut() {
    const a = E.entrada, b = E.saida;
    if (a === null || b === null || b <= a) return aviso('Marque a entrada (I) e a saída (O) primeiro.', true);
    const J = juncoes(), novos = [], novasJ = [];
    E.segs.forEach((s, i) => {
      const iniT = inicio(i), fimT = iniT + dur(s);
      const de = Math.max(iniT, a), ate = Math.min(fimT, b);
      if (ate - de < 0.15) return;
      novos.push({...s, ini: s.ini + (de - iniT) * s.vel, fim: s.fim - (fimT - ate) * s.vel});
      novasJ.push(novos.length === 1 ? {trans: 'corte', trans_dur: 0.5} : J[i]);
    });
    if (!novos.length) return aviso('Nada dentro do In–Out para manter.', true);
    E.segs = novos; aplicarJuncoes(novasJ);
    const desloca = (ini, fim) => {
      const de = Math.max(ini, a), ate = Math.min(fim, b);
      return ate - de < 0.1 ? null : [de - a, ate - a];
    };
    E.camadas = E.camadas.filter(c => {
      const r = desloca(c.t0, c.t0 + c.dur); if (!r) return false;
      if (c.tipo === 'pip') c.ini += (r[0] + a - c.t0) * c.vel;
      c.t0 = r[0]; c.dur = r[1] - r[0]; return true;
    });
    E.legendas = E.legendas.filter(c => {
      const r = desloca(c.ini, c.fim); if (!r) return false;
      c.ini = r[0]; c.fim = r[1]; return true;
    });
    E.ajustesFaixa = E.ajustesFaixa.filter(c => {
      const r = desloca(c.t0, c.t0 + c.dur); if (!r) return false;
      c.t0 = r[0]; c.dur = r[1] - r[0]; return true;
    });
    E.marcadores = E.marcadores.filter(m => m.t >= a && m.t <= b).map(m => ({...m, t: m.t - a}));
    if (E.musica) {
      const pecas = pecasMus().map(p => {
        const r = desloca(p.ini, p.fim); if (!r) return null;
        return {ini: r[0], fim: r[1], fonte: p.fonte + (r[0] + a - p.ini)};
      }).filter(Boolean);
      E.musPecas = pecas.length ? pecas : null;
      if (!pecas.length) { E.musica = ''; if (el.mus) el.mus.value = ''; if (E.audio) E.audio.pause(); }
      sincPecas();
    }
    E.entrada = E.saida = null; E.t = 0; E.sel = 0; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.selAj = -1;
    tudo();
    aviso('Cortado: ficou só o trecho In–Out (' + fmt(total()) + '). Ctrl+Z desfaz.');
  }

  /* faixas ligaveis */
  const FAIXAS = [['video', 'V1 Vídeo'], ['v2', 'V2 Vídeo'], ['v3', 'V3 Vídeo'],
    ['camadas', 'Camadas'], ['legenda', 'CC Legenda'], ['voz', 'A1 Voz dos clipes'],
    ['audio', 'A2 Áudio escolhido'], ['a3', 'A3 Áudio']];
  function montarFaixas() {
    const caixa = el.faixas; if (!caixa) return;
    // compactar98: mesmos botoes, grupos numerados por logica
    caixa.innerHTML = '<h4>1 · Faixas que aparecem</h4><div class="grade">' + FAIXAS.map(([k, rot]) =>
      `<button type="button" class="sec" data-faixa="${k}" title="Ligar/desligar a faixa ${rot} na prévia e no vídeo final"></button>`).join('')
      + '</div><h4>2 · Marcar e ver</h4><div class="grade">'
      + '<button type="button" class="sec" data-linha="marcador" title="Marcador colorido no cursor (M)">◆ Marcador</button>'
      + '<button type="button" class="sec" data-linha="entrada" title="Entrada In no cursor (I)">[ In</button>'
      + '<button type="button" class="sec" data-linha="saida" title="Saída Out no cursor (O)">Out ]</button>'
      + '<button type="button" class="sec" data-linha="zoom" title="Zoom para caber o vídeo todo na tela">Zoom ajustar</button>'
      + '</div><h4>3 · Ao arrastar</h4><div class="grade">'
      + '<button type="button" class="sec" data-linha="snap" title="Aderência: arrastar gruda nas bordas, no cursor e nos marcadores"></button>'
      + '<button type="button" class="sec" data-linha="ripple" title="Ripple: aparar um trecho puxa legendas, camadas e marcadores de depois junto"></button>'
      + '</div><h4>4 · Criar na faixa de destino</h4><div class="grade">'
      + '<button type="button" class="sec" data-linha="novo" title="Criar item novo na faixa de destino (botão direito num chip define o destino)">+ Novo no destino</button>'
      + '</div>';
    caixa.oncontextmenu = e => {
      const f = e.target.closest('[data-faixa]'); if (!f) return;
      e.preventDefault();
      const k = f.dataset.faixa, rot = FAIXAS.find(x => x[0] === k)[1];
      abrirMenuLinha(e.clientX, e.clientY, 'Faixa ' + rot,
        'Clique liga/desliga. Aqui: travar, solo e destino.', [
        {rot: (E.travadas[k] ? '🔓 Destravar faixa' : '🔒 Travar faixa (não edita sem querer)'),
          fn: () => { E.travadas[k] = !E.travadas[k]; aplicarFaixas(); confirmar();
            aviso('Faixa ' + rot + (E.travadas[k] ? ' travada.' : ' destravada.')); }},
        {rot: (E.solo[k] ? 'Tirar o solo' : 'Solo (só esta faixa aparece/toca)'),
          fn: () => { E.solo[k] = !E.solo[k]; aplicarFaixas(); desenhar(); ir(E.t); confirmar();
            aviso(E.solo[k] ? 'Solo: só ' + rot + ' na prévia e no vídeo final.' : 'Solo desligado.'); }},
        {rot: '◎ Definir como destino do item novo',
          fn: () => { E.destino = k; aplicarFaixas(); confirmar();
            aviso('Destino: ' + rot + '. O botão + Novo no destino cria item aí.'); }},
        {rot: (E.faixas[k] ? 'Desligar faixa' : 'Ligar faixa'),
          fn: () => { E.faixas[k] = !E.faixas[k]; aplicarFaixas(); desenhar(); ir(E.t); confirmar(); }},
      ]);
    };
    caixa.onclick = e => {
      const f = e.target.closest('[data-faixa]');
      if (f) {
        const k = f.dataset.faixa;
        E.faixas[k] = !E.faixas[k];
        aplicarFaixas(); desenhar(); ir(E.t); confirmar();
        aviso('Faixa ' + FAIXAS.find(x => x[0] === k)[1] + (E.faixas[k] ? ' ligada.' : ' desligada (prévia e vídeo final).'));
        return;
      }
      const a = e.target.closest('[data-linha]')?.dataset.linha;
      if (a === 'marcador') addMarcador();
      if (a === 'entrada') marcarInOut('entrada');
      if (a === 'saida') marcarInOut('saida');
      if (a === 'zoom') zoomAjustar();
      if (a === 'snap') { E.snap = !E.snap; aplicarFaixas(); confirmar();
        aviso('Aderência (snap) ' + (E.snap ? 'ligada: arrastar gruda nas bordas.' : 'desligada.')); }
      if (a === 'ripple') { E.ripple = !E.ripple; aplicarFaixas(); confirmar();
        aviso('Ripple ' + (E.ripple ? 'ligado: aparar puxa o resto junto, sem buraco.' : 'desligado.')); }
      if (a === 'novo') novoNoDestino();
    };
    aplicarFaixas();
  }
  function aplicarFaixas() {
    if (el.corpo) {
      el.corpo.classList.toggle('sem-legenda', !faixaEfetiva('legenda'));
      el.corpo.classList.toggle('sem-audio', !faixaEfetiva('audio'));
      el.corpo.classList.toggle('sem-camadas', !faixaEfetiva('camadas'));
      el.corpo.classList.toggle('sem-v2', !faixaEfetiva('v2'));
      el.corpo.classList.toggle('sem-v3', !faixaEfetiva('v3'));
      el.corpo.classList.toggle('sem-a3', !faixaEfetiva('a3'));
    }
    if (el.faixas) {
      el.faixas.querySelectorAll('[data-faixa]').forEach(b => {
        const k = b.dataset.faixa, rot = FAIXAS.find(x => x[0] === k)[1];
        b.textContent = (faixaEfetiva(k) ? '👁 ' : '🚫 ') + rot
          + (E.travadas[k] ? ' 🔒' : '') + (E.solo[k] ? ' S' : '') + (E.destino === k ? ' ◎' : '');
        b.title = 'Clique liga/desliga · botão direito: travar, solo, destino';
        b.classList.toggle('off', !faixaEfetiva(k));
        b.classList.toggle('solo', !!E.solo[k]);
        b.classList.toggle('destino', E.destino === k);
        b.setAttribute('aria-pressed', faixaEfetiva(k) ? 'true' : 'false');
      });
      const bs = el.faixas.querySelector('[data-linha="snap"]');
      if (bs) { bs.textContent = (E.snap ? '🧲 Snap ligado' : 'Snap desligado'); bs.classList.toggle('off', !E.snap); }
      const br = el.faixas.querySelector('[data-linha="ripple"]');
      if (br) { br.textContent = (E.ripple ? '🌊 Ripple ligado' : 'Ripple desligado'); br.classList.toggle('off', !E.ripple); }
    }
    if (!faixaEfetiva('audio') && E.audio) E.audio.pause();
    if (!faixaEfetiva('a3')) pausarA3();
  }
  function novoNoDestino() {
    const k = E.destino || 'video';
    if (!podeEditar(k)) return;
    if (k === 'legenda') return raiz.querySelector('[data-leg=nova]').click();
    if (k === 'camadas') return novaCamada('texto');
    if (k === 'v2' || k === 'v3') return novaCamada('pip', undefined, k);
    if (k === 'a3') return novaAudio3();
    if (k === 'audio') return abrirAudio();
    if (k === 'voz') { aviso('Destino A1: a voz vem dos clipes — escolha o áudio em A2 ou ajuste o volume do trecho.'); return abrirAudio(); }
    const ultimo = E.lista && E.lista[0];
    if (ultimo) adicionar(ultimo); else aviso('Nenhum clipe na biblioteca ainda.', true);
  }

  /* snap: gruda o tempo arrastado nas bordas/cursor/marcadores (guia verde) */
  function pontosSnap() {
    const p = [0, total(), E.t];
    if (E.entrada !== null) p.push(E.entrada);
    if (E.saida !== null) p.push(E.saida);
    E.marcadores.forEach(m => p.push(m.t));
    E.segs.forEach((s, i) => { p.push(inicio(i)); p.push(inicio(i) + dur(s)); });
    E.camadas.forEach(c => { p.push(c.t0); p.push(c.t0 + c.dur); });
    E.legendas.forEach(c => { p.push(c.ini); p.push(c.fim); });
    (E.audios3 || []).forEach(c => { p.push(c.ini); p.push(c.fim); });
    return p;
  }
  function snapT(t) {
    if (!E.snap) { esconderGuia(); return t; }
    const lim = 10 / E.pps;
    let melhor = null, dist = lim;
    pontosSnap().forEach(p => { const d = Math.abs(p - t); if (d < dist) { dist = d; melhor = p; } });
    if (melhor === null) { esconderGuia(); return t; }
    if (el.guia) { el.guia.style.display = 'block'; el.guia.style.left = melhor * E.pps + 'px'; }
    return melhor;
  }
  function esconderGuia() { if (el.guia) el.guia.style.display = 'none'; }
  document.addEventListener('pointerup', esconderGuia);

  /* ripple/insert: desloca tudo que comeca depois de um ponto */
  function deslocarDepois(ponto, delta) {
    if (!delta) return;
    E.camadas.forEach(c => { if (c.t0 >= ponto - 0.001) c.t0 = Math.max(0, c.t0 + delta); });
    E.legendas.forEach(c => { if (c.ini >= ponto - 0.001) { c.ini += delta; c.fim += delta; } });
    E.ajustesFaixa.forEach(c => { if (c.t0 >= ponto - 0.001) c.t0 = Math.max(0, c.t0 + delta); });
    (E.audios3 || []).forEach(c => { if (c.ini >= ponto - 0.001) { c.ini = Math.max(0, c.ini + delta); c.fim = Math.max(c.ini + 0.1, c.fim + delta); } });
    E.marcadores.forEach(m => { if (m.t >= ponto - 0.001) m.t = Math.max(0, m.t + delta); });
    if (E.entrada !== null && E.entrada >= ponto - 0.001) E.entrada = Math.max(0, E.entrada + delta);
    if (E.saida !== null && E.saida >= ponto - 0.001) E.saida = Math.max(0, E.saida + delta);
    if (E.musica && Array.isArray(E.musPecas)) {
      E.musPecas.forEach(p => { if (p.ini >= ponto - 0.001) { p.ini += delta; p.fim += delta; } });
      sincPecas();
    }
  }
  function zoomAjustar() {
    if (!total()) return aviso('Coloque um clipe na linha do tempo primeiro.', true);
    E.pps = clamp((el.linha.clientWidth - 30) / total(), 15, 200);
    el.zoom.value = E.pps; el.linha.scrollLeft = 0; renderLinha(); confirmar();
  }

  /* camada de ajuste: cor/efeito valendo para os trechos embaixo dela */
  const AJF0 = {brilho: 0, contraste: 1, sat: 1, blur: 0, nitidez: 0, pb: false, sepia: false, vinheta: false,
    contraluz: 0, negativo: 0, verde: 0, magenta: 0, rose: 0, vermelho: 0, pixel: 0};  // lote 93 + nitidez no 96
  function novaAjuste(t0, duracao) {
    if (!podeEditar('camadas')) return;
    if (!E.segs.length) return aviso('Coloque pelo menos um clipe na linha do tempo primeiro.', true);
    const ini = clamp(t0 === undefined ? E.t : t0, 0, Math.max(0, total() - 0.5));
    const c = {id: ++E.n, t0: ini, dur: clamp(duracao || 3, 0.3, Math.max(0.3, total() - ini)), ...AJF0};
    E.ajustesFaixa.push(c); E.selAj = E.ajustesFaixa.length - 1;
    E.selCam = -1; E.selLeg = -1; E.selMus = false;
    tudo();
    aviso('Ajuste sobre os trechos criado — a coluna Ajuste ao lado da prévia agora vale para os trechos embaixo deste bloco.');
  }
  function renderAjustesFaixa() {
    const caixa = el['ajustes-faixa']; if (!caixa) return;
    const topo = E._topAjuste || 186;
    caixa.innerHTML = E.ajustesFaixa.map((c, i) =>
      `<div class="ed-ajf${i === E.selAj ? ' sel' : ''}" data-aj="${i}" style="left:${c.t0 * E.pps}px;width:${Math.max(18, c.dur * E.pps)}px;top:${topo}px"
        title="Ajuste sobre os trechos (camada) — cor e efeito na coluna Ajuste ao lado da prévia; arraste o bloco e as bordas"><i class="ed-h esq" data-h="esq"></i>◐ Ajuste sobre os trechos · ${fmt(c.dur)}<i class="ed-h dir" data-h="dir"></i></div>`).join('');
    if (E.ajustesFaixa.length) el.corpo.style.height = (topo + 30) + 'px';
    caixa.querySelectorAll('.ed-ajf').forEach(b => { b.onpointerdown = e => iniciarArrasteAjuste(e, +b.dataset.aj); });
  }
  function iniciarArrasteAjuste(e, i) {
    if (e.button !== 0) return;
    e.preventDefault(); e.stopPropagation();
    if (!podeEditar('camadas')) return;
    const c = E.ajustesFaixa[i], h = e.target.dataset.h, x0 = e.clientX,
      orig = {t0: c.t0, dur: c.dur}, bloco = e.currentTarget, max = total();
    E.selAj = i; E.selCam = -1; E.selLeg = -1; E.selMus = false; renderInsp(); marcar();
    bloco.setPointerCapture(e.pointerId);
    bloco.onpointermove = ev => {
      const ds = (ev.clientX - x0) / E.pps;
      if (h === 'esq') { const t0 = clamp(orig.t0 + ds, 0, orig.t0 + orig.dur - 0.3); c.dur = orig.dur - (t0 - orig.t0); c.t0 = t0; }
      else if (h === 'dir') c.dur = clamp(orig.dur + ds, 0.3, Math.max(0.3, max - c.t0));
      else { c.t0 = clamp(orig.t0 + ds, 0, Math.max(0, max - c.dur)); bloco.classList.add('arrastando'); }
      bloco.style.left = c.t0 * E.pps + 'px'; bloco.style.width = Math.max(18, c.dur * E.pps) + 'px';
      desenhar();
    };
    bloco.onpointerup = () => { bloco.onpointermove = bloco.onpointerup = null; tudo(); };
  }
  function fxMesclado(s, t) {  // trecho + camadas de ajuste ativas naquele tempo
    const r = {...FX0, ...s};
    E.ajustesFaixa.forEach(c => {
      if (t < c.t0 || t > c.t0 + c.dur) return;
      r.brilho = clamp((r.brilho || 0) + (c.brilho || 0), -0.5, 0.5);
      r.contraste = clamp((r.contraste ?? 1) * (c.contraste ?? 1), 0.5, 2);
      r.sat = clamp((r.sat ?? 1) * (c.sat ?? 1), 0, 3);
      r.blur = clamp((r.blur || 0) + (c.blur || 0), 0, 20);
      r.nitidez = clamp((r.nitidez || 0) + (c.nitidez || 0), 0, 2);
      r.pb = !!(r.pb || c.pb); r.sepia = !!(r.sepia || c.sepia); r.vinheta = !!(r.vinheta || c.vinheta);
      r.contraluz = clamp((r.contraluz || 0) + (c.contraluz || 0), 0, 1);
      for (const k of ['negativo', 'verde', 'magenta', 'rose', 'vermelho'])
        r[k] = clamp((r[k] || 0) + (c[k] || 0), 0, 1);
      r.pixel = clamp((r.pixel || 0) + (c.pixel || 0), 0, 30);
    });
    return r;
  }
  function segsParaExportar() {  // corta os trechos nas bordas do ajuste e mescla a cor
    if (!E.ajustesFaixa.length) return E.segs.map(s => ({...s, preto: !faixaEfetiva('video'),
      vol: faixaEfetiva('voz') ? s.vol : 0}));
    const bordas = [...new Set(E.ajustesFaixa.flatMap(c => [c.t0, c.t0 + c.dur]))].sort((a, b) => a - b);
    const saida = [];
    E.segs.forEach((s, i) => {
      const iniT = inicio(i), fimT = iniT + dur(s);
      const cortes = [iniT, ...bordas.filter(t => t > iniT + 0.05 && t < fimT - 0.05), fimT];
      for (let k = 0; k < cortes.length - 1; k++) {
        const de = cortes[k], ate = cortes[k + 1];
        const fx = fxMesclado(s, (de + ate) / 2);
        saida.push({...s, ...fx, preto: !faixaEfetiva('video'), vol: faixaEfetiva('voz') ? s.vol : 0,
          ini: s.ini + (de - iniT) * s.vel, fim: s.fim - (fimT - ate) * s.vel,
          trans: k === 0 ? s.trans : 'corte', trans_dur: s.trans_dur});
      }
    });
    return saida;
  }
  function ligadosAjuste(obj) {  // resumo do que esta ligado (so leitura)
    const lig = AJUSTES.filter(([k]) => {
      const v = AJ_BOOL[k] ? (obj[k] ? 1 : 0) : (obj[k] ?? FX0[k]);
      return v !== (AJ_BOOL[k] ? 0 : FX0[k]);
    }).map(([, rot]) => rot);
    return lig.length ? lig.join(', ') : 'nada ainda — escolha na coluna Ajuste';
  }
  function inspAjuste() {
    /* ajuste-unico96: a camada e um bloco simples; cor/efeito moram na
       MESMA coluna Ajuste do trecho. Aqui so fica o 'quando vale'. */
    const c = E.ajustesFaixa[E.selAj];
    el.insp.innerHTML = `<b>Ajuste sobre os trechos — camada</b>
      <div class="ed-grupo"><b>Quando vale</b><small>Este bloco laranja vale para todos os trechos embaixo dele, na prévia e no vídeo final. Arraste o bloco e as bordas na linha do tempo, ou ajuste aqui:</small>
      <div class="row"><label class="field">Aparece no segundo<input type="number" data-ajf="t0" min="0" step="0.1" value="${c.t0.toFixed(1)}"></label>
      <label class="field">Fica por (s)<input type="number" data-ajf="dur" min="0.3" step="0.1" value="${c.dur.toFixed(1)}"></label>
      <span class="calc">some no segundo <b data-calc="some">${(c.t0 + c.dur).toFixed(1).replace('.', ',')}s</b></span></div></div>
      <div class="ed-grupo"><b>Cor e efeito</b><small>Use a coluna <b>Ajuste</b> ao lado da prévia — é a mesma coluna do trecho. Como este bloco está selecionado, ela está valendo <b>sobre os trechos</b> agora (o título em cima da coluna mostra isso). Para ajustar um trecho só, clique no trecho.</small>
      <p>Ligado agora: <b data-aj-ligados>${ligadosAjuste(c)}</b></p></div>
      <div class="row"><button type="button" class="sec" data-a="duplicar">Duplicar</button>
      <button type="button" class="sec" data-a="remover">Remover</button></div>`;
    el.insp.onchange = null;
    el.insp.oninput = ev => {
      const k = ev.target.dataset.ajf; if (!k) return;
      const t = ev.target;
      c[k] = t.type === 'checkbox' ? t.checked : parseFloat(t.value);
      if (typeof c[k] === 'number' && isNaN(c[k])) return;
      c.t0 = clamp(c.t0, 0, Math.max(0, total() - 0.3));
      c.dur = clamp(c.dur, 0.3, Math.max(0.3, total() - c.t0));
      const so = el.insp.querySelector('[data-calc="some"]');
      if (so) so.textContent = (c.t0 + c.dur).toFixed(1).replace('.', ',') + 's';
      renderAjustesFaixa(); desenhar();
    };
    el.insp.onclick = ev => { const a = ev.target.closest('[data-a]')?.dataset.a; if (a) acao(a); };
  }

  /* arrastar da biblioteca / botoes de camada para a linha do tempo */
  function montarArrasteExterno() {
    raiz.querySelectorAll('[data-cam]').forEach(b => {
      b.draggable = true;
      b.ondragstart = e => { e.dataTransfer.setData('text/painel-camada', b.dataset.cam); e.dataTransfer.effectAllowed = 'copy'; };
    });
    el.linha.addEventListener('dragover', e => {
      if ([...e.dataTransfer.types].some(t => t.startsWith('text/painel-'))) {
        e.preventDefault(); e.dataTransfer.dropEffect = 'copy'; el.linha.classList.add('soltando');
      }
    });
    el.linha.addEventListener('dragleave', () => el.linha.classList.remove('soltando'));
    el.linha.addEventListener('drop', e => {
      el.linha.classList.remove('soltando');
      const clip = e.dataTransfer.getData('text/painel-clip');
      const camada = e.dataTransfer.getData('text/painel-camada');
      if (!clip && !camada) return;
      e.preventDefault();
      const t = tempoDoEvento(e);
      if (clip && e.shiftKey) sobrescreverClipe(clip, t);
      else if (clip && e.altKey) {
        const alvo = E.segs.findIndex((s, k) => t >= inicio(k) && t < inicio(k) + dur(s));
        if (alvo >= 0) substituirClipe(alvo, clip);
        else aviso('Solte sobre um trecho para substituir (Alt).', true);
      } else if (clip) {
        let indice = 0;
        E.segs.forEach((s, k) => { if (t > inicio(k) + dur(s) / 2) indice++; });
        adicionar(clip, indice, true);
      } else if (camada === 'ajuste') novaAjuste(t);
      else novaCamada(camada, t);
    });
  }

  /* ---------------- coluna Ajuste (uma so, dois escopos) ---------------- */
  function alvoAjuste() {
    if (E.selAj >= 0 && E.ajustesFaixa[E.selAj])
      return {obj: E.ajustesFaixa[E.selAj], camada: true,
              rotulo: 'Ajuste sobre os trechos — camada'};
    if (E.selCam >= 0 || E.selLeg >= 0 || E.selMus || E.selA3 >= 0) return null;
    const s = E.segs[E.sel];
    if (!s || s.buraco) return null;
    return {obj: s, camada: false, rotulo: 'Ajuste deste trecho'};
  }
  function montarAjustes() {
    el.ajustes.innerHTML = AJUSTES.map(([k, rot, , , , ic]) =>
      `<button type="button" data-aj="${k}" title="Ajustar ${rot.toLowerCase()}"><span class="ic">${ic}</span><span class="rot">${rot}</span></button>`).join('');
    el.ajustes.onclick = ev => {
      const b = ev.target.closest('[data-aj]'); if (!b) return;
      E.ajuste = b.dataset.aj; sincAjuste();
    };
    el.ajuste.oninput = () => {
      const alvo = alvoAjuste();
      if (!alvo) return aviso('Clique num trecho (ajuste só dele) ou no bloco laranja (ajuste sobre os trechos) para usar a coluna Ajuste.', true);
      const k = E.ajuste;
      alvo.obj[k] = AJ_BOOL[k] ? +el.ajuste.value >= 1 : parseFloat(el.ajuste.value);
      sincAjuste(true); desenhar();
    };
    sincAjuste();
  }

  function sincAjuste(soMarcas) {
    if (!el.ajustes) return;
    const alvo = alvoAjuste();
    const obj = alvo ? alvo.obj : null;
    const escopo = el['ajuste-escopo'];
    if (escopo) {
      escopo.textContent = alvo ? alvo.rotulo
        : 'Ajuste — clique num trecho ou no bloco laranja';
      escopo.classList.toggle('camada', !!(alvo && alvo.camada));
      escopo.classList.toggle('nada', !alvo);
    }
    el.ajustes.querySelectorAll('[data-aj]').forEach(b => {
      const k = b.dataset.aj;
      b.classList.toggle('sel', k === E.ajuste);
      const v = obj ? (AJ_BOOL[k] ? (obj[k] ? 1 : 0) : (obj[k] ?? FX0[k])) : FX0[k];
      b.classList.toggle('ativo', !!obj && v !== (AJ_BOOL[k] ? 0 : FX0[k]));
      b.title = 'Ajustar ' + b.textContent.trim().toLowerCase()
        + (alvo ? (alvo.camada ? ' — vale para os trechos embaixo da camada'
                               : ' — vale só para este trecho')
                : ' — clique num trecho ou no bloco laranja primeiro');
    });
    const lig = el.insp && el.insp.querySelector('[data-aj-ligados]');
    if (lig && alvo && alvo.camada) lig.textContent = ligadosAjuste(alvo.obj);
    if (soMarcas) return;
    const [k, rot, a, b, p] = AJUSTES.find(x => x[0] === E.ajuste) || AJUSTES[0];
    el.ajuste.min = a; el.ajuste.max = b; el.ajuste.step = p;
    el.ajuste.disabled = !alvo;
    el.ajuste.value = obj ? (AJ_BOOL[k] ? (obj[k] ? 1 : 0) : (obj[k] ?? FX0[k])) : FX0[k];
    el['ajuste-nome'].textContent = rot + (alvo ? (alvo.camada ? ' — camada' : ' — trecho') : '');
  }

  /* keyframes: interpola entre pontos {t, ...} */
  function kfInterp(pontos, u, chave, padrao) {
    if (!pontos || !pontos.length) return padrao;
    const p = [...pontos].sort((a, b) => a.t - b.t);
    if (u <= p[0].t) return p[0][chave] ?? padrao;
    if (u >= p[p.length - 1].t) return p[p.length - 1][chave] ?? padrao;
    for (let k = 0; k < p.length - 1; k++) {
      if (u >= p[k].t && u <= p[k + 1].t) {
        const f = (u - p[k].t) / Math.max(0.001, p[k + 1].t - p[k].t);
        return (p[k][chave] ?? padrao) + ((p[k + 1][chave] ?? padrao) - (p[k][chave] ?? padrao)) * f;
      }
    }
    return padrao;
  }
  const volTrecho = (s, u) => (s && s.kfVol && s.kfVol.length)
    ? kfInterp(s.kfVol, Math.max(0, u || 0), 'vol', s.vol ?? 100) : (s ? (s.vol ?? 100) : 100);

  /* ---------------- inspetor ---------------- */
  function fxHtml(s) {
    const r = (k, rot, a, b, p) => `<label class="field">${rot}<input type="range" data-fx="${k}" min="${a}" max="${b}" step="${p}" value="${s[k] ?? FX0[k]}"></label>`;
    const op = (l, atual) => l.map(([v, t]) => `<option value="${v}"${v === atual ? ' selected' : ''}>${t}</option>`).join('');
    return `<details class="mais"${E.fxAberto ? ' open' : ''} id="ed-fx"><summary>2 · Filtro, efeito e volume do trecho</summary>
      <div class="ed-grupo"><b>Cor e movimento</b><div class="row"><label class="field">Filtro pronto<select data-fx="preset">${op([['', 'Escolha...'], ['nenhum', 'Nenhum (zerar)'], ['pb', 'Preto e branco'], ['sepia', 'Sépia'], ['vivido', 'Vívido'], ['fosco', 'Fosco'], ['dramatico', 'Dramático'], ['sonhador', 'Sonhador']], '')}</select></label>
      <label class="field">Efeito do trecho<select data-fx="efeito">${op([['nenhum', 'Nenhum'], ['fade', 'Fade (entra e sai do preto)'], ['zoomin', 'Zoom lento para dentro'], ['zoomout', 'Zoom lento para fora']], s.efeito || 'nenhum')}</select></label></div>
      <p><small>Cor e efeito deste trecho ficam na coluna <b>Ajuste</b> ao lado da prévia (brilho, contraste, saturação, sépia, contra a luz, borrado, nitidez, preto e branco, vinheta, negativo, verde, pixelado, vermelho, rosé e magenta), com a intensidade no controle vertical. É a mesma coluna da camada: clicando no bloco laranja (+ Ajuste sobre trechos, no painel Adicionar ao vídeo), ela passa a valer sobre os trechos embaixo dele — o título em cima da coluna mostra onde está valendo.</small></p></div>
      <div class="ed-grupo"><b>Som do trecho</b><div class="row">${r('vol', 'Volume do trecho (%)', 0, 200, 5)}</div>
      <div class="row"><button type="button" class="sec" data-kf-vol>+ Keyframe de volume no cursor</button></div>
      <div class="ed-kf">${(s.kfVol || []).map((p, k) =>
        `<button type="button" class="sec" data-kf-vol-rem="${k}" title="Clique para remover">◆ ${fmt(p.t)} · ${Math.round(p.vol)}% ✕</button>`).join('')}
        ${(s.kfVol || []).length ? '<small>Volume muda sozinho entre os pontos.</small>' : '<small>Sem keyframes: volume fixo no controle acima.</small>'}</div></div>
      <div class="ed-grupo"><b>Cor profissional (LUT)</b>
      <div class="row"><label class="field">LUT de cor (.cube)<select data-fx="lut">
        <option value="">Sem LUT</option>${(E.luts || []).map(n =>
          `<option value="${esc(n)}"${s.lut === n ? ' selected' : ''}>${esc(n)}</option>`).join('')}</select></label>
        <button type="button" class="sec" data-lut-importar>Importar LUT .cube</button>
        <input type="file" id="ed-lut-arquivo" accept=".cube" hidden></div>
      <p><small>A prévia é aproximada e não mostra o LUT; ele vale no vídeo final.</small></p></div>
      <div class="row"><button type="button" class="sec" data-a="fxtodos">Aplicar filtro, efeito e volume a todos os trechos</button></div>
      </details>`;
  }

  function filtroCanvas(s, k) {  // a prévia usa os filtros do navegador (parecidos com os do ffmpeg)
    const cl = s.contraluz || 0;
    const f = [`brightness(${1 + (s.brilho || 0) + 0.35 * cl})`, `contrast(${(s.contraste ?? 1) * (1 - 0.15 * cl)})`, `saturate(${s.sat ?? 1})`];
    if (s.pb) f.push('grayscale(1)');
    if (s.sepia) f.push('sepia(1)');
    if (s.blur) f.push(`blur(${s.blur * k}px)`);
    if (s.negativo) f.push(`invert(${clamp(s.negativo, 0, 1)})`);
    return f.join(' ');
  }

  function sincMusica(forcar) {
    const au = E.audio;
    if (!faixaEfetiva('audio')) { if (au && !au.paused) au.pause(); return; }
    if (!E.musica || !au || !isFinite(au.duration) || !au.duration) return;
    const p = pecasMus().find(x => E.t >= x.ini && E.t <= x.fim);
    if (!p) { if (!au.paused) au.pause(); return; }
    const alvo = (p.fonte + (E.t - p.ini)) % au.duration;
    if (forcar || Math.abs(au.currentTime - alvo) > 0.6) au.currentTime = alvo;
    if (E.tocando && au.paused) au.play().catch(() => {});
  }

  /* Transicao mora na gaveta do botao TRANSICAO (padrao Midia/Acabamento);
     o inspetor nao tem mais a secao duplicada. */
  function transAlvo() {
    if (E.segs.length < 2) return -1;
    E.transSel = clamp(E.transSel || 1, 1, E.segs.length - 1);
    return E.transSel;
  }

  function renderTrans() {
    const corpo = el['trans-corpo']; if (!corpo) return;
    if (E.segs.length < 2) {
      corpo.innerHTML = `<p><small>A transição fica entre dois trechos. Coloque pelo menos dois vídeos na linha do tempo (botão MÍDIA) e volte aqui para escolher como um entra no outro.</small></p>`;
      return;
    }
    const i = transAlvo(), s = E.segs[i], td = tdur(i);
    const chips = E.segs.map((o, k) => k === 0 ? '' :
      `<button type="button" class="sec ed-juncao-chip${k === i ? ' sel' : ''}" data-juncao="${k}" title="${esc(rotuloTrans(o))}">Trecho ${k} → ${k + 1}${tdur(k) ? ' ◆' : ''}</button>`).join('');
    corpo.innerHTML = `
      <h4>1 · Entre quais trechos</h4>
      <div class="ed-juncoes">${chips}</div>
      <div class="ed-estilo-unico"><b>2 · Como um entra no outro (para o trecho ${i + 1})</b>
      <div class="row"><label class="field">Tipo<select data-tr="trans"><optgroup label="Favoritos">${TRANSICOES.map(([v, t]) => `<option value="${v}"${(s.trans || 'corte') === v ? ' selected' : ''}>${t}</option>`).join('')}</optgroup>${CATALOGO_TRANS.map(([fam, itens]) => `<optgroup label="${fam}">${itens.map(([v, t]) => `<option value="${v}"${s.trans === v ? ' selected' : ''}>${t}</option>`).join('')}</optgroup>`).join('')}</select></label>
      <label class="field">Duração<select data-tr="trans_dur"${td ? '' : ' disabled'}>${[...new Set([0.3, 0.5, 1, 2, ...(td && ![0.3, 0.5, 1, 2].some(v => Math.abs(td - v) < 0.01) ? [Math.round(td * 100) / 100] : [])])].sort((a, b) => a - b).map(v => `<option value="${v}"${Math.abs(td - v) < 0.01 ? ' selected' : ''}>${String(v).replace('.', ',')} s</option>`).join('')}</select></label>
      <button type="button" class="sec" data-a="vertrans">Ver a transição</button></div>
      <small>${td ? `Os trechos se sobrepõem por ${td.toFixed(1).replace('.', ',')} s e o vídeo final fica esse tanto mais curto.` : 'Corte seco: um trecho termina e o outro começa, sem sobrepor. Escolha um tipo acima para suavizar a passagem.'}</small></div>`;
  }

  function luzTransicao(ligada) {
    const b = document.querySelector('[data-barra="transicao"]');
    if (b) b.classList.toggle('aceso', !!ligada);
  }

  function abrirTransicao(i, mover) {
    if (typeof i === 'number' && i >= 1) E.transSel = i;
    else if (E.sel >= 1 && E.sel < E.segs.length) E.transSel = E.sel;
    renderTrans();
    const d = el['trans-det']; if (d) d.classList.add('aberto'); luzTransicao(true);
    const alvo = transAlvo();
    if (mover && alvo >= 1) {
      E.sel = alvo; E.selCam = -1; E.selLeg = -1;
      if (E.tocando) alternar();
      renderLinha(); renderInsp(); renderTrans(); ir(inicio(alvo) + tdur(alvo) / 2);
    }
  }

  function fecharTransicao() {
    const d = el['trans-det']; if (d) d.classList.remove('aberto');
    luzTransicao(false);
  }

  function renderInsp() {
    sincAjuste();
    if (E.selAj >= 0 && E.ajustesFaixa[E.selAj]) return inspAjuste();
    if (E.selA3 >= 0 && (E.audios3 || [])[E.selA3]) return inspA3();
    if (E.selMus && E.musica) return inspMusica();
    if (E.selLeg >= 0 && E.legendas[E.selLeg]) return inspLeg();
    if (E.selCam >= 0 && E.camadas[E.selCam]) return inspCam();
    el.insp.oninput = null;
    const s = E.segs[E.sel];
    if (!s) { el.insp.innerHTML = '<b>Trecho selecionado</b><p><small>Clique num bloco da linha do tempo para ajustar o início, o fim e a velocidade.</small></p>'; return; }
    if (s.buraco) {
      el.insp.innerHTML = `<b>Buraco de ${fmt(dur(s))}</b>
        <p><small>Tela preta e silêncio aqui (lift). Arraste a borda direita para mudar o tamanho, ou remova para fechar.</small></p>
        <div class="row"><label class="field">Dura (s)<input type="number" step="0.1" min="0.2" data-gap value="${dur(s).toFixed(2)}"></label></div>
        <div class="row"><button type="button" class="sec" data-a="duplicar">Duplicar</button>
        <button type="button" class="sec" data-a="remover">Remover (fechar o buraco)</button></div>`;
      el.insp.oninput = ev => { if (ev.target.dataset.gap !== undefined) {
        s.durGap = clamp(parseFloat(ev.target.value) || 1, 0.2, 600); s.fim = s.durGap; renderLinha(); } };
      el.insp.onclick = ev => { const a = ev.target.closest('[data-a]')?.dataset.a; if (a) acao(a); };
      return;
    }
    el.insp.innerHTML = `<b>Trecho ${E.sel + 1}: ${esc(nome(s.clip))}</b>
      <div class="ed-grupo"><b>1 · Qual pedaço do vídeo</b><div class="row">
      <label class="field">Começa no segundo<input type="number" step="0.1" min="0" data-k="ini" value="${s.ini.toFixed(1)}"></label>
      <label class="field">Termina no segundo<input type="number" step="0.1" data-k="fim" value="${s.fim.toFixed(1)}"></label>
      <label class="field">Velocidade<select data-k="vel">${VELS.map(v => `<option value="${v}"${v === s.vel ? ' selected' : ''}>${v}x</option>`).join('')}</select></label>
      <span class="calc">dura <b>${dur(s).toFixed(1).replace('.', ',')}s</b> no vídeo</span></div></div>
      ${fxHtml(s)}
      <details class="mais ed-grupo"><summary>Remover fundo e melhorar</summary>
      <small>Remover fundo cria o trecho transparente na faixa V2, por cima deste. Melhorar entra como clipe novo logo depois, sem mexer no original. Melhorar não inventa detalhe que não existe.</small>
      <div class="row">
      <button type="button" class="sec" data-tratar-trecho="fundo">✂ Remover fundo (vira V2)</button>
      <button type="button" class="sec" data-tratar-trecho="melhorar">✨ Melhorar imagem</button>
      <label class="chk"><input type="checkbox" data-tratar-forte> forte</label>
      <label class="chk"><input type="checkbox" data-tratar-ampliar> ampliar 2x</label>
      <label class="chk"><input type="checkbox" data-tratar-pesado> segmentação pesada (demora)</label>
      </div><div data-tratar-caixa><small data-tratar-status></small></div></details>
      <div class="row ed-acoes">
      <button type="button" class="sec" data-a="dividir" title="Dividir no cursor (S)" aria-label="Dividir no cursor (S)"><svg viewBox="0 0 24 24" fill="rgba(244,114,182,.25)" stroke="#a78bfa" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="6" r="2.6"/><circle cx="6" cy="18" r="2.6"/><path d="M8.2 7.8 20 19M8.2 16.2 20 5"/></svg></button>
      <button type="button" class="sec" data-a="duplicar" title="Duplicar (Ctrl+D)" aria-label="Duplicar (Ctrl+D)"><svg viewBox="0 0 24 24" fill="rgba(244,114,182,.25)" stroke="#a78bfa" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg></button>
      <button type="button" class="sec" data-a="esq" title="Mover para a esquerda" aria-label="Mover para a esquerda"><svg viewBox="0 0 24 24" fill="rgba(244,114,182,.25)" stroke="#a78bfa" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H6M11 6l-6 6 6 6"/></svg></button>
      <button type="button" class="sec" data-a="dir" title="Mover para a direita" aria-label="Mover para a direita"><svg viewBox="0 0 24 24" fill="rgba(244,114,182,.25)" stroke="#a78bfa" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h13M13 6l6 6-6 6"/></svg></button>
      <button type="button" class="sec" data-a="remover" title="Remover (Delete)" aria-label="Remover (Delete)"><svg viewBox="0 0 24 24" fill="rgba(244,114,182,.25)" stroke="#a78bfa" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v6M14 11v6"/></svg></button></div>`;
    el.insp.querySelector('#ed-fx').ontoggle = ev => { E.fxAberto = ev.target.open; };
    el.insp.oninput = ev => {
      const k = ev.target.dataset.fx; if (!k) return;
      const t = ev.target, v = t.type === 'checkbox' ? t.checked : t.type === 'range' ? parseFloat(t.value) : t.value;
      if (k === 'preset') { if (v) { Object.assign(s, {...FX0, vol: s.vol, efeito: s.efeito}, PRESETS[v]); renderInsp(); } return; }
      s[k] = v;
      if (k === 'vol') vid.volume = faixaEfetiva('voz') ? clamp(volTrecho(s, E.t - inicio(E.sel)) / 100, 0, 1) : 0;
    };
    el.insp.onchange = ev => {
      const k = ev.target.dataset.k; if (!k) return;
      const larg = E.info[s.clip]?.dur ?? s.fim, v = parseFloat(ev.target.value);
      if (k === 'ini') s.ini = clamp(v || 0, 0, s.fim - 0.2);
      if (k === 'fim') s.fim = clamp(v || larg, s.ini + 0.2, larg);
      if (k === 'vel') s.vel = v || 1;
      tudo();
    };
    el.insp.onclick = ev => {
      const modoTratar = ev.target.closest('[data-tratar-trecho]')?.dataset.tratarTrecho;
      if (modoTratar) {
        const caixa = el.insp.querySelector('[data-tratar-caixa]');
        const pedido = {clipe: s.clip, ini: s.ini, fim: s.fim, modo: modoTratar, tol: 0.18,
          forte: !!el.insp.querySelector('[data-tratar-forte]')?.checked,
          ampliar: !!el.insp.querySelector('[data-tratar-ampliar]')?.checked,
          pesado: !!el.insp.querySelector('[data-tratar-pesado]')?.checked};
        caixa.querySelector('[data-tratar-status]').textContent = 'Tirando um quadro para o antes/depois…';
        falarTratar('/api/ferramentas/tratar-previa', pedido).then(r => {
          if (r.erro) { caixa.innerHTML = '<small>' + esc(r.erro) + '</small>'; return; }
          caixa.innerHTML = htmlAntesDepois(r)
            + `<p><small>Tempo estimado: cerca de ${modoTratar === 'fundo'
                ? (pedido.pesado ? r.estimativa_pesado_seg : r.estimativa_chroma_seg)
                : r.estimativa_seg} s.</small></p>`
            + '<div class="row"><button type="button" data-tratar-aplicar>Aplicar de verdade</button></div>'
            + '<small data-tratar-status></small>';
          caixa.querySelector('[data-tratar-aplicar]').onclick = () => {
            tratarVideoPedido({...pedido, cor: r.cor || ''}, caixa, res => {
              if (modoTratar === 'melhorar') {
                window.PainelEditor.adicionarAposSelecionado(res.nome);
              } else {
                infoClip(res.nome).then(mm => {
                  const iniT = inicio(E.sel);
                  E.camadas.push({id: ++E.n, tipo: 'pip', faixa: 'v2', clip: res.nome,
                    ini: 0, fim: mm ? mm.dur : dur(s), vel: 1, t0: iniT,
                    dur: Math.min(dur(s), mm ? mm.dur : dur(s)),
                    entrada: 'nenhuma', saida: 'nenhuma', opac: 100, x: 50, y: 50,
                    pos: 'centro', tam: 900, redondo: 0, contorno: '#ffffff', espessura: 0,
                    som: false, vol: 100});
                  E.selCam = E.camadas.length - 1; E.selA3 = -1; tudo();
                  aviso('Trecho sem fundo na faixa V2, por cima do V1. Desligue o V1 no chip para ver só ele. Ctrl+Z desfaz.');
                });
              }
            });
          };
        });
        return;
      }
      if (ev.target.closest('[data-lut-importar]')) {
        const arq = document.getElementById('ed-lut-arquivo');
        arq.onchange = async () => {
          const f = arq.files[0]; if (!f) return;
          const r = await api('/api/editor/lut?n=' + encodeURIComponent(f.name),
            {method: 'POST', body: await f.arrayBuffer()});
          if (r.erro) return aviso('Não consegui importar o LUT: ' + r.erro, true);
          E.luts = r.luts || E.luts; s.lut = r.nome; renderInsp(); confirmar();
          aviso('LUT importado e aplicado neste trecho: ' + r.nome);
        };
        return arq.click();
      }
      if (ev.target.closest('[data-kf-vol]')) {
        const u = clamp(E.t - inicio(E.sel), 0, dur(s));
        s.kfVol = [...(s.kfVol || []).filter(p => Math.abs(p.t - u) > 0.05),
          {t: Math.round(u * 100) / 100, vol: s.vol ?? 100}].sort((a, b) => a.t - b.t);
        renderInsp(); confirmar();
        aviso('Keyframe de volume em ' + fmt(u) + ' com ' + Math.round(s.vol ?? 100) + '%. Mova o cursor, mude o volume e crie outro ponto.');
        return;
      }
      const rem = ev.target.closest('[data-kf-vol-rem]');
      if (rem) { s.kfVol.splice(+rem.dataset.kfVolRem, 1); renderInsp(); confirmar(); return; }
      const a = ev.target.closest('[data-a]')?.dataset.a; if (a) acao(a);
    };
  }

  function acao(a) {
    if ((a === 'remover' || a === 'duplicar') && E.selGrupo && E.selGrupo.length > 1
        && E.selCam < 0 && E.selLeg < 0 && !E.selMus && E.selAj < 0) {
      if (!podeEditar('video')) return;
      const grupo = [...E.selGrupo].sort((x, y) => x - y);
      if (a === 'remover') {
        E.segs = E.segs.filter((_, k) => !grupo.includes(k));
        E.segs.forEach((s, k) => { if (k === 0) s.trans = 'corte'; });
        E.sel = Math.min(grupo[0], E.segs.length - 1);
        aviso(grupo.length + ' trechos removidos (extract). Ctrl+Z desfaz.');
      } else {
        const copias = grupo.map(k => ({...E.segs[k], trans: 'corte'}));
        E.segs.splice(grupo[grupo.length - 1] + 1, 0, ...copias);
        aviso(grupo.length + ' trechos duplicados.');
      }
      E.selGrupo = []; E.t = clamp(E.t, 0, total()); return tudo();
    }
    if (E.selAj >= 0 && E.ajustesFaixa[E.selAj]) {
      if (!podeEditar('camadas')) return;
      const c = E.ajustesFaixa[E.selAj];
      if (a === 'remover') { E.ajustesFaixa.splice(E.selAj, 1); E.selAj = -1; }
      if (a === 'duplicar') { E.ajustesFaixa.splice(E.selAj + 1, 0, {...c, id: ++E.n, t0: Math.min(c.t0 + 0.5, Math.max(0, total() - 0.5))}); E.selAj++; }
      return tudo();
    }
    if (E.selMus && E.musica) { if (!podeEditar('audio')) return;
      if (a === 'remover') rippleMusica(); else if (a === 'dividir') dividirMusica(); return; }
    if (E.selLeg >= 0 && E.legendas[E.selLeg]) { if (!podeEditar('legenda')) return; return acaoLeg(a); }
    if (E.selA3 >= 0 && (E.audios3 || [])[E.selA3]) {
      if (!podeEditar('a3')) return;
      const a3 = E.audios3[E.selA3];
      if (a === 'remover') { E.audios3.splice(E.selA3, 1); E.selA3 = -1; pausarA3(); }
      if (a === 'duplicar') { const d = a3.fim - a3.ini;
        E.audios3.splice(E.selA3 + 1, 0, {...a3, id: ++E.n, ini: Math.min(a3.fim + 0.05, Math.max(0, total() - 0.3)),
          fim: Math.min(total(), a3.fim + 0.05 + d)}); E.selA3++; }
      return tudo();
    }
    if (E.selCam >= 0 && E.camadas[E.selCam]) {  // ações das camadas
      if (!podeEditar(faixaCam(E.camadas[E.selCam]))) return;
      const c = E.camadas[E.selCam];
      if (a === 'remover') { E.pips.delete(c.id); E.camadas.splice(E.selCam, 1); E.selCam = -1; }
      if (a === 'duplicar') { E.camadas.splice(E.selCam + 1, 0, {...c, id: ++E.n, t0: Math.min(c.t0 + 0.5, Math.max(0, total() - 0.5))}); E.selCam++; }
      return tudo();
    }
    const s = E.segs[E.sel]; if (!s) return;
    if (a !== 'vertrans' && !podeEditar('video')) return;
    if (a === 'lift') {
      if (s.buraco) return aviso('Isso já é um buraco.', true);
      E.segs[E.sel] = {buraco: true, durGap: dur(s), clip: '', ini: 0, fim: dur(s), vel: 1,
        trans: 'corte', trans_dur: 0.5, ...FX0, vol: 0};
      aviso('Lift: trecho removido deixando buraco de ' + fmt(dur(s)) + ' (tela preta). Ctrl+Z desfaz.');
      return tudo();
    }
    if (a === 'fxtodos') {
      const fx = {}; Object.keys(FX0).forEach(k => { fx[k] = s[k] ?? FX0[k]; });
      E.segs.forEach(o => Object.assign(o, fx)); aviso('Filtros, efeito e volume aplicados a todos os trechos.');
      return renderInsp();
    }
    if (a === 'vertrans') { const i = transAlvo(); if (i >= 1) { ir(Math.max(0, inicio(i) - 0.3)); if (!E.tocando) alternar(); } return; }
    const J = juncoes();
    if (a === 'remover') { const r = E.sel; E.segs.splice(r, 1); J.splice(r >= 1 ? r + 1 : 1, 1); aplicarJuncoes(J); E.sel = Math.min(r, E.segs.length - 1); }
    if (a === 'duplicar') { E.segs.splice(E.sel + 1, 0, {...s, trans: 'corte'}); J.splice(E.sel + 1, 0, {trans: 'corte', trans_dur: 0.5}); aplicarJuncoes(J); E.sel++; }
    if (a === 'esq' && E.sel > 0) { [E.segs[E.sel - 1], E.segs[E.sel]] = [s, E.segs[E.sel - 1]]; aplicarJuncoes(J); E.sel--; }
    if (a === 'dir' && E.sel < E.segs.length - 1) { [E.segs[E.sel + 1], E.segs[E.sel]] = [s, E.segs[E.sel + 1]]; aplicarJuncoes(J); E.sel++; }
    if (a === 'dividir' && s.buraco) {
      const ini = inicio(E.sel), corte = E.t - ini;
      if (corte < 0.2 || corte > dur(s) - 0.2) return aviso('Coloque o cursor dentro do buraco para dividir.', true);
      E.segs.splice(E.sel, 1, {...s, durGap: corte, fim: corte}, {...s, durGap: dur(s) - corte, fim: dur(s) - corte});
      E.sel++; return tudo();
    }
    if (a === 'dividir') {
      const ini = inicio(E.sel), m = s.ini + (E.t - ini) * s.vel;
      if (E.t <= ini || m <= s.ini + 0.1 || m >= s.fim - 0.1) return aviso('Coloque o cursor dentro do trecho (e longe das pontas) para dividir.', true);
      E.segs.splice(E.sel, 1, {...s, fim: m}, {...s, ini: m, trans: 'corte'});
      J.splice(E.sel + 1, 0, {trans: 'corte', trans_dur: 0.5}); aplicarJuncoes(J); E.sel++;
    }
    E.t = clamp(E.t, 0, total());
    tudo();
  }

  /* ---------------- desfazer, refazer, projetos e atalhos ---------------- */
  const estado = () => ({
    versao: 1, segs: E.segs.map(s => ({...s})), camadas: E.camadas.map(({_lane, id, ...c}) => c), legendas: E.legendas.map(({id, ...c}) => c),
    estiloLeg: {...E.estiloLeg}, aspecto: E.aspecto, modo: E.modo, musica: E.musica, musIni: E.musIni, musFim: E.musFim, musPecas: E.musPecas ? E.musPecas.map(p => ({...p})) : null, audioCfg: {...E.audioCfg}, mvol: E.mvol, qual: E.qual,
    marcadores: E.marcadores.map(m => ({...m})), entrada: E.entrada, saida: E.saida,
    ajustesFaixa: E.ajustesFaixa.map(({id, ...c}) => c), faixas: {...E.faixas}, pps: E.pps,
    audios3: (E.audios3 || []).map(({id, ...a}) => a),
    snap: E.snap, ripple: E.ripple, travadas: {...E.travadas}, solo: {...E.solo}, destino: E.destino,
    fontePadrao: E.fontePadrao || 'arial', modeloBib: E.modeloBib || '',
    produto: {...(E.produto || {})}});
  let tAuto = 0, tConf = 0, tApagar = 0;

  function mostrarStatus() {
    if (!el.pstatus) return;
    el.undo.disabled = !E.hist.length; el.redo.disabled = !E.refaz.length;
    el.pstatus.textContent = E.salvo === E.ultimo ? (E.nomeProj ? 'Salvo' : '') : (E.segs.length ? 'Alterações ainda não salvas' : '');
  }

  function confirmar() {  // guarda um "ponto de volta" sempre que algo mudou
    const s = JSON.stringify(estado());
    if (s === E.ultimo) return mostrarStatus();
    if (E.ultimo !== null) { E.hist.push(E.ultimo); if (E.hist.length > 100) E.hist.shift(); }
    E.refaz = []; E.ultimo = s; mostrarStatus();
    clearTimeout(tAuto);  // cópia de segurança automática, para não perder o trabalho se o painel fechar
    if (E.segs.length) tAuto = setTimeout(() => api('/api/editor/salvar', {method: 'POST', body: JSON.stringify({auto: true, projeto: estado()})}), 2500);
  }

  async function aplicar(s, historico) {  // coloca um projeto na tela (usado por desfazer, refazer, abrir e novo)
    confirmar();
    if (historico) { E.hist.push(E.ultimo); E.refaz = []; }
    const nomes = [...new Set([...(s.segs || []).filter(x => !x.buraco).map(x => x.clip), ...(s.camadas || []).filter(c => c.tipo === 'pip').map(c => c.clip)])];
    const existe = {}; await Promise.all(nomes.map(async n => { existe[n] = !!(await infoClip(n)); }));
    const perdidos = nomes.filter(n => !existe[n]).length;
    if (E.tocando) alternar();
    E.segs = (s.segs || []).filter(x => x.buraco || existe[x.clip]).map(x => ({trans: 'corte', trans_dur: 0.5, ...FX0, vel: 1, ...x}));
    E.segs.forEach((x, i) => {
      if (x.buraco) { x.durGap = clamp(+x.durGap || 1, 0.2, 600); x.ini = 0; x.fim = x.durGap; x.vel = 1; x.trans = 'corte'; return; }
      const d = E.info[x.clip].dur; x.ini = clamp(+x.ini || 0, 0, d - 0.2); x.fim = clamp(+x.fim || d, x.ini + 0.2, d);
      x.trans = i === 0 || !TRANS_TODAS.has(x.trans) ? 'corte' : x.trans;
      x.trans_dur = clamp(+x.trans_dur || 0.5, 0.1, 2);
    });
    E.pips.forEach(v => v.pause()); E.pips.clear();
    E.camadas = (s.camadas || []).filter(c => c.tipo !== 'pip' || existe[c.clip]).map(c => ({...c, id: ++E.n}));
    E.legendas = (s.legendas || []).map(c => ({...c, id: ++E.n}));
    E.estiloLeg = {...ESTILO0, ...(s.estiloLeg || {})};
    E.aspecto = TAM[s.aspecto] ? s.aspecto : '9:16';
    E.modo = ['borrar', 'cobrir', 'inteiro'].includes(s.modo) ? s.modo : 'borrar';
    E.mvol = Number.isFinite(+s.mvol) ? +s.mvol : 40;
    E.qual = ['rascunho', 'normal', 'melhor'].includes(s.qual) ? s.qual : 'normal';
    el.asp.value = E.aspecto; el.modo.value = E.modo; el.qual.value = E.qual;
    el.mus.value = s.musica || ''; el.mus.onchange();  // se a música não existir mais, fica "Sem música"
    E.musIni = clamp(+s.musIni || 0, 0, Math.max(0, total() - 0.1));
    E.musFim = (s.musFim === null || s.musFim === undefined) ? null : clamp(+s.musFim, E.musIni + 0.1, Math.max(E.musIni + 0.1, total()));
    E.musPecas = (E.musica && Array.isArray(s.musPecas) && s.musPecas.length)
      ? s.musPecas.filter(p => p && isFinite(+p.ini) && isFinite(+p.fim) && +p.fim > +p.ini)
          .map(p => ({ini: clamp(+p.ini, 0, Math.max(0, total() - 0.1)), fim: clamp(+p.fim, 0.1, Math.max(0.1, total())), fonte: Math.max(0, +p.fonte || 0)}))
      : null;
    if (E.musPecas && !E.musPecas.length) E.musPecas = null;
    E.audioCfg = {...AUDIO0, ...(s.audioCfg || {})};
    E.marcadores = (Array.isArray(s.marcadores) ? s.marcadores : [])
      .filter(m => m && isFinite(+m.t)).map(m => ({t: clamp(+m.t, 0, total()),
        cor: CORES_MARC.includes(m.cor) ? m.cor : CORES_MARC[0], nota: String(m.nota || '').slice(0, 80)}));
    E.entrada = (s.entrada === null || s.entrada === undefined) ? null : clamp(+s.entrada || 0, 0, total());
    E.saida = (s.saida === null || s.saida === undefined) ? null : clamp(+s.saida || 0, 0, total());
    if (E.entrada !== null && E.saida !== null && E.saida <= E.entrada) E.entrada = E.saida = null;
    E.ajustesFaixa = (Array.isArray(s.ajustesFaixa) ? s.ajustesFaixa : [])
      .filter(c => c && isFinite(+c.t0) && isFinite(+c.dur))
      .map(c => ({...AJF0, ...c, id: ++E.n, t0: clamp(+c.t0, 0, Math.max(0, total() - 0.3)),
        dur: clamp(+c.dur, 0.3, Math.max(0.3, total()))}));
    E.faixas = {video: true, v2: true, v3: true, voz: true, legenda: true, audio: true, a3: true, camadas: true, ...(s.faixas || {})};
    pausarA3();
    E.audios3 = (Array.isArray(s.audios3) ? s.audios3 : [])
      .filter(a => a && a.arquivo && isFinite(+a.ini) && isFinite(+a.fim) && +a.fim > +a.ini)
      .map(a => ({id: ++E.n, arquivo: String(a.arquivo), ini: clamp(+a.ini, 0, Math.max(0, total() - 0.1)),
        fim: clamp(+a.fim, 0.1, Math.max(0.1, total())), fonte: Math.max(0, +a.fonte || 0),
        vol: clamp(+a.vol ?? 80, 0, 200)}));
    E.selA3 = -1;
    E.snap = s.snap !== false; E.ripple = !!s.ripple;
    E.travadas = {...(s.travadas || {})}; E.solo = {...(s.solo || {})};
    E.destino = FAIXAS.some(([k]) => k === s.destino) ? s.destino : 'video';
    E.produto = {nome: '', preco: '', beneficio: '', link: '', ia: false, publi: true, avaliacao: true, cor: true, ...(s.produto || {})};
    E.fontePadrao = FONTES_BIB.some(f => f[0] === s.fontePadrao) ? s.fontePadrao : 'arial';
    E.modeloBib = modeloBib(s.modeloBib) ? s.modeloBib : '';
    E.selGrupo = [];
    if (isFinite(+s.pps)) { E.pps = clamp(+s.pps, 15, 200); el.zoom.value = E.pps; }
    E.selMus = false; E.selPeca = 0;
    E.sel = E.segs.length ? 0 : -1; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.selAj = -1; E.t = 0;
    tamanhoTela(); sincEstilo(); E.ultimo = JSON.stringify(estado()); tudo(); mostrarStatus();
    if (perdidos) aviso(`${perdidos} clipe(s) deste projeto não existem mais na pasta e foram ignorados.`, true);
  }

  async function desfazer() {
    confirmar();
    if (!E.hist.length) return aviso('Não há nada para desfazer.');
    E.refaz.push(E.ultimo); await aplicar(JSON.parse(E.hist.pop()), false);
  }
  async function refazer() {
    confirmar();
    if (!E.refaz.length) return aviso('Não há nada para refazer.');
    E.hist.push(E.ultimo); await aplicar(JSON.parse(E.refaz.pop()), false);
  }

  document.addEventListener('click', e => {
    if (e.target.closest && e.target.closest('[data-tc="editor"]')) listarProjetos();
  });
  window.addEventListener('focus', () => listarProjetos());
  async function listarProjetos() {
    const l = await api('/api/editor/projetos'), quando = t => new Date(t * 1000).toLocaleString('pt-BR', {day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit'});
    el.plista.innerHTML = '<option value="">Escolha um projeto…</option>' + (Array.isArray(l) ? l : []).map(p => `<option value="${esc(p.nome)}">${esc(p.nome)} (${quando(p.quando)})</option>`).join('');
  }

  async function salvarProjeto() {
    const nome = el.pnome.value.trim();
    if (!nome) { el.pnome.focus(); return aviso('Dê um nome ao projeto para salvar.', true); }
    if (!E.segs.length) return aviso('Coloque pelo menos um clipe na linha do tempo antes de salvar.', true);
    confirmar();
    const r = await api('/api/editor/salvar', {method: 'POST', body: JSON.stringify({nome, projeto: {...estado(), nome}})});
    if (r.erro) return aviso('Não consegui salvar: ' + r.erro, true);
    E.nomeProj = r.nome; el.pnome.value = r.nome; E.salvo = E.ultimo; mostrarStatus(); listarProjetos();
    api('/api/editor/apagar', {method: 'POST', body: JSON.stringify({nome: '_automatico'})});
    aviso(`Projeto “${r.nome}” salvo.`);
  }

  async function abrirProjeto(nome) {
    if (!nome) return aviso('Escolha um projeto na lista.', true);
    const s = await api('/api/editor/projeto?n=' + encodeURIComponent(nome));
    if (s.erro) return aviso('Não consegui abrir: ' + s.erro, true);
    await aplicar(s, true); E.nomeProj = nome; el.pnome.value = nome; E.salvo = E.ultimo; mostrarStatus();
    aviso(`Projeto “${nome}” aberto. Dá para desfazer com Ctrl+Z.`);
  }

  async function novoProjeto() { await aplicar({segs: []}, true); E.nomeProj = ''; el.pnome.value = ''; E.salvo = null; mostrarStatus(); }

  async function apagarProjeto() {  // pede um segundo clique, sem janelas na frente
    const nome = el.plista.value;
    if (!nome) return aviso('Escolha na lista o projeto que quer apagar.', true);
    if (E.apagando !== nome) {
      E.apagando = nome; el.papagar.textContent = 'Clique de novo para apagar';
      clearTimeout(tApagar); tApagar = setTimeout(() => { E.apagando = ''; el.papagar.textContent = 'Apagar'; }, 5000); return;
    }
    E.apagando = ''; el.papagar.textContent = 'Apagar';
    await api('/api/editor/apagar', {method: 'POST', body: JSON.stringify({nome})});
    listarProjetos(); aviso(`Projeto “${nome}” apagado.`);
  }

  async function verificarAuto() {  // oferece recuperar o último trabalho que ficou sem salvar
    const s = await api('/api/editor/projeto?n=_automatico');
    if (s.erro || !Array.isArray(s.segs) || !s.segs.length || E.segs.length) return;
    el.recuperar.innerHTML = `<small>Encontrei um trabalho da última vez que não foi salvo (${s.segs.length} trecho${s.segs.length > 1 ? 's' : ''}).</small> <button type="button" class="sec" id="ed-rec-sim">Recuperar</button> <button type="button" class="sec" id="ed-rec-nao">Ignorar</button>`;
    document.getElementById('ed-rec-sim').onclick = async () => { el.recuperar.innerHTML = ''; await aplicar(s, true); E.salvo = null; mostrarStatus(); aviso('Trabalho recuperado.'); };
    document.getElementById('ed-rec-nao').onclick = () => { el.recuperar.innerHTML = ''; api('/api/editor/apagar', {method: 'POST', body: JSON.stringify({nome: '_automatico'})}); };
  }

  const zoom = d => { E.pps = clamp(E.pps + d, 15, 200); el.zoom.value = E.pps; renderLinha(); };

  function tudo() { renderLinha(); renderInsp(); renderTrans(); ir(E.t); confirmar(); }

  /* ---------------- reprodução e prévia ---------------- */
  function trechoEm(t) {
    let r = [-1, 0];
    for (let i = 0; i < E.segs.length; i++) { const a = inicio(i); if (t >= a) r = [i, a]; }
    return r;
  }

  /* mantem o segundo video (trecho que sai) pronto e no tempo durante a transicao */
  function sincTransicao(forcar) {
    if (!vidT) return;
    let alvo = -1;
    for (let i = 1; i < E.segs.length; i++) { const td = tdur(i); if (td && E.t >= inicio(i) - 0.5 && E.t < inicio(i) + td) { alvo = i; break; } }
    if (alvo < 0) { if (!vidT.paused) vidT.pause(); return; }
    const s = E.segs[alvo - 1], esperado = clamp(s.ini + (E.t - inicio(alvo - 1)) * s.vel, s.ini, Math.max(s.ini, s.fim - 0.05));
    vidT.playbackRate = s.vel;
    if (vidT.dataset.clip !== s.clip) {
      vidT.dataset.clip = s.clip; vidT.src = '/clipes/' + encodeURIComponent(s.clip);
      vidT.onloadedmetadata = () => { vidT.currentTime = esperado; if (E.tocando && E.t >= inicio(alvo) - 0.05) vidT.play().catch(() => {}); };
    } else if (forcar || Math.abs(vidT.currentTime - esperado) > 0.4) vidT.currentTime = esperado;
    if (E.tocando && E.t >= inicio(alvo) - 0.05 && vidT.paused && vidT.readyState >= 2) vidT.play().catch(() => {});
    if (!E.tocando && !vidT.paused) vidT.pause();
  }

  function ir(t) {
    E.t = clamp(t, 0, total());
    const [i, a] = trechoEm(E.t);
    E.seg = i;
    if (i < 0) { vid.removeAttribute('src'); vid.dataset.clip = ''; desenhar(); cursor(); return; }
    const s = E.segs[i], alvo = s.buraco ? 0 : s.ini + (E.t - a) * s.vel;
    if (s.buraco) { vid.pause(); vid.removeAttribute('src'); vid.dataset.clip = '';
      sincMusica(!E.tocando); sincPips(true); cursor(); desenhar(); return; }
    vid.volume = faixaEfetiva('voz') && !s.buraco ? clamp(volTrecho(s, E.t - a) / 100, 0, 1) : 0;
    sincMusica(!E.tocando);
    if (vid.dataset.clip !== s.clip) {
      vid.dataset.clip = s.clip; vid.src = '/clipes/' + encodeURIComponent(s.clip);
      vid.onloadedmetadata = () => { vid.currentTime = alvo; vid.playbackRate = s.vel; if (E.tocando) vid.play().catch(() => {}); };
    } else { vid.currentTime = alvo; vid.playbackRate = s.vel; }
    vid.onseeked = desenhar;
    sincPips(true);
    sincA3(true);
    sincTransicao(true);
    cursor();
  }

  function pipVideo(c) {
    let v = E.pips.get(c.id);
    if (!v) { v = document.createElement('video'); v.muted = true; v.preload = 'auto'; v.playsInline = true; v.onloadeddata = () => { try { desenharCamadas(); } catch (_) {} }; E.pips.set(c.id, v); }
    if (c.clip && v.dataset.clip !== c.clip) { v.dataset.clip = c.clip; v.src = '/clipes/' + encodeURIComponent(c.clip); }
    return v;
  }

  function sincPips(forcar) {
    E.camadas.forEach(c => {
      if (!faixaEfetiva(faixaCam(c)) && c.tipo === 'pip') { const v0 = E.pips.get(c.id); if (v0 && !v0.paused) v0.pause(); return; }
      if (c.tipo !== 'pip' || !c.clip) return;
      const v = pipVideo(c), ativo = E.t >= c.t0 && E.t <= c.t0 + c.dur;
      if (!ativo) { if (!v.paused) v.pause(); return; }
      const esperado = c.ini + (E.t - c.t0) * c.vel;
      v.playbackRate = c.vel; v.muted = !c.som; v.volume = clamp((c.vol ?? 100) / 100, 0, 1);
      if (forcar || Math.abs(v.currentTime - esperado) > 0.4) v.currentTime = esperado;
      if (E.tocando && v.paused) v.play().catch(() => {});
      if (!E.tocando && !v.paused) v.pause();
    });
  }

  function imagemCam(c) {  // o desenho vem do servidor (Pillow), igual ao do vídeo final
    const chave = JSON.stringify([c.tipo, c.texto, c.forma, c.tam, c.cor_texto, c.enche, c.sem, c.contorno, c.espessura, c.redondo, c.opac, c.ponta, c.foto, E.aspecto]);
    let r = E.imgs.get(chave);
    if (!r) {
      if (c.tipo === 'foto' && !c.foto) return null;
      if (E.imgs.size > 300) E.imgs.clear();
      r = {img: new Image(), ok: false}; E.imgs.set(chave, r);
      api('/api/editor/camada', {method: 'POST', body: JSON.stringify({camada: payloadCam(c), aspecto: E.aspecto})}).then(j => { if (j.url) { r.img.onload = () => { r.ok = true; }; r.img.src = j.url; } });
    }
    return r.ok ? r.img : null;
  }

  function desenharCamadas() {
    const cw = el.cv.width, ch = el.cv.height, [We, He] = TAM[E.aspecto], k = cw / We, s = Math.min(We, He) / 1080;
    [...E.camadas].sort((a, b) => ({v2: 0, v3: 1, camadas: 2}[faixaCam(a)] - {v2: 0, v3: 1, camadas: 2}[faixaCam(b)])).forEach(c => {
      if (!faixaEfetiva(faixaCam(c))) return;
      if (E.t < c.t0 || E.t > c.t0 + c.dur) return;
      const u = E.t - c.t0, pip = c.tipo === 'pip';
      let a = c.entrada === 'fade' || (pip && c.entrada === 'pop') ? Math.min(1, u / 0.25) : 1;
      const esc = c.entrada === 'pop' && !pip ? Math.min(1, u / 0.25) : 1;
      if (c.saida === 'fade') a *= clamp((c.dur - u) / 0.25, 0, 1);
      const temKf = c.kf && c.kf.length;
      const [fx, fy] = temKf ? [kfInterp(c.kf, u, 'x', c.x) / 100, kfInterp(c.kf, u, 'y', c.y) / 100]
        : c.pos === 'personalizado' ? [c.x / 100, c.y / 100] : REL[c.pos];
      const cx = fx * cw, cy = fy * ch;
      const opKf = temKf ? kfInterp(c.kf, u, 'opac', c.opac) / 100 : null;
      ctx.save();
      if (pip) {
        const v = pipVideo(c); if (v.readyState < 2 || !v.videoWidth) { ctx.restore(); return; }
        const pw = c.tam * s * k, ph = pw * v.videoHeight / v.videoWidth, e = c.espessura * s * k, r = c.redondo * s * k;
        ctx.globalAlpha = a * (opKf !== null ? opKf : c.opac / 100);
        if (e > 0) { ctx.beginPath(); ctx.roundRect(cx - pw / 2 - e, cy - ph / 2 - e, pw + 2 * e, ph + 2 * e, r + e); ctx.fillStyle = c.contorno; ctx.fill(); }
        ctx.beginPath(); ctx.roundRect(cx - pw / 2, cy - ph / 2, pw, ph, r); ctx.clip();
        ctx.drawImage(v, cx - pw / 2, cy - ph / 2, pw, ph);
      } else {
        const img = imagemCam(c); if (!img) { ctx.restore(); return; }
        const w = img.naturalWidth * k * esc, h = img.naturalHeight * k * esc;
        ctx.globalAlpha = a * (opKf !== null ? opKf : 1); ctx.drawImage(img, cx - w / 2, cy - h / 2, w, h);
      }
      ctx.restore();
    });
  }

  function payloadCam(c) {
    const {_lane, ...resto} = c;
    // com keyframe, a opacidade vai no kf (o desenho base fica 100%)
    return {...resto, enche: c.sem ? '' : c.enche, opac: (c.kf && c.kf.length) ? 100 : c.opac};
  }

  function alternar() {
    if (!E.segs.length) return aviso('Adicione um clipe primeiro.', true);
    E.tocando = !E.tocando;
    el.play.textContent = E.tocando ? '⏸ Pausar' : '▶ Tocar';
    if (E.tocando) { if (E.t >= total() - 0.05) E.t = 0; E.relogio = performance.now(); ir(E.t); vid.play().catch(() => {}); if (E.musica) sincMusica(true); }
    else { vid.pause(); if (E.audio) E.audio.pause(); pausarA3(); }
  }


  let _ultimoDesenho = '', _ultimaConferencia = 0;
  function desenharSeMudou(agora) { /* previa-tocando-leve */
    if (!E.tocando && agora && agora - _ultimaConferencia < 100) return;
    _ultimaConferencia = agora || 0;
    const seg = E.segs[E.seg] || {};
    const j = juncaoEm(E.t);
    const assinatura = [E.tocando ? Math.round(E.t * 20) : E.t, E.seg, E.aspecto, E.modo,
      j ? j.i + ':' + Math.round(j.p * 20) + ':' + (vidT ? vidT.readyState : 0) : '',
      seg.brilho, seg.contraste, seg.sat, seg.blur, seg.nitidez, seg.contraluz, seg.pb, seg.sepia, seg.vinheta, seg.efeito,
      seg.negativo, seg.verde, seg.magenta, seg.rose, seg.vermelho, seg.pixel,
      E.camadas.length, E.legendas.length, E.guias, E.estiloLeg.pos, E.estiloLeg.dy,
      E.camadas.map(c => [c.pos, c.x, c.y].join(',')).join(';'),
      vid.readyState, vid.currentTime.toFixed(2),
      E.ajustesFaixa.map(a => [a.t0, a.dur, a.brilho, a.contraste, a.sat, a.blur, a.pb, a.sepia, a.vinheta,
        a.nitidez, a.contraluz, a.negativo, a.verde, a.magenta, a.rose, a.vermelho, a.pixel].join(',')).join(';'),
      Object.values(E.faixas).join(','), Object.values(E.solo).join(','),
      E.camadas.map(c => c.kf ? c.kf.map(p => [p.t, p.x, p.y, p.opac].join(',')).join(';') : '').join('|')].join('|');
    if (assinatura === _ultimoDesenho) return;
    _ultimoDesenho = assinatura;
    desenhar();
  }

  function laco(agora) {
    if (E.tocando) {
      E.t += (agora - (E.relogio || agora)) / 1000; E.relogio = agora;
      if (E.entrada !== null && E.saida !== null && E.saida > E.entrada && E.t >= E.saida) ir(E.entrada);
      else if (E.t >= total()) { E.t = total(); alternar(); }
      else {
        const [i, a] = trechoEm(E.t);
        if (i !== E.seg) ir(E.t);
        else { const s = E.segs[i];
          if (!s.buraco) { const esperado = s.ini + (E.t - inicio(i)) * s.vel;
            if (Math.abs(vid.currentTime - esperado) > 0.4) vid.currentTime = esperado;
            vid.volume = faixaEfetiva('voz') ? clamp(volTrecho(s, E.t - a) / 100, 0, 1) : 0; } }
      }
      sincPips(false);
      sincA3(false);
      sincTransicao(false);
      sincMusica(false);
      cursor();
      const vis = el.linha; if (E.t * E.pps > vis.scrollLeft + vis.clientWidth - 40) vis.scrollLeft = E.t * E.pps - 40;
    }
    desenharSeMudou(agora);
    requestAnimationFrame(laco);
  }

  function desenhar() {
    if (!ctx) return;
    const W = el.cv.width, H = el.cv.height;
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    if (faixaEfetiva('video') && vid.readyState >= 2 && vid.videoWidth
        && !(E.segs[E.seg] && E.segs[E.seg].buraco)) desenharVideo(W, H);
    desenharCamadas();
    if (faixaEfetiva('legenda')) desenharLegendas();
    if (E.guias) desenharGuiasSeguras(W, H);
  }

  function desenharGuiasSeguras(W, H) {  // onde Shopee/Instagram tampam a tela
    ctx.save();
    ctx.font = `600 ${Math.max(11, W * 0.032)}px sans-serif`;
    const zona = (x, y, w, h, rotulo) => {
      ctx.fillStyle = 'rgba(220,38,38,.28)'; ctx.fillRect(x, y, w, h);
      ctx.fillStyle = 'rgba(255,255,255,.92)';
      ctx.fillText(rotulo, x + 6, y + Math.max(14, W * 0.04));
    };
    zona(0, 0, W, H * 0.12, 'topo do app');
    zona(W * 0.86, H * 0.40, W * 0.14, H * 0.48, 'botões');
    zona(0, H * 0.78, W, H * 0.22, 'nome, descrição e botão do produto');
    ctx.setLineDash([7, 6]); ctx.lineWidth = 2;
    ctx.strokeStyle = 'rgba(52,211,153,.95)';
    ctx.strokeRect(W * 0.06, H * 0.12, W * 0.80, H * 0.66);
    ctx.fillStyle = 'rgba(52,211,153,.95)';
    ctx.fillText('área segura', W * 0.06 + 6, H * 0.12 + Math.max(14, W * 0.04));
    ctx.restore();
  }

  /* previa aproximada por familia (o export e a referencia) */
  function pintarTransicao(sai, entra, j, W, H) {
    const p = j.p, t = entra.trans || 'corte';
    const tempoEntra = clamp(E.t - inicio(j.i), 0, dur(entra));
    const tempoSai = clamp(E.t - inicio(j.i - 1), 0, dur(sai));
    const desenhaEntra = op => pintarVideo(vid, entra, tempoEntra, W, H, op || {});
    const desenhaSai = op => pintarVideo(vidT, sai, tempoSai, W, H, op || {});
    const recorte = fn => { ctx.save(); ctx.beginPath(); fn(); ctx.clip(); desenhaEntra(); ctx.restore(); };
    const dir = {left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1]};
    const sufixoDir = nome => { for (const d of ['left', 'right', 'up', 'down']) if (nome.endsWith(d)) return dir[d]; return null; };
    if (t === 'zoom') { desenhaSai(); desenhaEntra({alfa: p, escala: 1.15 - 0.15 * p}); return; }
    if (t === 'desfocar') { desenhaSai(); desenhaEntra({alfa: p, borrao: (1 - p) * 10}); return; }
    if (t === 'pixelize') { desenhaSai(); desenhaEntra({alfa: p, borrao: Math.sin(p * Math.PI) * 12}); return; }
    if (t === 'deslizar' || /^(slide|smooth|cover)/.test(t)) {
      const d = t === 'deslizar' ? dir.left : sufixoDir(t);
      desenhaSai(); desenhaEntra({dx: -d[0] * (1 - p) * W, dy: -d[1] * (1 - p) * H}); return;
    }
    if (/^(reveal|hlwind|hrwind|vuwind|vdwind)/.test(t)) {
      const d = t.endsWith('wind') ? (t[1] === 'l' ? dir.left : t[1] === 'r' ? dir.right : t[1] === 'u' ? dir.up : dir.down) : sufixoDir(t);
      desenhaEntra(); desenhaSai({dx: d[0] * p * W, dy: d[1] * p * H}); return;
    }
    if (/^wipe(left|right|up|down)$/.test(t)) {
      desenhaSai();
      recorte(() => { if (t === 'wipeleft') ctx.rect(0, 0, p * W, H);
        else if (t === 'wiperight') ctx.rect((1 - p) * W, 0, p * W, H);
        else if (t === 'wipeup') ctx.rect(0, 0, W, p * H);
        else ctx.rect(0, (1 - p) * H, W, p * H); });
      return;
    }
    if (/^(wipe|diag)(tl|tr|bl|br)$/.test(t)) {
      desenhaSai();
      const x = t.endsWith('l') ? 0 : (1 - p) * W, y = t.includes('t', 4) ? 0 : (1 - p) * H;
      recorte(() => ctx.rect(x, y, p * W, p * H)); return;
    }
    if (/^(circleopen|circlecrop|radial)$/.test(t)) {
      desenhaSai();
      recorte(() => ctx.arc(W / 2, H / 2, Math.max(1, p * Math.hypot(W, H) / 2), 0, Math.PI * 2));
      return;
    }
    if (t === 'circleclose') {
      desenhaEntra();
      ctx.save(); ctx.beginPath();
      ctx.arc(W / 2, H / 2, Math.max(1, (1 - p) * Math.hypot(W, H) / 2), 0, Math.PI * 2);
      ctx.clip(); desenhaSai(); ctx.restore(); return;
    }
    if (/^(rectcrop|vertopen|horzopen)$/.test(t)) {
      desenhaSai();
      recorte(() => { if (t === 'vertopen') ctx.rect(W * (1 - p) / 2, 0, p * W, H);
        else if (t === 'horzopen') ctx.rect(0, H * (1 - p) / 2, W, p * H);
        else ctx.rect(W * (1 - p) / 2, H * (1 - p) / 2, p * W, p * H); });
      return;
    }
    if (/^(vertclose|horzclose|squeezeh|squeezev)$/.test(t)) {
      desenhaEntra();
      ctx.save(); ctx.beginPath();
      if (t === 'vertclose' || t === 'squeezeh') ctx.rect(W * p / 2, 0, (1 - p) * W, H);
      else ctx.rect(0, H * p / 2, W, (1 - p) * H);
      ctx.clip(); desenhaSai(); ctx.restore(); return;
    }
    if (/slice$/.test(t)) {
      desenhaSai();
      const vertical = t[0] === 'v', n = 8;
      recorte(() => { for (let k = 0; k < n; k++) {
        const q = clamp(p * 1.4 - k * 0.05, 0, 1);
        if (vertical) { const x = k * W / n; ctx.rect(x, t === 'vuslice' ? (1 - q) * H : 0, W / n, q * H); }
        else { const y = k * H / n; ctx.rect(t === 'hlslice' ? (1 - q) * W : 0, y, q * W, H / n); }
      } });
      return;
    }
    /* dissolver e familia: entra por cima com alfa */
    desenhaSai(); desenhaEntra({alfa: p});
  }

  function desenharVideo(W, H) {
    const j = juncaoEm(E.t);
    if (j && vidT && vidT.readyState >= 2 && vidT.videoWidth) {
      // previa aproximada da transicao: trecho que sai embaixo, o que entra por cima
      const sai = E.segs[j.i - 1], entra = E.segs[j.i];
      pintarTransicao(sai, entra, j, W, H);
      return;
    }
    const s = E.segs[E.seg] || FX0;
    pintarVideo(vid, s, E.seg >= 0 ? clamp(E.t - inicio(E.seg), 0, dur(s)) : 0, W, H, {});
  }

  function pintarVideo(video, s0, u, W, H, op) {
    const s = s0 && s0.clip ? fxMesclado(s0, E.t) : s0;
    const [We, He] = TAM[E.aspecto];
    const vw = video.videoWidth, vh = video.videoHeight, cobrir = Math.max(W / vw, H / vh), conter = Math.min(W / vw, H / vh);
    let f = filtroCanvas(s, (W / We) * Math.min(We, He) / 1080);
    if (op.borrao) f += ` blur(${op.borrao.toFixed(1)}px)`;
    const D = s.clip ? dur(s) : 1;
    const z = (s.efeito === 'zoomin' ? 1 + 0.15 * u / D : s.efeito === 'zoomout' ? 1.15 - 0.15 * u / D : 1) * (op.escala || 1);
    ctx.save();
    ctx.globalAlpha = op.alfa === undefined ? 1 : clamp(op.alfa, 0, 1);
    ctx.translate(W / 2 + (op.dx || 0), H / 2 + (op.dy || 0)); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2);
    const pinta = k => ctx.drawImage(video, (W - vw * k) / 2, (H - vh * k) / 2, vw * k, vh * k);
    ctx.filter = f; pinta(E.modo === 'cobrir' ? cobrir : conter);
    ctx.filter = 'none'; ctx.restore();
    if (op.alfa === undefined || op.alfa >= 1) {
      // sem placa: a cor entra como veu (aproximado); na placa e no export
      // valem os ganhos exatos de ganhosCor93/_visual
      for (const [k, cor] of [['verde', '0,200,83'], ['magenta', '255,0,255'],
                              ['rose', '255,143,171'], ['vermelho', '255,32,32']]) {
        if (!s[k]) continue;
        ctx.save(); ctx.globalCompositeOperation = 'overlay';
        ctx.fillStyle = `rgba(${cor},${(0.55 * clamp(s[k], 0, 1)).toFixed(3)})`;
        ctx.fillRect(0, 0, W, H); ctx.restore();
      }
      if (s.pixel > 0) {  // pixelado: encolhe o quadro e amplia sem suavizar
        const bloco = Math.max(2, s.pixel * Math.min(W, H) / 1080);
        const sw = Math.max(2, Math.round(W / bloco)), sh = Math.max(2, Math.round(H / bloco));
        const fora = pintarVideo._pixel || (pintarVideo._pixel = document.createElement('canvas'));
        fora.width = sw; fora.height = sh;
        fora.getContext('2d').drawImage(el.cv, 0, 0, W, H, 0, 0, sw, sh);
        ctx.save(); ctx.imageSmoothingEnabled = false;
        ctx.drawImage(fora, 0, 0, sw, sh, 0, 0, W, H); ctx.restore();
      }
    }
    if (s.vinheta && (op.alfa === undefined || op.alfa >= 1)) {
      const g = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.3, W / 2, H / 2, Math.max(W, H) * 0.75);
      g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.6)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    }
    if (s.efeito === 'fade' && D >= 1 && (op.alfa === undefined || op.alfa >= 1)) {
      const a = u < 0.4 ? 1 - u / 0.4 : D - u < 0.4 ? 1 - (D - u) / 0.4 : 0;
      if (a > 0) { ctx.fillStyle = `rgba(0,0,0,${a})`; ctx.fillRect(0, 0, W, H); }
    }
  }

  /* ---------------- exportar ---------------- */
  async function exportar() {
    if (!E.segs.length) return aviso('A linha do tempo está vazia.', true);
    const r = await api('/api/editor/exportar', {method: 'POST', body: JSON.stringify(payloadAudio())});
    aviso(r.erro ? 'Erro: ' + r.erro : 'Vídeo sendo preparado para compartilhar! Acompanhe em Tarefas, lá em cima.', !!r.erro);
  }

  document.addEventListener('keydown', e => {
    if (!det.open || !el.cv) return;
    const ctrl = e.ctrlKey || e.metaKey, k = e.key.toLowerCase();
    if (ctrl && k === 's') { e.preventDefault(); return salvarProjeto(); }
    if (/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;  // digitando: as teclas são do campo
    if (ctrl && k === 'z') { e.preventDefault(); return e.shiftKey ? refazer() : desfazer(); }
    if (ctrl && k === 'y') { e.preventDefault(); return refazer(); }
    if (ctrl && k === 'd') { e.preventDefault(); return acao('duplicar'); }
    if (ctrl || e.altKey) return;
    const passo = e.shiftKey ? 1 : 0.1;
    if (e.code === 'Space' || ['s', 'l', 't', 'm', 'i', 'o', '+', '=', '-', '_', '?', 'escape', 'delete', 'backspace', 'arrowleft', 'arrowright', 'home', 'end'].includes(k)) e.preventDefault();  // a tecla é do atalho, não do campo que ganhar o foco
    if (e.code === 'Space') { e.preventDefault(); alternar(); }
    else if (k === 's') acao('dividir');
    else if (k === 'delete' || k === 'backspace') { e.preventDefault(); acao(e.shiftKey ? 'lift' : 'remover'); }
    else if (k === 'arrowleft') { e.preventDefault(); ir(E.t - passo); }
    else if (k === 'arrowright') { e.preventDefault(); ir(E.t + passo); }
    else if (k === 'home') { e.preventDefault(); ir(0); }
    else if (k === 'end') { e.preventDefault(); ir(total()); }
    else if (k === 'm') addMarcador();
    else if (k === 'i') marcarInOut('entrada');
    else if (k === 'o') marcarInOut('saida');
    else if (k === 'l') raiz.querySelector('[data-leg=nova]').click();
    else if (k === 't') novaCamada('texto');
    else if (k === '+' || k === '=') zoom(10);
    else if (k === '-' || k === '_') zoom(-10);
    else if (k === 'escape') { fecharMenuJuncao(); fecharMenuLinha(); fecharAudio(); E.sel = -1; E.selCam = -1; E.selLeg = -1; E.selMus = false; E.selAj = -1; E.selGrupo = []; renderInsp(); renderLinha(); }
    else if (k === '?') document.getElementById('ed-atalhos').open = true;
  });

  /* Ponte unica: Elementos do Acabamento sao as Camadas daqui (um motor so).
     O Exportar do Acabamento monta a linha do tempo e exporta por este caminho,
     com os presets de qualidade do Editor (WhatsApp/Instagram/Telegram). */
  async function prepararAcabamento(cfg, exportarDepois) {
    const clipes = (cfg.clipes || []).filter(Boolean);
    if (!clipes.length) { aviso('Marque pelo menos um vídeo, na ordem da história.', true); return false; }
    const seg = clamp(parseFloat(cfg.seg) || 3.5, 1, 8);
    const segs = [];
    for (const clip of clipes) {
      const m = await infoClip(clip);
      if (!m) { aviso('Não consegui ler esse vídeo: ' + clip, true); return false; }
      segs.push({clip, ini: 0, fim: Math.min(seg, m.dur), vel: 1, trans: 'corte', trans_dur: 0.5, ...FX0});
    }
    E.segs = segs; E.sel = 0; E.selLeg = -1; E.aspecto = '9:16'; E.modo = 'borrar';
    if (el.asp) el.asp.value = '9:16';
    if (el.modo) el.modo.value = 'borrar';
    const tot = total();
    // camadas do acabamento anterior saem; as camadas do Rafael ficam (lista unica)
    E.camadas = E.camadas.filter(c => c.origem !== 'acabamento');
    const nova = (tipo, extra) => ({id: ++E.n, tipo, origem: 'acabamento', entrada: 'fade', saida: 'fade',
      opac: 100, x: 50, y: 50, sem: false, ...PADRAO_CAM[tipo], ...extra});
    if (cfg.gancho) E.camadas.push(nova('texto', {texto: cfg.gancho, t0: 0, dur: Math.min(2.2, tot), tam: 70, pos: 'topo'}));
    if (cfg.circulo) {
      const est = cfg.estilo || {};
      E.camadas.push(nova('foto', {foto: cfg.circulo, t0: clamp(parseFloat(cfg.inicio) || 0, 0, Math.max(0, tot - 0.3)),
        dur: clamp(parseFloat(cfg.duracao) || 1.5, 0.3, tot), tam: 380, pos: 'personalizado', x: 21, y: 23, entrada: 'pop',
        redondo: est.forma === 'circulo' ? 190 : est.forma === 'quadrado' ? 0 : (parseFloat(est.redondo) || 32),
        contorno: est.borda_cor || '#ffffff', espessura: parseFloat(est.borda) || 8}));
    }
    if (cfg.faixa) E.camadas.push(nova('texto', {texto: cfg.faixa, t0: Math.max(0, tot - 3), dur: Math.min(3, tot), tam: 64, cor_texto: '#ff9800', pos: 'base'}));
    if (cfg.tamanhos) E.camadas.push(nova('texto', {texto: cfg.tamanhos, t0: Math.max(0, tot - 3), dur: Math.min(3, tot), tam: 56, pos: 'personalizado', x: 82, y: 50}));
    if (cfg.musica !== undefined) {
      E.musica = cfg.musica || ''; E.musIni = 0; E.musFim = null; E.musPecas = null; E.selMus = false; E.selPeca = 0;
      if (el.mus) { if (E.musica && ![...el.mus.options].some(o => o.value === E.musica)) el.mus.add(new Option(E.musica, E.musica)); el.mus.value = E.musica; }
    }
    tamanhoTela(); tudo();
    if (exportarDepois) await exportar();
    return true;
  }
  async function importado(nome, tipo, destino) {
    if (tipo === 'foto') {
      await fotosAtualizadas();
      aviso('Foto entrou na pasta de fotos: ' + nome);
      return;
    }
    if (tipo === 'audio') {
      const l = await api('/api/musicas');
      el.mus.innerHTML = '<option value="">Sem áudio</option>' + (Array.isArray(l) ? l : []).map(n => `<option value="${esc(n)}">${esc(n)}</option>`).join('');
      el.mus.value = nome; el.mus.onchange();
      aviso('Áudio entrou no editor: ' + nome);
      const gav = el['audio-det'];
      if (gav && gav.classList.contains('aberto')) renderAudio();
      return;
    }
    await carregarClipes();
    if (destino === 'editor') { await adicionar(nome); aviso('Vídeo entrou na linha do tempo: ' + nome); }
    else aviso('Vídeo entrou na biblioteca: ' + nome);
  }
  /* ---------------- lote 80: Produto (link, modelo 10s, legenda pronta)
     + musicas seguras na gaveta Audio. Gaveta larga 760px, mesmo padrao
     de Midia/Audio/Ferramentas; grupos numerados, nada duplicado. */
  if (!E.produto) E.produto = {nome: '', preco: '', beneficio: '', link: '',
    ia: false, publi: true, avaliacao: true, cor: true};
  const prodCss = document.createElement('style');
  prodCss.textContent = `
  body #ed-produto-det{position:fixed;left:50%;top:50%;right:auto;z-index:62;transform:translate(-50%,calc(-50% - 10px));opacity:0;pointer-events:none;transition:opacity .22s ease;box-sizing:border-box;width:min(760px,92vw);max-width:calc(100vw - 24px);max-height:min(84vh,calc(100vh - 24px));overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;border-radius:26px;padding:24px;background:#12121b;border:1px solid rgba(139,92,246,.5);box-shadow:0 34px 90px rgba(0,0,0,.65);color:#fff}
  body #ed-produto-det.aberto{transform:translate(-50%,-50%);opacity:1;pointer-events:auto}
  #ed-produto-det h4{margin:18px 0 4px;font-size:16px}
  #ed-produto-det small{display:block;font-size:13.5px;color:var(--mute,#9a98ad);margin:2px 0 8px}
  #ed-produto-det .row{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;align-items:end;margin:10px 0}
  #ed-produto-det .row2{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:10px 0}
  #ed-produto-det input[type=text],#ed-produto-det input[type=url],#ed-produto-det select,#ed-produto-det textarea{width:100%;box-sizing:border-box}
  #ed-produto-det button.sec{padding:12px 20px;font-size:15px;line-height:1.25;border-radius:14px}
  #ed-produto-det .prod-grade{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:10px;margin:10px 0}
  #ed-produto-det .prod-foto{border:2px solid var(--line,#2a2838);border-radius:14px;padding:6px;cursor:pointer;text-align:center;font-size:12.5px}
  #ed-produto-det .prod-foto img{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:10px;display:block}
  #ed-produto-det .prod-foto.sel{border-color:#34d399}
  #ed-produto-det .prod-foto input{width:20px;height:20px;margin:6px 0 2px}
  #ed-produto-det .prod-slot{display:grid;gap:6px}
  #ed-produto-det .prod-slot img{width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:12px;background:#000}
  #ed-produto-det .prod-status{font-size:14.5px;margin:8px 0;white-space:pre-wrap}
  #ed-produto-det label.chk{display:flex;gap:9px;align-items:flex-start;cursor:pointer;font-size:14.5px}
  #ed-produto-det label.chk input{width:20px;height:20px;flex:0 0 auto;margin-top:1px}
  #ed-produto-det label.chk span{flex:1 1 auto}
  #ed-produto-det .prod-solta{border:2px dashed rgba(139,92,246,.65);border-radius:16px;padding:18px;text-align:center;cursor:pointer;outline:none}
  #ed-produto-det .prod-solta:focus,#ed-produto-det .prod-solta.sobre{border-color:#34d399;background:rgba(52,211,153,.10)}
  #ed-produto-det .prod-solta b{font-size:16px}
  #ed-produto-det a.prod-coletor{display:inline-block;padding:12px 20px;border-radius:14px;background:#6d28d9;color:#fff;text-decoration:none;font-size:15px;cursor:grab}
  #ed-produto-det .prod-passos{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:12px 0}
  #ed-produto-det .prod-passo{border:2px solid var(--line,#2a2838);border-radius:16px;padding:12px 14px;font-size:14.5px;color:var(--mute,#9a98ad)}
  #ed-produto-det .prod-passo b{display:flex;align-items:center;gap:9px;color:#fff;font-size:15px;margin-bottom:4px}
  #ed-produto-det .prod-passo .num{display:inline-flex;align-items:center;justify-content:center;width:28px;height:28px;border-radius:50%;background:#2a2838;color:#fff;flex:0 0 auto}
  #ed-produto-det .prod-passo.ativo{border-color:#8b5cf6;background:rgba(139,92,246,.13);color:#fff}
  #ed-produto-det .prod-passo.ativo .num{background:#6d28d9}
  #ed-produto-det .prod-passo.feito{border-color:#34d399;color:#fff}
  #ed-produto-det .prod-passo.feito .num{background:#059669}
  #ed-produto-det .prod-heroi{border:2px solid rgba(139,92,246,.65);background:linear-gradient(160deg,rgba(139,92,246,.16),rgba(139,92,246,.04));border-radius:22px;padding:20px;margin:8px 0 14px}
  #ed-produto-det .prod-titulo-grande{font-size:30px;line-height:1.15;margin:0 0 6px}
  #ed-produto-det .prod-sub{font-size:16px;line-height:1.45;color:var(--mute,#b8b5cc);margin:0 0 14px}
  #ed-produto-det #prod-link{font-size:17px;padding:16px 18px;border-radius:16px;min-height:56px}
  #ed-produto-det .prod-abrir-grande,#ed-produto-det .prod-usar-grande{width:100%;min-height:62px;padding:18px 22px;font-size:20px;border-radius:18px;margin-top:12px}
  #ed-produto-det .prod-passos{grid-template-columns:repeat(auto-fit,minmax(190px,1fr));align-items:start}
  #ed-produto-det .prod-passo{padding:14px 16px;font-size:15px;line-height:1.45}
  #ed-produto-det .prod-passo b{font-size:16.5px}
  #ed-produto-det .prod-passo .num{width:36px;height:36px;font-size:17px}
  #ed-produto-det #prod-link-status{font-size:16.5px;line-height:1.45}
  #ed-produto-det .prod-barra-desenho{margin-top:10px;border:1px solid rgba(255,255,255,.14);border-radius:12px;overflow:hidden;text-align:left}
  #ed-produto-det .prod-barra-topo{display:flex;gap:6px;align-items:center;background:#26243a;padding:7px 9px}
  #ed-produto-det .prod-barra-ponto{width:9px;height:9px;border-radius:50%;background:#4b4870;flex:0 0 auto}
  #ed-produto-det .prod-barra-endereco{flex:1;background:#171625;border-radius:999px;padding:4px 10px;font-size:11.5px;color:#bdb9d6;white-space:nowrap;overflow:hidden}
  #ed-produto-det .prod-barra-favoritos{display:flex;gap:8px;align-items:center;background:#1d1b2e;padding:8px 9px}
  #ed-produto-det .prod-barra-btn-roxo{background:#6d28d9;color:#fff;border-radius:999px;padding:6px 13px;font-weight:700;font-size:13.5px;white-space:nowrap}
  #ed-produto-det .prod-barra-aponta{background:#171625;padding:6px 12px;font-size:13px;color:#d8d4f2}
  #ed-produto-det .prod-barra-seta{color:#c4b5fd;font-size:20px;font-weight:800;line-height:1;vertical-align:-3px;margin-right:6px}
  #ed-produto-det details.prod-recolhido{border:1px solid var(--line,#2a2838);border-radius:16px;padding:4px 16px 14px;margin:12px 0}
  #ed-produto-det details.prod-recolhido>summary{cursor:pointer;padding:12px 2px;font-size:16px;font-weight:700}
  #ed-produto-det details.prod-instalar{margin:12px 0 2px}
  #ed-produto-det details.prod-instalar>summary{cursor:pointer;padding:8px 2px;font-size:14.5px;font-weight:600;color:#c4b5fd}
  #ed-produto-det details.prod-instalar.alerta{border:2px solid #f59e0b;background:rgba(245,158,11,.12);border-radius:16px;padding:6px 16px 14px}
  #ed-produto-det .prod-coletor-alerta{font-size:16.5px;line-height:1.5}
  #ed-seguras .seg-lista{display:grid;gap:8px;margin:8px 0}
  #ed-seguras .seg-item{display:flex;flex-wrap:wrap;gap:8px;align-items:center;border:1px solid var(--line,#2a2838);border-radius:14px;padding:10px 12px}
  #ed-seguras .seg-item b{flex:1 1 180px;font-size:15px}
  #ed-seguras .seg-item small{flex:1 1 100%;margin:0}
  #ed-seguras .seg-item.sel{border-color:#2dd4bf;background:rgba(20,184,166,.16)}
  @media(max-width:640px){body #ed-produto-det{width:92vw;padding:18px}}`;
  document.head.appendChild(prodCss);

  let prodImportadas = [], prodConfirmar = false;
  let segPreview = null;

  async function fotosAtualizadas() {
    const [a, b] = await Promise.all([api('/api/circulos'), api('/api/fotos')]);
    E.fotos = [...new Set([...(Array.isArray(a) ? a : []),
                           ...(Array.isArray(b) ? b : [])])];
    return E.fotos;
  }

  function gavetaProduto() {
    let g = document.getElementById('ed-produto-det');
    if (g) return g;
    g = document.createElement('div');
    g.id = 'ed-produto-det';
    g.setAttribute('role', 'dialog');
    g.setAttribute('aria-label', 'Produto');
    document.body.appendChild(g);
    g.addEventListener('click', cliqueProduto);
    g.addEventListener('change', mudaProduto);
    g.addEventListener('input', mudaProduto);
    g.addEventListener('paste', colarProduto);
    g.addEventListener('dragover', e => {
      const z = e.target.closest && e.target.closest('#prod-solta');
      if (z) { e.preventDefault(); z.classList.add('sobre'); }
    });
    g.addEventListener('dragleave', e => {
      const z = e.target.closest && e.target.closest('#prod-solta');
      if (z) z.classList.remove('sobre');
    });
    g.addEventListener('drop', soltarProduto);
    return g;
  }

  async function abrirProduto(secao) {
    const g = gavetaProduto();
    await fotosAtualizadas();
    const p = E.produto;
    const opcoesFoto = sel => '<option value="">— escolha a foto —</option>' +
      E.fotos.map(f => `<option value="${esc(f)}"${f === sel ? ' selected' : ''}>${esc(f)}</option>`).join('');
    const slots = [0, 1, 2, 3].map(i => {
      const sel = prodImportadas[i] || E.fotos[i] || '';
      return `<div class="prod-slot"><label class="field">Foto ${i + 1}<select data-prod-slot="${i}">${opcoesFoto(sel)}</select></label>
        <img data-prod-thumb="${i}" src="${sel ? '/fotos/' + encodeURIComponent(sel) : ''}" alt=""></div>`;
    }).join('');
    const desenhoBarra = `
      <div class="prod-barra-desenho" aria-hidden="true">
        <div class="prod-barra-topo"><span class="prod-barra-ponto"></span><span class="prod-barra-ponto"></span><span class="prod-barra-ponto"></span><span class="prod-barra-endereco">anúncio do produto</span></div>
        <div class="prod-barra-favoritos"><span class="prod-barra-btn-roxo">⬇ Coletar fotos</span></div>
        <div class="prod-barra-aponta"><span class="prod-barra-seta">↑</span>é este botão roxo, na barra do navegador</div>
      </div>`;
    g.innerHTML = `
      <div class="gaveta-cabecalho"><h3>Produto</h3>
        <button type="button" class="sec gaveta-x" data-prod="fechar" title="Fechar" aria-label="Fechar">✕</button></div>
      <div class="prod-heroi" id="prod-sec-link">
        <h3 class="prod-titulo-grande">Coletar fotos do anúncio</h3>
        <p class="prod-sub">Você abre o anúncio, clica no botão roxo lá em cima e as fotos aparecem aqui para confirmar. Quem abre e clica é você — o Painel não entra na loja nem tenta passar por verificação.</p>
        <div class="row"><label class="field" style="grid-column:1/-1">Link do anúncio
          <input type="url" id="prod-link" placeholder="Cole aqui o link do anúncio" value="${esc(p.link || '')}"></label></div>
        <button type="button" class="prod-abrir-grande" data-prod="abrir-anuncio">Abrir anúncio e coletar</button>
        <div class="prod-passos" id="prod-passos" aria-label="Passo a passo da coleta">
          <div class="prod-passo ativo" data-passo="1"><b><span class="num">1</span>Cole o link e abra o anúncio</b>Cole o link aqui em cima e toque no botão grande.</div>
          <div class="prod-passo" data-passo="2"><b><span class="num">2</span>Clique no botão roxo lá em cima</b>Na barra do navegador, clique em <b>⬇ Coletar fotos</b>${desenhoBarra}</div>
          <div class="prod-passo" data-passo="3"><b><span class="num">3</span>Confirme as fotos aqui</b>A prévia aparece sozinha aqui embaixo. Desmarque o que não for do produto.</div>
        </div>
        <div class="prod-status" id="prod-link-status"></div>
        <div id="prod-coletor-resultado"></div>
        <details class="prod-instalar" id="prod-instalar">
          <summary>Botão roxo ainda não está na barra? Toque aqui para instalar</summary>
          ${desenhoBarra}
          <p class="prod-sub" style="margin:12px 0 4px">Mostre a barra do navegador com <b>Ctrl+Shift+B</b>. Depois <b>arraste o botão roxo aqui de baixo para a barra</b>, como mostra o desenho. É uma vez só.</p>
          <div class="row2"><a class="prod-coletor" id="prod-coletor-btn" href="#" draggable="true"
              title="Arraste para a barra do navegador">⬇ Coletar fotos</a>
            <span id="prod-coletor-estado"><small style="margin:0">preparando o botão…</small></span></div>
        </details>
      </div>

      <details class="prod-recolhido" id="prod-outros">
      <summary>Outros jeitos de trazer fotos</summary>
      <h4>Colar links das fotos</h4>
      <small>Se o botão roxo não funcionar num site: abra o anúncio, clique com o botão direito em cada foto, escolha <b>Copiar endereço da imagem</b> e cole aqui, <b>um link por linha</b>, na ordem que você quer no vídeo. As fotos chegam tratadas e o original fica guardado.</small>
      <div class="row"><label class="field" style="grid-column:1/-1">Links diretos das fotos (um por linha)
        <textarea id="prod-links-diretos" rows="4" placeholder="https://…/foto1.jpg&#10;https://…/foto2.jpg"></textarea></label></div>
      <div class="row">
        <label class="field">Nome das fotos<input type="text" id="prod-direto-base" maxlength="48" value="produto"></label>
        <label class="chk"><input type="checkbox" id="prod-direto-recortar" checked> Recortar setinha/borda quando der para detectar</label>
        <label class="chk"><input type="checkbox" id="prod-direto-melhorar"> Melhorar a foto ao trazer (mais nitidez; desligado por padrão)</label>
        <label class="chk"><input type="checkbox" id="prod-direto-ampliar" disabled> Ampliar 2x junto</label>
      </div>
      <div class="row2"><button type="button" data-prod="buscar-diretos">Buscar estas fotos</button></div>
      <div class="prod-status" id="prod-direto-status"></div>
      <div id="prod-direto-resultado"></div>
      <h4>Foto do computador</h4>
      <small>Escolha uma foto que já está no computador — captura de tela também serve. Ela chega tratada e o original fica guardado.</small>
      <div class="row2">
        <label class="chk"><input type="checkbox" id="prod-arq-melhorar"> Melhorar a foto ao trazer (mais nitidez; original fica guardado)</label>
        <label class="chk"><input type="checkbox" id="prod-arq-ampliar" disabled> Ampliar 2x junto</label>
        <button type="button" class="sec" data-prod="arquivo">Escolher foto do computador</button>
        <input type="file" id="prod-arq" accept="image/*" multiple hidden>
      </div>
      <div id="prod-arq-resultado"></div>

      <h4 id="prod-sec-coleta">Colar ou arrastar fotos</h4>
      <small>Copie uma foto e cole aqui, ou arraste as fotos para a caixa. Elas chegam tratadas e já entram no modelo de 10 segundos, na ordem que chegarem.</small>
      <div class="prod-solta" id="prod-solta" tabindex="0" role="button"
        aria-label="Colar ou arrastar fotos aqui">
        <b>Cole aqui com Ctrl+V</b> ou <b>arraste as fotos</b> da página do anúncio / de uma pasta<br>
        <small style="margin:4px 0 0">Clique nesta caixa primeiro. Vale imagem copiada, arquivo de foto e foto arrastada do navegador.</small>
      </div>
      <div class="prod-status" id="prod-coleta-status"></div>
      <div id="prod-coleta-resultado"></div>
      </details>

      <h4 id="prod-sec-modelo">Depois: vídeo de produto de 10 segundos</h4>
      <small>Um toque monta a linha do tempo 9:16 de 10 segundos: 4 fotos com zoom suave e fundo desfocado, fade entre elas, texto de gancho nos primeiros 4 segundos, legenda em 3 tempos e fechamento. Você só troca as fotos e os textos — tudo continua editável na linha do tempo.</small>
      <div class="row" style="grid-template-columns:repeat(auto-fit,minmax(130px,1fr))">${slots}</div>
      <div class="row2">
        <button type="button" class="sec" data-prod="neu-enquadrar">Enquadrar 9:16 no produto</button>
        <button type="button" class="sec" data-prod="neu-igualar">Igualar luz das fotos</button>
        <button type="button" class="sec" data-prod="neu-conferir">Conferir repetida/borrada</button>
      </div>
      <div id="prod-confere-status"></div>
      <div class="row">
        <label class="field">Texto do gancho (0–4s)<input type="text" id="prod-gancho" maxlength="70" value="Veja de perto, sem pressa"></label>
        <label class="field">Fechamento (final)<input type="text" id="prod-fecho" maxlength="70" value="Toque no produto para ver"></label>
      </div>
      <div class="row">
        <label class="field">Legenda 1<input type="text" id="prod-leg1" maxlength="90" value="Confira as avaliações de quem já comprou"></label>
        <label class="field">Legenda 2<input type="text" id="prod-leg2" maxlength="90" value="Veja a cor e o item com atenção"></label>
        <label class="field">Legenda 3<input type="text" id="prod-leg3" maxlength="90" value="7 dias para devolver se não servir"></label>
      </div>
      <div class="row">
        <label class="field">Música de fundo (segura)<select id="prod-musica"><option value="">Sem música</option></select></label>
        <span><small style="margin:0">Faixas geradas no Painel, sem direitos de terceiros. Volume entra baixinho (25%) e baixa mais quando tem voz, se isso estiver ligado na gaveta ÁUDIO.</small></span>
      </div>
      <div class="prod-status" id="prod-modelo-bib"></div>
      <div class="row2"><button type="button" class="sec" data-prod="biblioteca-modelos">Biblioteca de modelos (por público)</button>
      <button type="button" data-prod="modelo" id="prod-modelo-btn">Criar vídeo de produto 10s</button></div>
      <div class="prod-status" id="prod-modelo-status"></div>

      <h4 id="prod-sec-legenda">Legenda pronta do produto</h4>
      <small>Texto calmo para o post. Preço só entra se você preencher ou se veio do anúncio importado — confira sempre, preço muda.</small>
      <div class="row">
        <label class="field">Nome do produto<input type="text" id="prod-nome" maxlength="120" value="${esc(p.nome || '')}" placeholder="ex.: Kit 2 pijamas de amamentação"></label>
        <label class="field">Preço aproximado (opcional)<input type="text" id="prod-preco" maxlength="30" value="${esc(p.preco || '')}" placeholder="ex.: R$ 49,90"></label>
      </div>
      <div class="row"><label class="field" style="grid-column:1/-1">Linha de benefício (opcional)
        <input type="text" id="prod-beneficio" maxlength="140" value="${esc(p.beneficio || '')}" placeholder="ex.: abertura prática para amamentar, tecido leve"></label></div>
      <div class="row">
        <label class="chk"><input type="checkbox" id="prod-avaliacao"${p.avaliacao ? ' checked' : ''}> Pedir para conferir as avaliações</label>
        <label class="chk"><input type="checkbox" id="prod-cor"${p.cor ? ' checked' : ''}> Pedir para conferir cor e item</label>
        <label class="chk"><input type="checkbox" id="prod-publi"${p.publi ? ' checked' : ''}> Incluir #publi</label>
        <label class="chk"><input type="checkbox" id="prod-ia"${p.ia ? ' checked' : ''}><span>Este vídeo tem IA (inclui “vídeo com IA”)<small>Foto de verdade não ganha essa frase — ligue só quando o vídeo foi gerado com IA.</small></span></label>
      </div>
      <div class="row2"><button type="button" data-prod="legenda">Gerar legenda do post</button>
        <button type="button" class="sec" data-prod="copiar" id="prod-copiar">Copiar legenda</button></div>
      <textarea id="prod-legenda-txt" rows="8" placeholder="A legenda pronta aparece aqui. Você pode ajustar antes de copiar."></textarea>`;
    prodConfirmar = false;
    g.classList.add('aberto');
    const b = document.querySelector('[data-barra="ferramentas"]');
    if (b) b.classList.add('aceso');
    api('/api/musicas-seguras').then(r => {
      const sel = document.getElementById('prod-musica');
      if (!sel || !r || r.erro) return;
      (r.seguras || []).forEach(f => sel.add(new Option(f.rotulo + ' — gerada no Painel', f.nome)));
    });
    prepararColetor();
    verificarColetor(true);
    const alvo = {link: 'prod-sec-link', modelo: 'prod-sec-modelo',
                  coleta: 'prod-sec-link',
                  legenda: 'prod-sec-legenda'}[secao];
    if (alvo) setTimeout(() => {
      const e = document.getElementById(alvo);
      if (e) e.scrollIntoView({block: 'start'});
    }, 60);
  }

  function fecharProduto() {
    const g = document.getElementById('ed-produto-det');
    if (g) g.classList.remove('aberto');
    const ferr = document.getElementById('gaveta-ferramentas');
    if (!ferr || !ferr.classList.contains('aberto')) {
      const b = document.querySelector('[data-barra="ferramentas"]');
      if (b) b.classList.remove('aceso');
    }
  }

  function statusProduto(id, txt) {
    const e = document.getElementById(id);
    if (e) e.textContent = txt;
  }

  let prodAguardandoColeta = false;
  function marcarPasso(n, estado) {
    document.querySelectorAll('#prod-passos .prod-passo').forEach(el => {
      const i = Number(el.dataset.passo);
      el.classList.toggle('feito', i < n || (i === n && estado === 'feito'));
      el.classList.toggle('ativo', i === n && estado !== 'feito');
      const num = el.querySelector('.num');
      if (num) num.textContent = (i < n || (i === n && estado === 'feito')) ? '✓' : String(i);
    });
  }

  function abrirAnuncioParaColetar() {
    const campo = document.getElementById('prod-link');
    const link = (campo?.value || '').trim();
    let url = null;
    try { url = new URL(link); } catch { /* link incompleto */ }
    if (!url || !/^https?:$/.test(url.protocol))
      return statusProduto('prod-link-status',
        'Cole o link completo do anúncio primeiro, começando com https://.');
    E.produto.link = link; confirmar();
    const janela = window.open(url.href, '_blank');
    if (janela) { try { janela.opener = null; } catch { /* aba ja separada */ } }
    if (!janela)
      return statusProduto('prod-link-status',
        'O navegador não deixou abrir a nova aba. Abra o link você mesmo e clique no botão roxo ⬇ Coletar fotos lá em cima.');
    prodAguardandoColeta = true;
    marcarPasso(2);
    statusProduto('prod-link-status',
      'Anúncio aberto. Agora clique no botão roxo ⬇ Coletar fotos lá em cima, na barra do navegador. As fotos aparecem aqui sozinhas.');
    aviso('Anúncio aberto. Clique no botão roxo ⬇ Coletar fotos lá em cima.');
  }

  function preencherSlotsModelo(nomes) {
    nomes.slice(0, 4).forEach((nome, i) => {
      const sel = document.querySelector(`[data-prod-slot="${i}"]`);
      const thumb = document.querySelector(`[data-prod-thumb="${i}"]`);
      if (sel) {
        if (![...sel.options].some(o => o.value === nome)) sel.add(new Option(nome, nome));
        sel.value = nome;
      }
      if (thumb) thumb.src = '/fotos/' + encodeURIComponent(nome);
    });
  }

  let prodTokenDireto = '', prodFotosDiretas = [];
  async function buscarDiretos() {
    const texto = document.getElementById('prod-links-diretos').value.trim();
    if (!texto) return statusProduto('prod-direto-status', 'Cole pelo menos um link direto de foto, um por linha.');
    statusProduto('prod-direto-status', 'Buscando e tratando as fotos…');
    document.getElementById('prod-direto-resultado').innerHTML = '';
    const r = await api('/api/importar-links-diretos', {method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({links: texto,
        recortar: document.getElementById('prod-direto-recortar').checked})});
    const errosTxt = (r.erros || []).map(e => `linha ${e.linha}: ${e.erro}`).join('\n');
    if (r.erro || !(r.fotos || []).length) {
      statusProduto('prod-direto-status', 'Não deu: ' + (r.erro || 'sem fotos') +
        (errosTxt ? '\n' + errosTxt : '') + (r.alternativa ? '\n' + r.alternativa : ''));
      return;
    }
    prodTokenDireto = r.token; prodFotosDiretas = r.fotos;
    statusProduto('prod-direto-status',
      `${r.fotos.length} foto(s) tratada(s). Marque as que você quer usar — elas entram na ordem colada:` +
      (errosTxt ? '\nNão entraram:\n' + errosTxt : ''));
    document.getElementById('prod-direto-resultado').innerHTML = `
      <div class="prod-grade">${r.fotos.map(f => `
        <label class="prod-foto sel"><img src="${esc(f.url)}" alt="">
          <input type="checkbox" data-prod-foto-direta="${esc(f.id)}" checked>
          <span>${f.w}×${f.h}</span><small>foto tratada</small></label>`).join('')}</div>
      <div class="row2"><button type="button" data-prod="importar-diretos">Usar estas fotos ✓</button></div>
      <div class="prod-status" id="prod-direto-import-status"></div>
      <div id="prod-direto-import-resultado"></div>`;
  }

  async function importarDiretos() {
    const ids = [...document.querySelectorAll('[data-prod-foto-direta]:checked')]
      .map(x => x.dataset.prodFotoDireta);
    if (!ids.length) return statusProduto('prod-direto-import-status', 'Marque pelo menos uma foto.');
    statusProduto('prod-direto-import-status', 'Guardando as fotos…');
    const r = await api('/api/importar-link/baixar', {method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({token: prodTokenDireto, ids,
        nome_base: document.getElementById('prod-direto-base').value,
        recortar: document.getElementById('prod-direto-recortar').checked,
        melhorar: document.getElementById('prod-direto-melhorar').checked,
        ampliar: document.getElementById('prod-direto-ampliar').checked})});
    if (r.erro) return statusProduto('prod-direto-import-status', 'Não deu: ' + r.erro);
    prodImportadas = r.fotos.map(f => f.melhorada || f.nome);
    window.dispatchEvent(new CustomEvent('seujeito:fotos-confirmadas',
      {detail: {nomes: prodImportadas}}));
    await fotosAtualizadas();
    preencherSlotsModelo(prodImportadas);
    const trat = [...new Set(r.fotos.flatMap(f => f.tratamentos || []))].join(' · ');
    statusProduto('prod-direto-import-status',
      `Pronto: ${r.fotos.length} foto(s) tratada(s) e guardada(s), com o original guardado também. ` +
      'Já entraram no modelo de 10 segundos aqui embaixo, na ordem colada.');
    document.getElementById('prod-direto-import-resultado').innerHTML =
      `<div class="row2"><button type="button" class="sec" data-prod="ir-modelo">Ver o modelo 10s com essas fotos</button></div>`;
    aviso(r.fotos.length + ' foto(s) pronta(s) para o vídeo.');
  }

  async function importarArquivoFoto(arquivo) {
    const caixa = document.getElementById('prod-arq-resultado');
    const melhorar = document.getElementById('prod-arq-melhorar').checked;
    const ampliar = document.getElementById('prod-arq-ampliar').checked;
    caixa.innerHTML = '<div class="prod-status">Importando ' + esc(arquivo.name) + '…</div>';
    try {
      const r = await (await fetch('/api/importar?n=' + encodeURIComponent(arquivo.name) +
        '&melhorar=' + (melhorar ? 1 : 0) + '&ampliar=' + (ampliar ? 1 : 0),
        {method: 'POST', body: arquivo})).json();
      if (r.erro) { caixa.innerHTML = '<div class="prod-status">Não entrou: ' + esc(r.erro) + '</div>'; return; }
      await fotosAtualizadas();
      prodImportadas = [r.melhorada || r.nome, ...prodImportadas].slice(0, 4);
      caixa.innerHTML = '<div class="prod-status">Entrou: <b>' + esc(r.nome) + '</b>' +
        (r.melhorada ? ' e a versão melhorada <b>' + esc(r.melhorada) + '</b> (original preservada).' : '.') +
        '</div>' + (r.melhorada ? `<div class="ed-antes-depois">
          <figure><img src="/fotos/${encodeURIComponent(r.nome)}" alt=""><figcaption>Original (guardada)</figcaption></figure>
          <figure><img src="/fotos/${encodeURIComponent(r.melhorada)}" alt=""><figcaption>Melhorada</figcaption></figure>
        </div>` : '');
      aviso('Foto entrou na pasta de fotos: ' + r.nome);
    } catch {
      caixa.innerHTML = '<div class="prod-status">Não consegui falar com o Painel. Feche e reabra uma vez.</div>';
    }
  }

  /* ---- lote 82: coleta rapida (colar, arrastar, coletor de um clique) ---- */
  async function importarArquivosFotos(arquivos, origem) {
    document.getElementById('prod-outros')?.setAttribute('open', '');
    const lista = [...arquivos].filter(a => a && /^image\//.test(a.type || ''));
    if (!lista.length) {
      statusProduto('prod-coleta-status',
        'Não veio imagem nenhuma. Copie a foto no navegador (botão direito > Copiar imagem) e cole com Ctrl+V, ou arraste o arquivo da foto.');
      return;
    }
    const melhorar = document.getElementById('prod-arq-melhorar')?.checked;
    const ampliar = document.getElementById('prod-arq-ampliar')?.checked;
    const caixa = document.getElementById('prod-coleta-resultado');
    const previas = lista.map(a => URL.createObjectURL(a));
    caixa.innerHTML = `<div class="prod-grade">${previas.map(u =>
      `<label class="prod-foto"><img src="${u}" alt=""><span>tratando…</span></label>`).join('')}</div>`;
    statusProduto('prod-coleta-status',
      `Recebi ${lista.length} foto(s). Tratando…`);
    const nomes = [], erros = [];
    for (let i = 0; i < lista.length; i++) {
      const arquivo = lista[i];
      const nome = arquivo.name && /\.(jpe?g|png|webp|gif|bmp)$/i.test(arquivo.name)
        ? arquivo.name
        : 'foto-colada-' + (i + 1) + '.' + ((arquivo.type.split('/')[1] || 'png').replace('jpeg', 'jpg'));
      try {
        const r = await (await fetch('/api/importar?n=' + encodeURIComponent(nome) +
          '&melhorar=' + (melhorar ? 1 : 0) + '&ampliar=' + (ampliar ? 1 : 0),
          {method: 'POST', body: arquivo})).json();
        if (r.erro) erros.push(nome + ': ' + r.erro);
        else nomes.push(r.melhorada || r.nome);
      } catch { erros.push(nome + ': não consegui falar com o Painel'); }
    }
    previas.forEach(u => URL.revokeObjectURL(u));
    if (!nomes.length) {
      caixa.innerHTML = '';
      statusProduto('prod-coleta-status', 'Nenhuma foto entrou.\n' + erros.join('\n'));
      return;
    }
    prodImportadas = nomes.slice(0, 4);
    window.dispatchEvent(new CustomEvent('seujeito:fotos-confirmadas',
      {detail: {nomes: nomes}}));
    await fotosAtualizadas();
    preencherSlotsModelo(prodImportadas);
    caixa.innerHTML = `<div class="prod-grade">${nomes.map(n =>
      `<label class="prod-foto sel"><img src="/fotos/${encodeURIComponent(n)}" alt="">
        <span>${esc(n)}</span></label>`).join('')}</div>
      <div class="row2"><button type="button" class="sec" data-prod="ir-modelo">Ver o modelo 10s com essas fotos</button></div>`;
    statusProduto('prod-coleta-status',
      `Pronto: ${nomes.length} foto(s) tratada(s) e guardada(s), com o original guardado também, ` +
      'já no modelo de 10 segundos, na ordem que chegaram.' +
      (erros.length ? '\nNão entraram:\n' + erros.join('\n') : ''));
    aviso(nomes.length + ' foto(s) pronta(s) para o vídeo.');
  }

  function urlsDeTexto(texto) {
    return [...new Set((String(texto || '').match(/https?:\/\/[^\s"'<>]+/g) || [])
      .map(u => u.replace(/[),.;]+$/, '')))].slice(0, 12);
  }

  async function importarUrlsColetadas(urls, origem) {
    if (!urls.length) return;
    document.getElementById('prod-outros')?.setAttribute('open', '');
    const campo = document.getElementById('prod-links-diretos');
    if (campo) campo.value = urls.join('\n');
    statusProduto('prod-coleta-status',
      `Recebi ${urls.length} endereço(s) de foto. Buscando e tratando…`);
    await buscarDiretos();
    document.getElementById('prod-direto-resultado')
      ?.scrollIntoView({block: 'center'});
  }

  function colarProduto(e) {
    const dados = e.clipboardData;
    if (!dados) return;
    const arquivos = [...(dados.files || [])]
      .filter(a => /^image\//.test(a.type || ''));
    if (arquivos.length) {
      e.preventDefault();
      importarArquivosFotos(arquivos, 'Ctrl+V');
      return;
    }
    // colando texto num campo continua sendo texto; fora de campo, se for
    // endereco de foto, vira coleta
    const alvo = e.target;
    const emCampo = alvo && /^(INPUT|TEXTAREA|SELECT)$/.test(alvo.tagName || '');
    if (!emCampo) {
      const urls = urlsDeTexto(dados.getData('text/plain'));
      if (urls.length) { e.preventDefault(); importarUrlsColetadas(urls, 'Ctrl+V'); }
    }
  }

  function soltarProduto(e) {
    const zona = e.target.closest && e.target.closest('#prod-solta');
    if (!zona) return;
    e.preventDefault();
    zona.classList.remove('sobre');
    const dados = e.dataTransfer;
    if (!dados) return;
    const arquivos = [...(dados.files || [])]
      .filter(a => /^image\//.test(a.type || ''));
    if (arquivos.length) { importarArquivosFotos(arquivos, 'arrastar'); return; }
    let urls = urlsDeTexto(dados.getData('text/uri-list'));
    if (!urls.length) {
      const html = dados.getData('text/html') || '';
      urls = urlsDeTexto([...html.matchAll(/<img[^>]+src=["']([^"']+)["']/gi)]
        .map(m => m[1]).join('\n'));
    }
    if (!urls.length) urls = urlsDeTexto(dados.getData('text/plain'));
    if (urls.length) { importarUrlsColetadas(urls, 'arrastar'); return; }
    statusProduto('prod-coleta-status',
      'O que você soltou não veio como imagem nem como endereço de foto. ' +
      'Tente arrastar a foto em si, ou copie a imagem e cole com Ctrl+V.');
  }

  function codigoColetor(token, porta) {
    // Roda na pagina que o Rafael abriu, so quando ele clica no favorito.
    // Coleta enderecos das fotos grandes e manda para o Painel local;
    // se o site bloquear, abre o Painel com os enderecos (ele confirma la).
    const js = `(function(){try{
      var vistos={},urls=[];
      function doSrcset(ss){
        if(!ss)return '';
        var melhor='',largura=-1;
        ss.split(',').forEach(function(p){
          var t=p.trim().split(/\\s+/),u=t[0],d=t[1]||'';
          var w=parseFloat(d)||0; if(/x$/.test(d))w*=1000;
          if(u&&w>=largura){largura=w;melhor=u;}
        });
        return melhor;
      }
      function maior(el){
        var cand=[];
        if(el.tagName==='IMG'){
          cand.push(doSrcset(el.getAttribute('srcset')));
          cand.push(el.getAttribute('data-src')||el.getAttribute('data-original')||'');
          cand.push(el.currentSrc||el.src||'');
          var pic=el.closest&&el.closest('picture');
          if(pic){var s=pic.querySelector('source[srcset]');
            if(s)cand.unshift(doSrcset(s.getAttribute('srcset')));}
        }
        for(var i=0;i<cand.length;i++){var u=(cand[i]||'').trim();
          if(u){try{return new URL(u,location.href).href;}catch(e){return u;}}}
        return '';
      }
      function aceita(u,w,h,topo){
        if(!u||!/^https?:/.test(u))return;
        var baixa=u.toLowerCase();
        if(/logo|qrcode|qr-code|icon|sprite|avatar|favicon|badge|placeholder|banner|tracking|\.svg(\\?|$)/.test(baixa))return;
        u=u.replace(/@[^/?#]*?(?=\.(jpg|jpeg|png|webp)($|\?))/i,'').replace(/(_tn|_thumb|_\d{2,4}x\d{2,4})(?=\.|$|\?)/i,'');
        if(Math.max(w||0,h||0)<280)return;
        var chave=baixa.split('?')[0].replace(/@.*$/,'').replace(/_tn$/,'');
        if(vistos[chave])return; vistos[chave]=1;
        urls.push({u:u,topo:(topo==null?99999:topo),area:(w||0)*(h||0)});
      }
      var meta=document.querySelector('meta[property="og:image"],meta[name="twitter:image"]');
      if(meta)aceita(meta.getAttribute('content')||'',900,900,-1);
      [].slice.call(document.images||[]).forEach(function(img){
        var r=img.getBoundingClientRect?img.getBoundingClientRect():{top:0};
        var dica=0;
        if(img.getAttribute('data-src')||img.getAttribute('data-original'))dica=800;
        var ss=img.getAttribute('srcset')||'';
        var m=ss.match(/(\d+)w/g);
        if(m)dica=Math.max(dica,Math.max.apply(null,m.map(function(x){return parseInt(x);})));
        aceita(maior(img),Math.max(img.naturalWidth||img.width||0,dica),
          Math.max(img.naturalHeight||img.height||0,dica),r.top+window.scrollY);
      });
      [].slice.call(document.querySelectorAll('picture source[srcset]')).forEach(function(s){
        aceita(doSrcset(s.getAttribute('srcset')),800,800,0);
      });
      [].slice.call(document.querySelectorAll('div,section,figure,a')).forEach(function(el){
        var r=el.getBoundingClientRect?el.getBoundingClientRect():null;
        if(!r||r.width<280||r.height<280)return;
        var bg='';try{bg=getComputedStyle(el).backgroundImage||'';}catch(e){}
        var m=bg.match(/url\\(["']?([^"')]+)["']?\\)/);
        if(m)aceita(m[1],r.width,r.height,r.top+window.scrollY);
      });
      urls.sort(function(a,b){return (a.topo-b.topo)||(b.area-a.area);});
      urls=urls.slice(0,12).map(function(x){return x.u;});
      if(!urls.length){alert('Coletar fotos: não achei foto grande nesta página. Role até as fotos do produto aparecerem e clique no botão roxo de novo.');return;}
      var corpo=JSON.stringify({token:${JSON.stringify(token)},urls:urls,
        titulo:document.title||'',origem:location.href});
      fetch('http://127.0.0.1:${porta}/api/coletor/fotos',{method:'POST',
        headers:{'Content-Type':'application/json'},body:corpo})
      .then(function(r){return r.json()})
      .then(function(r){
        if(r&&r.ok)alert('Coletar fotos: mandei '+r.qtd+' foto(s) para o Painel. Volte para o Painel e confirme as fotos.');
        else alert('Coletar fotos: não consegui mandar as fotos. Feche o Painel, abra de novo, apague o botão roxo antigo da barra, arraste o botão novo e clique outra vez.');
      })
      .catch(function(){
        var destino='http://127.0.0.1:${porta}/#coletor='+
          encodeURIComponent(JSON.stringify({urls:urls,titulo:document.title||''}));
        var janela=window.open(destino,'_blank');
        if(!janela)alert('Coletar fotos: este site não deixou mandar as fotos. No Painel, abra Outros jeitos de trazer fotos e cole ou arraste as fotos.');
      });
    }catch(e){alert('Coletar fotos: este site não deixou usar o botão roxo. No Painel, abra Outros jeitos de trazer fotos e cole ou arraste as fotos.');}})();`;
    return 'javascript:' + encodeURIComponent(js.replace(/\s*\n\s*/g, ' '));
  }

  let coletorPronto = false;
  async function prepararColetor() {
    const btn = document.getElementById('prod-coletor-btn');
    const estado = document.getElementById('prod-coletor-estado');
    if (!btn) return;
    try {
      const r = await api('/api/coletor/token');
      if (!r || !r.token) throw new Error('sem token');
      btn.href = codigoColetor(r.token, r.porta || location.port || 8765);
      btn.setAttribute('draggable', 'true');
      btn.style.opacity = ''; btn.style.cursor = 'grab';
      coletorPronto = true;
      const caixaInstalar = document.getElementById('prod-instalar');
      if (caixaInstalar && caixaInstalar.classList.contains('alerta')) {
        caixaInstalar.classList.remove('alerta');
        caixaInstalar.removeAttribute('open');
      }
      if (estado) estado.innerHTML =
        '<small style="margin:0">pronto — arraste para a barra, como no desenho ↑</small>';
    } catch {
      // Servidor antigo rodando (Painel nao foi fechado/reaberto apos a
      // atualizacao): o botao NAO pode ser arrastado, senao o favorito
      // criado so abre o editor e nao coleta nada (bug de 19/12).
      coletorPronto = false;
      btn.removeAttribute('draggable');
      btn.style.opacity = '.55'; btn.style.cursor = 'not-allowed';
      btn.href = 'javascript:alert(' +
        JSON.stringify('O botão roxo ainda não está pronto: feche o Painel, ' +
          'abra de novo, volte aqui e só então arraste o botão roxo para a ' +
          'barra (apague o botão antigo da barra).') + ')';
      const caixaInstalar = document.getElementById('prod-instalar');
      if (caixaInstalar) {
        caixaInstalar.classList.add('alerta');
        caixaInstalar.setAttribute('open', '');
      }
      if (estado) estado.innerHTML =
        '<div class="prod-coletor-alerta"><b>Feche o Painel e abra de novo.</b> ' +
        'Depois volte aqui e arraste o botão roxo para a barra. ' +
        'Se você já arrastou um botão antes, apague esse botão antigo da barra ' +
        'e arraste este de novo.</div>';
    }
  }

  let coletorMostrado = '', coletorErroMostrado = '';
  async function verificarColetor(aoAbrir) {
    if (!coletorPronto && document.getElementById('prod-coletor-btn'))
      prepararColetor();
    try {
      const r = await api('/api/coletor/pendente');
      const ult = r && r.ultimo;
      if (ult && ult.erro && ult.quando !== coletorErroMostrado) {
        coletorErroMostrado = ult.quando;
        statusProduto('prod-link-status',
          'As fotos não chegaram desta vez. Role a página do anúncio até as ' +
          'fotos aparecerem e clique no botão roxo de novo.');
      }
      const p = r && r.pendente;
      if (!p || p.id === coletorMostrado) return;
      coletorMostrado = p.id;
      const g = document.getElementById('ed-produto-det');
      if (!g || !g.classList.contains('aberto')) await abrirProduto('coleta');
      mostrarColeta(p);
      api('/api/coletor/consumir', {method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({id: p.id})});
    } catch { /* Painel antigo sem coletor: fica quieto */ }
  }

  function mostrarColeta(p) {
    prodTokenDireto = p.token; prodFotosDiretas = p.fotos || [];
    const caixa = document.getElementById('prod-coletor-resultado');
    if (!caixa) return;
    const errosTxt = (p.erros || []).map(e => 'linha ' + e.linha + ': ' + e.erro).join('\n');
    prodAguardandoColeta = false;
    marcarPasso(3);
    statusProduto('prod-link-status',
      'As fotos chegaram! Confira aqui embaixo, desmarque o que não for do produto e toque em “Usar estas fotos”.');
    statusProduto('prod-coleta-status',
      `Chegaram ${prodFotosDiretas.length} foto(s)` +
      (p.titulo ? ' de “' + p.titulo + '”' : '') +
      ', já tratadas. Desmarque o que não for do produto e confirme:' +
      (errosTxt ? '\nNão entraram:\n' + errosTxt : ''));
    caixa.innerHTML = `
      <div class="prod-grade">${prodFotosDiretas.map(f => `
        <label class="prod-foto sel"><img src="${esc(f.url)}" alt="">
          <input type="checkbox" data-prod-foto-coletor="${esc(f.id)}" checked>
          <span>${f.w}×${f.h}</span><small>foto tratada</small></label>`).join('')}</div>
      <button type="button" class="prod-usar-grande" data-prod="importar-coletor">Usar estas fotos ✓</button>
      <div class="prod-status" id="prod-coletor-import-status"></div>`;
    caixa.scrollIntoView({block: 'center'});
    aviso('Chegaram ' + prodFotosDiretas.length + ' foto(s). Confira e confirme na gaveta Produto.');
  }

  async function importarColetor() {
    const ids = [...document.querySelectorAll('[data-prod-foto-coletor]:checked')]
      .map(x => x.dataset.prodFotoColetor);
    if (!ids.length)
      return statusProduto('prod-coletor-import-status', 'Marque pelo menos uma foto.');
    statusProduto('prod-coletor-import-status', 'Guardando as fotos…');
    const r = await api('/api/importar-link/baixar', {method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({token: prodTokenDireto, ids,
        nome_base: document.getElementById('prod-direto-base')?.value || 'produto',
        recortar: document.getElementById('prod-direto-recortar')?.checked !== false,
        melhorar: document.getElementById('prod-direto-melhorar')?.checked || false,
        ampliar: document.getElementById('prod-direto-ampliar')?.checked || false})});
    if (r.erro) return statusProduto('prod-coletor-import-status',
      'Não deu para guardar estas fotos. Colete de novo no anúncio e tente outra vez.');
    prodImportadas = r.fotos.map(f => f.melhorada || f.nome);
    await fotosAtualizadas();
    preencherSlotsModelo(prodImportadas);
    marcarPasso(3, 'feito');
    statusProduto('prod-coletor-import-status',
      `Pronto: ${r.fotos.length} foto(s) guardada(s), com o original guardado também. ` +
      'Já entraram no modelo de 10 segundos aqui embaixo, na ordem da página.');
    aviso(r.fotos.length + ' foto(s) pronta(s) para o vídeo.');
  }

  // Coleta que chegou pelo caminho alternativo (nova aba com #coletor=...)
  async function coletaDoEndereco() {
    const m = location.hash.match(/#coletor=([^&]+)/);
    if (!m) return;
    history.replaceState(null, '', location.pathname + location.search);
    try {
      const dados = JSON.parse(decodeURIComponent(m[1]));
      const urls = (dados.urls || []).slice(0, 12);
      if (!urls.length) return;
      await abrirProduto('coleta');
      importarUrlsColetadas(urls, 'coletor');
    } catch { /* endereco estranho: ignora */ }
  }
  setInterval(verificarColetor, 4000);
  window.addEventListener('focus', () => verificarColetor());
  window.addEventListener('hashchange', coletaDoEndereco);
  setTimeout(coletaDoEndereco, 800);
  setTimeout(coletaDoEndereco, 3000);


  async function criarModelo10s() {
    const fotos = [0, 1, 2, 3].map(i =>
      document.querySelector(`[data-prod-slot="${i}"]`)?.value || '').filter(Boolean);
    if (fotos.length < 2)
      return statusProduto('prod-modelo-status', 'Escolha pelo menos 2 fotos (o modelo foi pensado para 4).');
    if (E.segs.length && !prodConfirmar) {
      prodConfirmar = true;
      document.getElementById('prod-modelo-btn').textContent =
        'Substituir a linha do tempo atual? Clique de novo (Ctrl+Z volta)';
      statusProduto('prod-modelo-status',
        'Já existe um vídeo na linha do tempo. O modelo entra no lugar dele — o projeto salvo não é apagado e Ctrl+Z traz o anterior de volta.');
      return;
    }
    statusProduto('prod-modelo-status', 'Montando os clipes das fotos (zoom suave + fundo desfocado)…');
    const nomeBase = (E.produto.nome || 'produto10s').slice(0, 40);
    const r = await api('/api/modelo-produto10s', {method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({fotos, nome_base: nomeBase})});
    if (r.erro) return statusProduto('prod-modelo-status', 'Não deu: ' + r.erro);
    const val = id => document.getElementById(id).value.trim();
    const mb = modeloBib(E.modeloBib);  // lote 95: modelo da biblioteca
    const ritmo = mb ? RITMOS_BIB[mb[10]] : RITMOS_BIB.calmo;
    const fonteModelo = mb ? mb[11] : (E.fontePadrao || 'arial');
    const texto = (txt, t0, dur, pos, tam, cor) => ({tipo: 'texto', faixa: 'camadas',
      t0, dur, entrada: 'fade', saida: 'fade', opac: 100, x: 50, y: 50, sem: false,
      ...PADRAO_CAM.texto, texto: txt, pos, tam, fonte: fonteModelo,
      cor_texto: cor || '#ffffff', contorno: '#111827', espessura: 6});
    const camadasModelo = [texto(val('prod-gancho'), 0, 4, 'topo', 70, mb ? mb[9] : ''),
                           texto(val('prod-fecho'), 7.6, 2.4, 'base', 64)]
      .filter(c => c.texto);
    if (mb) {
      const e = elementoBib(mb[13]);
      if (e) {
        const t0 = e[7] === 'base' ? 3.8 : e[7] === 'centro' ? 3.0 : 4.2;
        const camada = {tipo: e[2], faixa: 'camadas', t0,
          dur: Math.max(0.5, Math.min(e[9], 10 - t0)),
          entrada: 'pop', saida: 'fade', opac: 100, x: 50, y: 50, sem: false,
          texto: e[4], tam: e[8], cor_texto: e[6], enche: e[5],
          contorno: '#ffffff', espessura: 4, redondo: 40, pos: e[7],
          fonte: fonteModelo};
        if (e[2] === 'forma') camada.forma = e[3]; else camada.ponta = e[3];
        camadasModelo.push(camada);
      }
    }
    const novo = {...estado(),
      segs: r.clipes.map((c, i) => ({clip: c.nome, ini: 0, fim: c.dur, vel: 1,
        trans: i === 0 ? 'corte' : ritmo.trans, trans_dur: r.fade, ...FX0})),
      camadas: camadasModelo,
      legendas: ritmo.tempos.map((t, i) => ({ini: t[0], fim: t[1],
        texto: val('prod-leg' + (i + 1))})).filter(l => l.texto),
      estiloLeg: {...E.estiloLeg, fonte: fonteModelo},
      fontePadrao: fonteModelo, modeloBib: E.modeloBib || '',
      audioCfg: {...E.audioCfg, ducking: true},
      marcadores: [{t: 4, cor: '#f43f5e', nota: 'fim do gancho (4s)'}],
      entrada: null, saida: null, aspecto: '9:16', modo: 'borrar',
      musica: document.getElementById('prod-musica').value || '',
      musIni: 0, musFim: null, musPecas: null, mvol: ritmo.vol,
      audios3: [], ajustesFaixa: [],
      produto: {...E.produto, ia: false}};
    await aplicar(novo, true);
    E.nomeProj = '';
    el.pnome.value = nomeBase.toLowerCase().replace(/[^a-z0-9]+/g, '-').slice(0, 40);
    E.salvo = null; mostrarStatus();
    fecharProduto();
    aviso('Vídeo de produto 10s montado: troque fotos e textos na linha do tempo. Ctrl+Z volta ao anterior.');
  }

  function gerarLegendaProduto() {
    const p = E.produto;
    const linhas = [];
    if (p.nome) linhas.push(p.nome);
    if (p.beneficio) linhas.push(p.beneficio);
    if (p.preco) linhas.push('Preço aproximado: ' + p.preco +
      ' — confira no anúncio, pode mudar.');
    const conferir = [];
    if (p.avaliacao) conferir.push('as avaliações de quem já comprou');
    if (p.cor) conferir.push('a cor e o item com atenção');
    if (conferir.length)
      linhas.push('Antes de comprar, confira ' + conferir.join(' e ') + '.');
    linhas.push('Você tem 7 dias para devolver se não servir.');
    if (p.ia) linhas.push('Vídeo com IA, feito para você ver o produto de perto.');
    if (p.publi) linhas.push('#publi');
    document.getElementById('prod-legenda-txt').value = linhas.join('\n');
    confirmar();
  }

  function cliqueProduto(e) {
    const tirar = e.target.closest('[data-prod-tirar]');
    if (tirar) { tirarDaSelecao(tirar.dataset.prodTirar); conferirFotosModelo(); return; }
    const manter = e.target.closest('[data-prod-manter]');
    if (manter) { manter.closest('.prod-confere-aviso')?.remove();
      aviso('Mantida na seleção: ' + manter.dataset.prodManter); return; }
    const acao = e.target.closest('[data-prod]')?.dataset.prod;
    if (!acao) return;
    if (acao === 'fechar') fecharProduto();
    else if (acao === 'abrir-anuncio') abrirAnuncioParaColetar();
    else if (acao === 'buscar-diretos') buscarDiretos();
    else if (acao === 'importar-diretos') importarDiretos();
    else if (acao === 'importar-coletor') importarColetor();
    else if (acao === 'arquivo') document.getElementById('prod-arq').click();
    else if (acao === 'modelo') criarModelo10s();
    else if (acao === 'biblioteca-modelos') { fecharProduto(); abrirBiblioteca('modelos'); }
    else if (acao === 'neu-enquadrar') { fecharProduto(); abrirNeural('enquadrar'); }
    else if (acao === 'neu-igualar') { fecharProduto(); abrirNeural('igualar'); }
    else if (acao === 'neu-conferir') { fecharProduto(); abrirNeural('conferir'); }
    else if (acao === 'ir-modelo')
      document.getElementById('prod-sec-modelo')?.scrollIntoView({block: 'start'});
    else if (acao === 'legenda') gerarLegendaProduto();
    else if (acao === 'copiar') {
      const t = document.getElementById('prod-legenda-txt');
      if (!t.value.trim()) gerarLegendaProduto();
      t.select();
      const btn = document.getElementById('prod-copiar');
      const feito = () => { btn.textContent = 'Copiado ✓';
        setTimeout(() => { btn.textContent = 'Copiar legenda'; }, 2000); };
      if (navigator.clipboard) navigator.clipboard.writeText(t.value).then(feito, () => {
        document.execCommand('copy'); feito(); });
      else { document.execCommand('copy'); feito(); }
    }
  }

  function mudaProduto(e) {
    const t = e.target;
    if (t.id === 'prod-arq' && t.files && t.files.length) {
      const arquivos = [...t.files]; t.value = '';
      if (arquivos.length === 1) importarArquivoFoto(arquivos[0]);
      else importarArquivosFotos(arquivos, 'arquivos escolhidos');
      return;
    }
    if (t.dataset && t.dataset.prodSlot !== undefined) {
      const thumb = document.querySelector(`[data-prod-thumb="${t.dataset.prodSlot}"]`);
      if (thumb) thumb.src = t.value ? '/fotos/' + encodeURIComponent(t.value) : '';
      conferirFotosModelo();
      return;
    }
    if (t.dataset && (t.dataset.prodFoto || t.dataset.prodFotoDireta || t.dataset.prodFotoColetor)) {
      t.closest('.prod-foto')?.classList.toggle('sel', t.checked); return;
    }
    if (t.id === 'prod-direto-melhorar')
      document.getElementById('prod-direto-ampliar').disabled = !t.checked;
    if (t.id === 'prod-melhorar')
      document.getElementById('prod-ampliar').disabled = !t.checked;
    if (t.id === 'prod-arq-melhorar')
      document.getElementById('prod-arq-ampliar').disabled = !t.checked;
    const mapa = {'prod-nome': 'nome', 'prod-preco': 'preco',
      'prod-beneficio': 'beneficio', 'prod-link': 'link'};
    if (mapa[t.id]) { E.produto[mapa[t.id]] = t.value; confirmar(); }
    const mapaChk = {'prod-ia': 'ia', 'prod-publi': 'publi',
      'prod-avaliacao': 'avaliacao', 'prod-cor': 'cor'};
    if (mapaChk[t.id]) { E.produto[mapaChk[t.id]] = t.checked; confirmar(); }
  }

  /* ---- musicas seguras dentro da gaveta Audio (grupo 1) ---- */
  async function preencherSeguras() {
    const caixa = document.getElementById('ed-seguras');
    if (!caixa) return;
    const r = await api('/api/musicas-seguras');
    if (!caixa.isConnected) return;
    if (!r || r.erro) { caixa.innerHTML = ''; return; }
    const seguras = r.seguras || [];
    caixa.innerHTML = `
      <small style="margin-top:12px"><b>Músicas seguras</b> — faixas ambientes geradas no próprio Painel (pasta <b>${esc(r.pasta_seguras || 'musicas-seguras')}</b>), sem direitos de terceiros. Ao escolher, o volume entra baixinho (25%) e o auto-ducking abaixo continua valendo.</small>
      ${seguras.length ? `<div class="seg-lista">${seguras.map(f => `
        <div class="seg-item${f.nome === E.musica ? ' sel' : ''}">
          <b>♪ ${esc(f.rotulo)}</b>
          <button type="button" class="sec" data-seg-ouvir="${esc(f.nome)}">Ouvir</button>
          <button type="button" class="sec" data-seg-usar="${esc(f.nome)}">${f.nome === E.musica ? 'Escolhida ✓' : 'Usar esta'}</button>
          <small>${esc(f.clima || 'calma')} · ${esc(f.origem_texto)} · ${esc(f.nome)}</small>
        </div>`).join('')}</div>` : ''}
      ${(r.faltam || []).length ? `<div class="row2"><button type="button" class="sec" data-seg-gerar>Gerar as ${(r.faltam || []).length} faixas que faltam no Painel</button>
         <small>Geradas aqui no PC, sem direitos de terceiros (Biblioteca → Sons mostra por clima).</small></div>` : ''}
      ${(r.suas || []).length ? `<small>Os outros áudios da lista acima são da sua pasta de músicas (origem sua) — o Painel não sabe a origem deles.</small>` : ''}`;
  }

  document.addEventListener('click', async e => {
    const ouvir = e.target.closest && e.target.closest('[data-seg-ouvir]');
    const usar = e.target.closest && e.target.closest('[data-seg-usar]');
    const gerar = e.target.closest && e.target.closest('[data-seg-gerar]');
    if (ouvir) {
      const nome = ouvir.dataset.segOuvir;
      if (segPreview && segPreview.dataset.nome === nome && !segPreview.paused) {
        segPreview.pause(); ouvir.textContent = 'Ouvir'; return;
      }
      if (segPreview) segPreview.pause();
      segPreview = new Audio('/musicas/' + encodeURIComponent(nome));
      segPreview.dataset.nome = nome;
      segPreview.volume = 0.5;
      segPreview.play().catch(() => aviso('Não consegui tocar a prévia.', true));
      ouvir.textContent = 'Parar';
      segPreview.onended = () => { ouvir.textContent = 'Ouvir'; };
    }
    if (usar) {
      const nome = usar.dataset.segUsar;
      if (segPreview) segPreview.pause();
      ['ed-mus', 'm-mus'].forEach(id => {
        const s = document.getElementById(id); if (!s) return;
        if (![...s.options].some(o => o.value === nome)) s.add(new Option(nome, nome));
        s.value = nome; s.dispatchEvent(new Event('change', {bubbles: true}));
      });
      E.mvol = Math.max(10, Math.min(40, +usar.dataset.segVol || 25));
      E.audioCfg.ducking = true;  // baixa quando tem voz
      renderAudio(); confirmar();
      aviso('Música segura no bloco verde, volume ' + E.mvol + '% e auto-ducking ligado. Ajuste clicando no bloco.');
    }
    if (gerar) {
      gerar.disabled = true;
      gerar.textContent = 'Gerando as faixas… cerca de um minuto';
      const r = await api('/api/musicas-seguras/gerar', {method: 'POST',
        headers: {'Content-Type': 'application/json'}, body: '{}'});
      if (r.erro) { gerar.disabled = false;
        gerar.textContent = 'Gerar faixas ambientes no Painel';
        return aviso('Não deu para gerar: ' + r.erro, true); }
      const l = await api('/api/musicas');
      el.mus.innerHTML = '<option value="">Sem áudio</option>' +
        (Array.isArray(l) ? l : []).map(n => `<option value="${esc(n)}">${esc(n)}</option>`).join('');
      el.mus.value = E.musica || '';
      renderAudio();
      aviso('Faixas seguras prontas na pasta musicas-seguras.');
    }
  });

  /* ---------------- lote 87: Seu jeito + previa na placa de video ----------------
     Neural leve e local: memoria dos textos dele, busca na midia, melhor
     foto e batidas da musica. A placa (GeForce 210) so acelera a previa
     pelo navegador (WebGL); se falhar, volta sozinha ao desenho comum.
     Exportar nao muda nada. */
  const neuCss = document.createElement('style');
  neuCss.textContent = `
  body #ed-neural-det{position:fixed;left:50%;top:50%;right:auto;z-index:62;transform:translate(-50%,calc(-50% - 10px));opacity:0;pointer-events:none;transition:opacity .22s ease;box-sizing:border-box;width:min(760px,92vw);max-width:calc(100vw - 24px);max-height:min(84vh,calc(100vh - 24px));overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;border-radius:26px;padding:24px;background:#12121b;border:1px solid rgba(139,92,246,.5);box-shadow:0 34px 90px rgba(0,0,0,.65);color:#fff}
  body #ed-neural-det.aberto{transform:translate(-50%,-50%);opacity:1;pointer-events:auto}
  #ed-neural-det h4{margin:18px 0 4px;font-size:16px}
  #ed-neural-det small{display:block;font-size:13.5px;color:var(--mute,#9a98ad);margin:2px 0 8px}
  #ed-neural-det .row{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;align-items:end;margin:10px 0}
  #ed-neural-det .row2{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:10px 0}
  #ed-neural-det input[type=text],#ed-neural-det input[type=search]{width:100%;box-sizing:border-box;font-size:16px;padding:13px 15px;border-radius:14px}
  #ed-neural-det button.sec{padding:12px 20px;font-size:15px;border-radius:14px}
  #ed-neural-det .neu-grande{width:100%;min-height:56px;font-size:18px;border-radius:16px;margin:8px 0}
  #ed-neural-det .neu-status{font-size:14.5px;margin:8px 0;white-space:pre-wrap;line-height:1.45}
  #ed-neural-det .neu-grade{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:10px;margin:10px 0}
  #ed-neural-det .neu-foto{border:2px solid var(--line,#2a2838);border-radius:14px;padding:6px;text-align:center;font-size:12.5px;word-break:break-all}
  #ed-neural-det .neu-foto img{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:10px;display:block}
  #ed-neural-det .neu-foto.melhor{border-color:#34d399}
  #ed-neural-det label.chk{display:flex;gap:9px;align-items:flex-start;cursor:pointer;font-size:15px}
  #ed-neural-det label.chk input{width:20px;height:20px;flex:0 0 auto;margin-top:1px}`;
  document.head.appendChild(neuCss);

  let gpuLigada = localStorage.getItem('painel-previa-placa') !== '0';
  let gpuCtx = null, gpuCanvas = null, gpuProg = null, gpuTex = null, gpuFalhou = false;
  window.__painelGpu = {ligada: gpuLigada, quadros: 0, ms: 0, renderer: ''};

  function gpuIniciar() {
    if (gpuCtx || gpuFalhou) return !!gpuCtx;
    try {
      gpuCanvas = document.createElement('canvas');
      gpuCtx = gpuCanvas.getContext('webgl', {preserveDrawingBuffer: true})
        || gpuCanvas.getContext('experimental-webgl');
      if (!gpuCtx) throw new Error('sem webgl');
      const gl = gpuCtx;
      const dbg = gl.getExtension('WEBGL_debug_renderer_info');
      window.__painelGpu.renderer = dbg
        ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
      const vs = gl.createShader(gl.VERTEX_SHADER);
      gl.shaderSource(vs, 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*0.5+0.5,0.5-p.y*0.5);gl_Position=vec4(p,0.,1.);}');
      gl.compileShader(vs);
      const fs = gl.createShader(gl.FRAGMENT_SHADER);
      gl.shaderSource(fs, `precision mediump float;varying vec2 v;uniform sampler2D t;
        uniform vec2 escalaUv;uniform vec2 desloc;uniform float alfa;
        uniform float brilho;uniform float contraste;uniform float sat;
        uniform float pb;uniform float sepia;uniform float borrao;
        uniform float negativo;uniform vec3 ganhos;uniform vec2 grade;
        vec4 amostra(vec2 uv){return texture2D(t,clamp(uv,0.001,0.999));}
        void main(){vec2 vv=v;
          if(grade.x>1.0) vv=(floor(v*grade)+0.5)/grade;  // pixelado
          vec2 uv=(vv-0.5)*escalaUv+0.5+desloc;vec4 c=amostra(uv);
          if(borrao>0.01){float b=borrao;c=(c+amostra(uv+vec2(b,0.))+amostra(uv-vec2(b,0.))
            +amostra(uv+vec2(0.,b))+amostra(uv-vec2(0.,b)))/5.0;}
          c.rgb*=brilho;c.rgb=(c.rgb-0.5)*contraste+0.5;
          float cinza=dot(c.rgb,vec3(.299,.587,.114));
          c.rgb=mix(vec3(cinza),c.rgb,sat);
          c.rgb=mix(c.rgb,vec3(cinza),pb);
          vec3 sep=vec3(dot(c.rgb,vec3(.393,.769,.189)),dot(c.rgb,vec3(.349,.686,.168)),
                        dot(c.rgb,vec3(.272,.534,.131)));
          c.rgb=mix(c.rgb,sep,sepia);
          c.rgb*=ganhos;  // verde/magenta/rose/vermelho
          c.rgb=mix(c.rgb,1.0-c.rgb,negativo);
          c.a*=alfa;gl_FragColor=c;}`);
      gl.compileShader(fs);
      if (!gl.getShaderParameter(fs, gl.COMPILE_STATUS)) throw new Error('shader');
      gpuProg = gl.createProgram();
      gl.attachShader(gpuProg, vs); gl.attachShader(gpuProg, fs);
      gl.linkProgram(gpuProg);
      if (!gl.getProgramParameter(gpuProg, gl.LINK_STATUS)) throw new Error('link');
      gl.useProgram(gpuProg);
      const buf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, buf);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
      const loc = gl.getAttribLocation(gpuProg, 'p');
      gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
      gpuTex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, gpuTex);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      return true;
    } catch (e) {
      gpuFalhou = true; gpuCtx = null;
      window.__painelGpu.erro = String(e && e.message || e);
      return false;
    }
  }

  const pintarVideoComum = pintarVideo;
  pintarVideo = function (video, s0, u, W, H, op) {
    if (!gpuLigada || gpuFalhou || !video.videoWidth) {
      return pintarVideoComum(video, s0, u, W, H, op);
    }
    try {
      if (!gpuIniciar()) return pintarVideoComum(video, s0, u, W, H, op);
      const t0 = performance.now();
      const s = s0 && s0.clip ? fxMesclado(s0, E.t) : s0;
      const gl = gpuCtx;
      if (gpuCanvas.width !== W || gpuCanvas.height !== H) {
        gpuCanvas.width = W; gpuCanvas.height = H; gl.viewport(0, 0, W, H);
      }
      const D = s.clip ? dur(s) : 1;
      const z = (s.efeito === 'zoomin' ? 1 + 0.15 * u / D
        : s.efeito === 'zoomout' ? 1.15 - 0.15 * u / D : 1) * (op.escala || 1);
      const vw = video.videoWidth, vh = video.videoHeight;
      const cobrir = Math.max(W / vw, H / vh), conter = Math.min(W / vw, H / vh);
      const k = (E.modo === 'cobrir' ? cobrir : conter) * z;
      // uv: quanto da foto aparece; deslocamento da transicao vira fracao da tela
      const escalaUv = [W / (vw * k), H / (vh * k)];
      const cl = s.contraluz || 0;
      const uni = (nome, valor) => gl.uniform1f(gl.getUniformLocation(gpuProg, nome), valor);
      gl.bindTexture(gl.TEXTURE_2D, gpuTex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, video);
      gl.uniform2f(gl.getUniformLocation(gpuProg, 'escalaUv'), escalaUv[0], escalaUv[1]);
      gl.uniform2f(gl.getUniformLocation(gpuProg, 'desloc'),
        -(op.dx || 0) / (vw * k), -(op.dy || 0) / (vh * k));
      uni('alfa', op.alfa === undefined ? 1 : clamp(op.alfa, 0, 1));
      uni('brilho', 1 + (s.brilho || 0) + 0.35 * cl);
      uni('contraste', (s.contraste ?? 1) * (1 - 0.15 * cl));
      uni('sat', s.sat ?? 1); uni('pb', s.pb ? 1 : 0); uni('sepia', s.sepia ? 1 : 0);
      uni('borrao', ((s.blur || 0) + (op.borrao || 0)) / Math.max(W, H));
      uni('negativo', clamp(s.negativo || 0, 0, 1));
      const g93 = ganhosCor93(s);
      gl.uniform3f(gl.getUniformLocation(gpuProg, 'ganhos'), g93[0], g93[1], g93[2]);
      const bloco93 = s.pixel > 0 ? Math.max(2, s.pixel * Math.min(W, H) / 1080) : 0;
      gl.uniform2f(gl.getUniformLocation(gpuProg, 'grade'),
        bloco93 ? Math.max(2, W / bloco93) : 0, bloco93 ? Math.max(2, H / bloco93) : 0);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      ctx.save();
      ctx.globalAlpha = 1;
      ctx.drawImage(gpuCanvas, 0, 0, W, H);
      ctx.restore();
      if (s.vinheta && (op.alfa === undefined || op.alfa >= 1)) {
        const g = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.3,
          W / 2, H / 2, Math.max(W, H) * 0.75);
        g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.6)');
        ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      }
      if (s.efeito === 'fade' && D >= 1 && (op.alfa === undefined || op.alfa >= 1)) {
        const a = u < 0.4 ? 1 - u / 0.4 : D - u < 0.4 ? 1 - (D - u) / 0.4 : 0;
        if (a > 0) { ctx.fillStyle = `rgba(0,0,0,${a})`; ctx.fillRect(0, 0, W, H); }
      }
      window.__painelGpu.quadros++;
      window.__painelGpu.ms += performance.now() - t0;
    } catch (e) {
      gpuFalhou = true;
      window.__painelGpu.erro = String(e && e.message || e);
      pintarVideoComum(video, s0, u, W, H, op);
    }
  };

  function gavetaNeural() {
    let g = document.getElementById('ed-neural-det');
    if (g) return g;
    g = document.createElement('div');
    g.id = 'ed-neural-det';
    g.setAttribute('role', 'dialog');
    g.setAttribute('aria-label', 'Seu jeito');
    document.body.appendChild(g);
    g.addEventListener('click', cliqueNeural);
    return g;
  }

  async function abrirNeural(secao) {
    const g = gavetaNeural();
    await fotosAtualizadas();
    const [gpu, sug] = await Promise.all([
      api('/api/neural/estado'), api('/api/neural/sugestao')]);
    gpuIniciar();
    const placa = gpu && gpu.nome
      ? `${esc(gpu.nome)} · ${gpu.memoria_mb} MB`
      : 'placa não identificada';
    const renderer = window.__painelGpu.renderer
      ? `<br><small style="margin:0">Navegador desenhando com: ${esc(window.__painelGpu.renderer)}</small>` : '';
    const temSug = sug && (sug.gancho || sug.fecho || sug.leg1);
    g.innerHTML = `
      <div class="gaveta-cabecalho"><h3>Seu jeito</h3>
        <button type="button" class="sec gaveta-x" data-neu="fechar" title="Fechar" aria-label="Fechar">✕</button></div>
      <small>O Painel aprende com os seus vídeos, aqui no seu computador. Nada sai daqui, e você pode apagar a memória quando quiser. Tudo aqui é sugestão: você vê antes/depois e aprova.</small>
      <div class="neu-atalhos">
        <button type="button" class="sec" data-neu-ir="enquadrar">Enquadrar 9:16</button>
        <button type="button" class="sec" data-neu-ir="conferir">Repetida/borrada</button>
        <button type="button" class="sec" data-neu-ir="igualar">Igualar luz</button>
        <button type="button" class="sec" data-neu-ir="segura">Área segura</button>
        <button type="button" class="sec" data-neu-ir="contraste">Legenda 45+</button>
      </div>

      <h4>1 · Prévia suave na placa de vídeo</h4>
      <small>${placa}${renderer}<br>${esc((gpu && gpu.resumo) || '')}</small>
      <label class="chk"><input type="checkbox" id="neu-gpu" ${gpuLigada ? 'checked' : ''}>
        <span>Usar a placa na prévia (zoom, transição e ajustes mais suaves). Se algo falhar, volta sozinho ao desenho comum. O vídeo final não muda.</span></label>
      <div class="neu-status" id="neu-gpu-status"></div>

      <h4>2 · Textos do seu jeito</h4>
      <small>${temSug
        ? 'Do que você já usou, a sugestão é esta. Toque para colocar no modelo de 10 segundos — depois é só ajustar.'
        : 'Ainda estou aprendendo: crie um vídeo de produto e eu guardo os textos para sugerir da próxima vez.'}</small>
      <div class="neu-status" id="neu-sugestao">${temSug
        ? esc([sug.gancho, sug.leg1, sug.fecho].filter(Boolean).join(' · ')) : ''}</div>
      <div class="row2">
        <button type="button" data-neu="usar-sugestao" ${temSug ? '' : 'disabled'}>Usar estes textos no modelo 10s</button>
        <button type="button" class="sec" data-neu="apagar-memoria">Apagar a memória</button>
      </div>

      <h4>3 · Achar foto, vídeo ou música</h4>
      <small>Digite uma palavra: nome, cor (“rosa”, “marinho”), tipo (“foto”, “video”) ou texto que está dentro da foto.</small>
      <div class="row"><input type="search" id="neu-busca" placeholder="Ex.: pijama rosa"></div>
      <button type="button" class="neu-grande" data-neu="buscar">Procurar na minha mídia</button>
      <div class="neu-status" id="neu-busca-status"></div>
      <div id="neu-busca-resultado"></div>

      <h4>4 · Melhor foto para começar</h4>
      <small>Olho as fotos do modelo e aponto a mais nítida e bem iluminada para abrir o vídeo ou virar capa. Se houver rosto visível, ele ganha um empurrão na nota.</small>
      <button type="button" class="neu-grande" data-neu="melhor-foto">Qual foto está melhor?</button>
      <div class="neu-status" id="neu-foto-status"></div>
      <div id="neu-foto-resultado"></div>

      <h4>5 · Cortar no ritmo da música</h4>
      <small>Ouço a música escolhida e marco as batidas na linha do tempo. Você aceita, move ou apaga — nada muda sozinho.</small>
      <button type="button" class="neu-grande" data-neu="batidas">Marcar as batidas</button>
      <div class="neu-status" id="neu-batida-status"></div>

      <h4 id="neu-sec-enquadrar">6 · Enquadrar 9:16 no produto</h4>
      <small>Acho o produto (e o rosto, se houver) na foto e sugiro o recorte vertical sem cortar o que importa. Você ajusta nos controles e só aplica se gostar — a foto original fica guardada.</small>
      <div class="row"><label class="field">Foto<select id="neu-enq-foto">${opcoesFotosNeu()}</select></label></div>
      <button type="button" class="neu-grande" data-neu="enq-analisar">Achar o produto e sugerir o recorte</button>
      <div class="neu-status" id="neu-enq-status"></div>
      <div id="neu-enq-resultado"></div>

      <h4 id="neu-sec-conferir">7 · Foto repetida ou borrada</h4>
      <small>Confiro as fotos do modelo: repetida (quase a mesma imagem) e borrada ou pequena demais. Tirar da seleção não apaga o arquivo.</small>
      <button type="button" class="neu-grande" data-neu="conferir">Conferir as fotos do modelo</button>
      <div class="neu-status" id="neu-confere-status"></div>
      <div id="neu-confere-resultado"></div>

      <h4 id="neu-sec-igualar">8 · Igualar a luz das fotos</h4>
      <small>Deixo as fotos do vídeo com a mesma luz e cor, para não pular de uma para outra. Veja o antes/depois, ajuste a intensidade e só então aplique — as originais ficam guardadas.</small>
      <div class="row">
        <label class="field">Igualar para<select id="neu-luz-ref">${opcoesReferenciaNeu()}</select></label>
        <label class="field">Intensidade<input type="range" id="neu-luz-forca" min="0" max="100" step="5" value="70"></label>
      </div>
      <div class="row2">
        <button type="button" data-neu="igualar-previa">Ver antes/depois</button>
        <button type="button" class="sec" id="neu-luz-aplicar" data-neu="igualar-aplicar" disabled>Aplicar nas fotos do modelo</button>
      </div>
      <div class="neu-status" id="neu-luz-status"></div>
      <div id="neu-luz-resultado"></div>

      <h4 id="neu-sec-segura">9 · Área segura da Shopee e do Instagram</h4>
      <small>Os aplicativos tampam o topo, os botões da direita e a parte de baixo. Mostro as guias na prévia e confiro se texto, legenda ou logo está onde eles tampam.</small>
      <div class="row2">
        <button type="button" data-neu="guias-ver">Ver as guias na prévia</button>
        <button type="button" class="sec" data-neu="guias-conferir">Conferir textos e legenda</button>
      </div>
      <div id="neu-segura-resultado"></div>

      <h4 id="neu-sec-contraste">10 · Legenda fácil de ler (45+)</h4>
      <small>Meço o contraste da legenda sobre o quadro atual e sugiro tamanho, contorno e fundo legíveis, sem poluir a tela. Você aprova antes de mudar.</small>
      <button type="button" class="neu-grande" data-neu="contraste">Conferir o contraste da legenda</button>
      <div class="neu-status" id="neu-contraste-status"></div>
      <div id="neu-contraste-resultado"></div>`;
    g.classList.add('aberto');
    g.dataset.sugestao = JSON.stringify(sug || {});
    const caixa = g.querySelector('#neu-gpu');
    caixa.addEventListener('change', () => {
      gpuLigada = caixa.checked;
      localStorage.setItem('painel-previa-placa', gpuLigada ? '1' : '0');
      window.__painelGpu.ligada = gpuLigada;
      if (gpuLigada) gpuFalhou = false;
      _ultimoDesenho = ''; desenhar();
      document.getElementById('neu-gpu-status').textContent = gpuLigada
        ? 'Prévia na placa ligada. Toque o vídeo e veja se ficou mais suave.'
        : 'Prévia na placa desligada — desenho comum, como antes.';
    });
    const busca = g.querySelector('#neu-busca');
    busca.addEventListener('keydown', e => { if (e.key === 'Enter') buscarNeural(); });
    if (secao) setTimeout(() => {
      document.getElementById('neu-sec-' + secao)?.scrollIntoView({block: 'start'});
      if (secao === 'conferir') cliqueNeural88({target: g}, 'conferir');
    }, 80);
  }

  function fecharNeural() {
    const g = document.getElementById('ed-neural-det');
    if (g) g.classList.remove('aberto');
  }

  async function buscarNeural() {
    const termo = document.getElementById('neu-busca').value.trim();
    const st = document.getElementById('neu-busca-status');
    const caixa = document.getElementById('neu-busca-resultado');
    st.textContent = 'Procurando… na primeira vez pode demorar um pouco, lendo o texto das fotos.';
    const r = await api('/api/neural/buscar?q=' + encodeURIComponent(termo));
    if (r.erro) { st.textContent = 'Não deu: ' + r.erro; return; }
    const lista = r.resultados || [];
    st.textContent = lista.length
      ? lista.length + ' encontrado(s). Toque numa foto para ela entrar no modelo 10s.'
      : 'Nada com essa palavra. Tente a cor, o nome do produto ou “foto”.';
    caixa.innerHTML = '<div class="neu-grade">' + lista.map(x => `
      <div class="neu-foto" ${x.tipo === 'foto' ? `data-neu-foto="${esc(x.nome)}" role="button" tabindex="0" title="Usar no modelo 10s"` : ''}>
        ${x.tipo === 'foto' ? `<img src="/fotos/${encodeURIComponent(x.nome)}" alt="">` : ''}
        <b>${esc(x.nome)}</b><br>${esc(x.tipo)}${x.cor ? ' · ' + esc(x.cor) : ''} · ${esc(x.data)}
      </div>`).join('') + '</div>';
  }

  async function cliqueNeural(e) {
    const foto = e.target.closest('[data-neu-foto]');
    if (foto) {
      prodImportadas = [foto.dataset.neuFoto,
        ...prodImportadas.filter(n => n !== foto.dataset.neuFoto)].slice(0, 4);
      fecharNeural(); abrirProduto('modelo');
      aviso('Foto colocada no modelo 10s: ' + foto.dataset.neuFoto);
      return;
    }
    const acao = e.target.closest('[data-neu]')?.dataset.neu;
    if (await cliqueNeural88(e, acao)) return;
    if (!acao) return;
    if (acao === 'fechar') fecharNeural();
    else if (acao === 'buscar') buscarNeural();
    else if (acao === 'apagar-memoria') {
      await api('/api/neural/apagar-memoria', {method: 'POST', body: '{}'});
      document.getElementById('neu-sugestao').textContent = '';
      aviso('Memória apagada. O Painel começa a aprender de novo, do zero.');
    } else if (acao === 'usar-sugestao') {
      const sug = JSON.parse(document.getElementById('ed-neural-det').dataset.sugestao || '{}');
      fecharNeural(); await abrirProduto('modelo');
      const por = (id, v) => { const elx = document.getElementById(id); if (elx && v) elx.value = v; };
      por('prod-gancho', sug.gancho); por('prod-fecho', sug.fecho);
      por('prod-leg1', sug.leg1); por('prod-leg2', sug.leg2); por('prod-leg3', sug.leg3);
      por('prod-nome', sug.nome); por('prod-beneficio', sug.beneficio);
      aviso('Textos do seu jeito colocados no modelo — ajuste o que quiser antes de criar.');
    } else if (acao === 'melhor-foto') {
      const st = document.getElementById('neu-foto-status');
      const caixa = document.getElementById('neu-foto-resultado');
      await fotosAtualizadas();
      const nomes = [...new Set([...prodImportadas, ...E.fotos])].slice(0, 12);
      if (!nomes.length) { st.textContent = 'Nenhuma foto ainda. Colete as fotos do anúncio primeiro.'; return; }
      st.textContent = 'Olhando as fotos…';
      const r = await api('/api/neural/melhor-foto', {method: 'POST',
        headers: {'Content-Type': 'application/json'}, body: JSON.stringify({fotos: nomes})});
      if (r.erro) { st.textContent = 'Não deu: ' + r.erro; return; }
      st.textContent = 'A melhor para começar é ' + r.melhor + ' (nitidez, luz' + ((r.avaliadas[0] || {}).rostos ? ' e rosto visível' : '') + '). Toque nela para colocar no modelo.';
      caixa.innerHTML = '<div class="neu-grade">' + r.avaliadas.map(x => `
        <div class="neu-foto${x.nome === r.melhor ? ' melhor' : ''}" data-neu-foto="${esc(x.nome)}" role="button" tabindex="0">
          <img src="/fotos/${encodeURIComponent(x.nome)}" alt="">
          <b>${esc(x.nome)}</b><br>nitidez ${x.nitidez}${x.rostos ? ' · rosto visível' : ''}${x.nome === r.melhor ? ' · ★ melhor' : ''}
        </div>`).join('') + '</div>';
    } else if (acao === 'batidas') {
      const st = document.getElementById('neu-batida-status');
      if (!E.musica) { st.textContent = 'Escolha uma música primeiro, na gaveta ÁUDIO.'; return; }
      st.textContent = 'Ouvindo ' + E.musica + '…';
      const r = await api('/api/neural/batidas', {method: 'POST',
        headers: {'Content-Type': 'application/json'}, body: JSON.stringify({musica: E.musica})});
      if (r.erro) { st.textContent = 'Não deu: ' + r.erro; return; }
      const limite = total() || 10;
      const novas = (r.batidas || []).filter(t => t > 0.2 && t < limite);
      novas.forEach(t => {
        if (!E.marcadores.some(m => Math.abs(m.t - t) < 0.15))
          E.marcadores.push({t, cor: '#2dd4bf', nota: 'batida da música'});
      });
      E.marcadores.sort((a, b) => a.t - b.t);
      renderMarcadores(); confirmar();
      st.textContent = novas.length
        ? novas.length + ' batida(s) marcada(s) em verde-água na linha do tempo. Corte perto delas para o vídeo dançar com a música. Ctrl+Z desfaz.'
        : 'Não achei batida clara nessa música.';
    }
  }

  // aprende os textos quando o modelo 10s e criado (sem travar nada)
  const criarModelo10sComum = criarModelo10s;
  criarModelo10s = async function () {
    const val = id => document.getElementById(id)?.value.trim() || '';
    const antes = E.segs.length;
    await criarModelo10sComum();
    api('/api/neural/aprender', {method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({gancho: val('prod-gancho'), fecho: val('prod-fecho'),
        leg1: val('prod-leg1'), leg2: val('prod-leg2'), leg3: val('prod-leg3'),
        nome: E.produto.nome, beneficio: E.produto.beneficio,
        musica: document.getElementById('prod-musica')?.value || ''})}).catch(() => {});
    return antes;
  };


  /* ---------------- etapa 1 neural (lote 88) ----------------
     Enquadramento 9:16, foto repetida/borrada, igualar luz, area segura
     Shopee/Instagram e contraste da legenda para 45+. Tudo sugestao
     editavel: nada muda sem ele ver antes/depois e aprovar. */
  const neuCss88 = document.createElement('style');
  neuCss88.textContent = `
  #ed-neural-det .neu-atalhos{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 2px}
  #ed-neural-det .neu-atalhos button{padding:10px 14px;font-size:14.5px;border-radius:999px}
  #ed-neural-det select{width:100%;box-sizing:border-box;font-size:16px;padding:13px 15px;border-radius:14px}
  #ed-neural-det input[type=range]{width:100%}
  #ed-neural-det .neu-antes-depois{display:flex;gap:16px;flex-wrap:wrap;align-items:flex-start;margin:10px 0}
  #ed-neural-det .neu-antes-depois figure{margin:0;text-align:center;font-size:13.5px}
  #ed-neural-det .neu-foto-caixa{position:relative;display:inline-block;max-width:300px}
  #ed-neural-det .neu-foto-caixa img{display:block;max-width:300px;max-height:300px;border-radius:12px}
  #ed-neural-det .neu-recorte{position:absolute;border:3px solid #34d399;border-radius:6px;box-shadow:0 0 0 999px rgba(0,0,0,.45);pointer-events:none}
  #ed-neural-det canvas.neu-depois{width:180px;height:320px;border-radius:12px;background:#000;display:block}
  #ed-neural-det .neu-aviso{border:1px solid rgba(251,191,36,.55);border-radius:14px;padding:12px 14px;margin:8px 0;font-size:14.5px;line-height:1.45}
  #ed-neural-det .neu-ok{border:1px solid rgba(52,211,153,.55);border-radius:14px;padding:12px 14px;margin:8px 0;font-size:14.5px}
  #ed-neural-det .neu-par{display:grid;grid-template-columns:1fr 1fr;gap:8px;text-align:center;font-size:12.5px}
  #ed-neural-det .neu-par img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:10px;display:block}
  #ed-neural-det .neu-legenda-exemplo{border-radius:12px;padding:16px 10px;text-align:center;font-weight:700;line-height:1.25}
  .prod-confere-aviso{border:1px solid rgba(251,191,36,.55);border-radius:14px;padding:12px 14px;margin:8px 0;font-size:14.5px;line-height:1.45;text-align:left}
  .prod-confere-ok{font-size:14px;opacity:.85;margin:6px 0}`;
  document.head.appendChild(neuCss88);

  function fotosModelo() {
    const slots = [0, 1, 2, 3].map(i =>
      document.querySelector(`[data-prod-slot="${i}"]`)?.value || '').filter(Boolean);
    const base = slots.length ? slots : prodImportadas;
    return [...new Set(base)].slice(0, 8);
  }
  function opcoesFotosNeu() {
    const nomes = [...new Set([...fotosModelo(), ...E.fotos])].slice(0, 24);
    return nomes.length
      ? nomes.map(n => `<option value="${esc(n)}">${esc(n)}</option>`).join('')
      : '<option value="">— nenhuma foto ainda —</option>';
  }
  function opcoesReferenciaNeu() {
    return '<option value="">Luz do meio do conjunto (mediana)</option>'
      + fotosModelo().map(n =>
        `<option value="${esc(n)}">Igual à foto ${esc(n)}</option>`).join('');
  }

  /* ---- 2. foto repetida ou borrada (Produto + grupo 7) ---- */
  async function conferirFotosModelo() {
    const caixa = document.getElementById('prod-confere-status');
    const fotos = fotosModelo();
    if (!caixa) return null;
    if (!fotos.length) { caixa.innerHTML = ''; return null; }
    const r = await api('/api/neural/conferir-fotos', {method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({fotos})});
    if (!caixa.isConnected) return r;
    if (r.erro) { caixa.innerHTML = ''; return r; }
    caixa.innerHTML = htmlConferencia(r, 'prod');
    return r;
  }
  function htmlConferencia(r, origem) {
    if (!r.com_aviso || !r.com_aviso.length)
      return `<div class="${origem === 'prod' ? 'prod-confere-ok' : 'neu-ok'}">✓ Conferi as fotos: nenhuma repetida nem borrada.</div>`;
    return r.fotos.filter(f => f.avisos.length).map(f => `
      <div class="${origem === 'prod' ? 'prod-confere-aviso' : 'neu-aviso'}">
        <b>⚠ ${esc(f.nome)}</b><br>${f.avisos.map(esc).join('<br>')}
        <div class="row2" style="margin:8px 0 0">
          <button type="button" class="sec" data-${origem}-tirar="${esc(f.nome)}">Tirar da seleção</button>
          <button type="button" class="sec" data-${origem}-manter="${esc(f.nome)}">Manter assim</button>
        </div>
        <small style="margin:6px 0 0">Tirar da seleção não apaga o arquivo — ele continua na pasta de fotos.</small>
      </div>`).join('');
  }
  function tirarDaSelecao(nome) {
    prodImportadas = prodImportadas.filter(n => n !== nome);
    [0, 1, 2, 3].forEach(i => {
      const sel = document.querySelector(`[data-prod-slot="${i}"]`);
      const thumb = document.querySelector(`[data-prod-thumb="${i}"]`);
      if (sel && sel.value === nome) { sel.value = ''; if (thumb) thumb.src = ''; }
    });
    aviso(nome + ' saiu da seleção do modelo. O arquivo continua guardado.');
  }

  /* ---- 1. enquadramento 9:16 ---- */
  let neuEnq = null;
  function recorteAtual() {
    if (!neuEnq) return null;
    const b = neuEnq.base, zoom = neuEnq.zoom;
    const w = b.w * zoom, h = b.h * zoom;
    const cx = b.x + b.w / 2 + neuEnq.dx, cy = b.y + b.h / 2 + neuEnq.dy;
    return {x: clamp(cx - w / 2, 0, 1 - w), y: clamp(cy - h / 2, 0, 1 - h), w, h};
  }
  function desenharPreviaEnq() {
    const img = document.getElementById('neu-enq-img');
    const caixa = document.getElementById('neu-enq-recorte');
    const cv = document.getElementById('neu-enq-depois');
    if (!img || !caixa || !cv || !neuEnq) return;
    const r = recorteAtual();
    caixa.style.left = (r.x * 100) + '%'; caixa.style.top = (r.y * 100) + '%';
    caixa.style.width = (r.w * 100) + '%'; caixa.style.height = (r.h * 100) + '%';
    const pintar = () => {
      const c = cv.getContext('2d');
      c.fillStyle = '#000'; c.fillRect(0, 0, cv.width, cv.height);
      if (img.naturalWidth)
        c.drawImage(img, r.x * img.naturalWidth, r.y * img.naturalHeight,
          r.w * img.naturalWidth, r.h * img.naturalHeight, 0, 0, cv.width, cv.height);
    };
    if (img.complete && img.naturalWidth) pintar(); else img.onload = pintar;
  }
  async function analisarEnq() {
    const sel = document.getElementById('neu-enq-foto');
    const st = document.getElementById('neu-enq-status');
    const caixa = document.getElementById('neu-enq-resultado');
    const foto = sel && sel.value;
    if (!foto) { st.textContent = 'Escolha uma foto primeiro (coleta ou modelo).'; return; }
    st.textContent = 'Olhando a foto e achando o produto…';
    const r = await api('/api/neural/enquadrar', {method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({foto})});
    if (r.erro) { st.textContent = 'Não deu: ' + r.erro; return; }
    neuEnq = {foto, base: r.recorte, dx: 0, dy: 0, zoom: 1};
    st.textContent = r.motivo + ' Ajuste nos controles e só aplique se gostar — o original fica guardado.';
    caixa.innerHTML = `
      <div class="neu-antes-depois">
        <figure><div class="neu-foto-caixa">
          <img id="neu-enq-img" src="/fotos/${encodeURIComponent(foto)}" alt="">
          <div class="neu-recorte" id="neu-enq-recorte"></div></div>
          <figcaption>Antes — o verde é o que fica</figcaption></figure>
        <figure><canvas class="neu-depois" id="neu-enq-depois" width="360" height="640"></canvas>
          <figcaption>Depois — 9:16 do vídeo</figcaption></figure>
      </div>
      <div class="row">
        <label class="field">Mover para os lados<input type="range" id="neu-enq-dx" min="-30" max="30" step="1" value="0"></label>
        <label class="field">Mover para cima/baixo<input type="range" id="neu-enq-dy" min="-30" max="30" step="1" value="0"></label>
        <label class="field">Aproximar do produto<input type="range" id="neu-enq-zoom" min="55" max="100" step="1" value="100"></label>
      </div>
      <div class="row2">
        <button type="button" data-neu="enq-aplicar">Aplicar este recorte no modelo</button>
        <button type="button" class="sec" data-neu="enq-manter">Manter a foto como está</button>
      </div>`;
    const liga = (id, campo, divisor) => {
      const elx = document.getElementById(id);
      elx.addEventListener('input', () => {
        neuEnq[campo] = parseFloat(elx.value) / divisor;
        desenharPreviaEnq();
      });
    };
    liga('neu-enq-dx', 'dx', 100); liga('neu-enq-dy', 'dy', 100);
    liga('neu-enq-zoom', 'zoom', 100);
    desenharPreviaEnq();
  }
  async function aplicarEnq() {
    const st = document.getElementById('neu-enq-status');
    if (!neuEnq) return;
    st.textContent = 'Gerando a foto enquadrada…';
    const r = await api('/api/neural/enquadrar-aplicar', {method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({foto: neuEnq.foto, recorte: recorteAtual()})});
    if (r.erro) { st.textContent = 'Não deu: ' + r.erro; return; }
    const antiga = neuEnq.foto;
    prodImportadas = prodImportadas.map(n => n === antiga ? r.nome : n);
    if (!prodImportadas.includes(r.nome)) prodImportadas = [r.nome, ...prodImportadas].slice(0, 4);
    await fotosAtualizadas();
    preencherSlotsModelo(prodImportadas);
    st.textContent = 'Pronto: ' + r.nome + ' entrou no modelo no lugar de ' + antiga
      + '. A original continua guardada na pasta de fotos.';
    aviso('Foto enquadrada 9:16 no modelo: ' + r.nome);
    neuEnq = null;
    document.getElementById('neu-enq-resultado').innerHTML = '';
  }

  /* ---- 3. igualar luz e cor ---- */
  async function igualarLuz(aplicar) {
    const st = document.getElementById('neu-luz-status');
    const caixa = document.getElementById('neu-luz-resultado');
    const fotos = fotosModelo();
    if (fotos.length < 2) {
      st.textContent = 'Preciso de pelo menos 2 fotos no modelo para igualar a luz.';
      return;
    }
    st.textContent = aplicar ? 'Gerando as fotos com a luz igualada…'
      : 'Preparando o antes/depois…';
    const r = await api('/api/neural/igualar-luz', {method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({fotos,
        referencia: document.getElementById('neu-luz-ref').value,
        intensidade: parseFloat(document.getElementById('neu-luz-forca').value),
        aplicar})});
    if (r.erro) { st.textContent = 'Não deu: ' + r.erro; return; }
    if (aplicar) {
      const troca = {};
      r.fotos.forEach(f => { troca[f.nome] = f.novo; });
      prodImportadas = fotos.map(n => troca[n] || n).slice(0, 4);
      await fotosAtualizadas();
      preencherSlotsModelo(prodImportadas);
      st.textContent = 'Luz igualada para ' + r.referencia
        + '. As fotos novas entraram no modelo; as originais continuam guardadas.';
      aviso('Luz das fotos igualada no modelo. Originais guardados.');
      caixa.innerHTML = '';
      const btn = document.getElementById('neu-luz-aplicar');
      if (btn) btn.disabled = true;
      return;
    }
    st.textContent = 'Antes/depois igualando para ' + r.referencia
      + ' (intensidade ' + r.intensidade + '%). Se gostar, toque em aplicar.';
    caixa.innerHTML = '<div class="neu-grade">' + r.fotos.map(f => `
      <div class="neu-foto"><b>${esc(f.nome)}</b>
        <div class="neu-par">
          <span><img src="${esc(f.antes)}" alt="">antes · luz ${f.luz_antes}</span>
          <span><img src="${esc(f.depois)}" alt="">depois · luz ${f.luz_depois}</span>
        </div></div>`).join('') + '</div>';
    const btn = document.getElementById('neu-luz-aplicar');
    if (btn) btn.disabled = false;
  }

  /* ---- 4. area segura Shopee / Instagram ---- */
  const ZONAS_APP = [
    {nome: 'do topo do aplicativo (nome e botões de cima)', x0: 0, x1: 100, y0: 0, y1: 12},
    {nome: 'dos botões do lado direito (curtir, comentar, compartilhar)', x0: 86, x1: 100, y0: 40, y1: 88},
    {nome: 'da parte de baixo do aplicativo (nome, descrição e botão do produto)', x0: 0, x1: 100, y0: 78, y1: 100}];
  function caixaCamada(c) {
    const [fx, fy] = c.pos === 'personalizado' ? [c.x / 100, c.y / 100] : (REL[c.pos] || [0.5, 0.5]);
    const meiaL = c.tipo === 'texto' || c.tipo === 'balao' ? 32
      : clamp((c.tam || 300) / 1080 * 50, 6, 50);
    const meiaA = c.tipo === 'texto' || c.tipo === 'balao'
      ? clamp((c.tam || 64) / 1920 * 50 * 1.7, 3, 20)
      : clamp((c.tam || 300) / 1920 * 50, 4, 50);
    return {cx: fx * 100, cy: fy * 100, meiaL, meiaA};
  }
  function problemasAreaSegura() {
    const problemas = [];
    E.camadas.forEach((c, i) => {
      const b = caixaCamada(c);
      const zonas = ZONAS_APP.filter(z =>
        b.cx + b.meiaL > z.x0 && b.cx - b.meiaL < z.x1
        && b.cy + b.meiaA > z.y0 && b.cy - b.meiaA < z.y1);
      if (zonas.length)
        problemas.push({tipo: 'camada', i,
          texto: `${TIPOS[c.tipo] || c.tipo}${c.texto ? ' “' + c.texto.slice(0, 34) + '”' : ''} pode ficar atrás ${zonas[0].nome}.`});
    });
    if (E.legendas.length) {
      const cy = (POSL[E.estiloLeg.pos] + E.estiloLeg.dy / 100) * 100;
      const meiaA = clamp(E.estiloLeg.tam / 1920 * 50 * 2.1, 3, 16);
      const meiaL = E.estiloLeg.larg / 2;
      const zonas = ZONAS_APP.filter(z =>
        50 + meiaL > z.x0 && 50 - meiaL < z.x1
        && cy + meiaA > z.y0 && cy - meiaA < z.y1);
      if (zonas.length)
        problemas.push({tipo: 'legenda',
          texto: 'A legenda pode ficar atrás ' + zonas[0].nome + '.'});
    }
    return problemas;
  }
  function moverParaAreaSegura(p) {
    if (p.tipo === 'legenda') {
      const cy = (POSL[E.estiloLeg.pos] + E.estiloLeg.dy / 100) * 100;
      const alvo = clamp(cy, 18, 71);
      E.estiloLeg.dy = clamp(Math.round(E.estiloLeg.dy + (alvo - cy)), -30, 30);
      const novoCy = (POSL[E.estiloLeg.pos] + E.estiloLeg.dy / 100) * 100;
      if (novoCy > 74 || novoCy < 15) { E.estiloLeg.pos = 'meio'; E.estiloLeg.dy = 12; }
      // largura menor para a ponta direita sair de tras dos botoes do app
      if (E.estiloLeg.larg > 72) E.estiloLeg.larg = 72;
      sincEstilo();
      aviso('Legenda movida para a área segura. Ajuste fino na gaveta LEGENDA, se quiser. Ctrl+Z desfaz.');
    } else {
      const c = E.camadas[p.i];
      if (!c) return;
      const b = caixaCamada(c);
      c.pos = 'personalizado';
      c.x = Math.round(clamp(b.cx, Math.max(9, b.meiaL + 2), Math.min(84, 86 - b.meiaL)));
      c.y = Math.round(clamp(b.cy, 14 + b.meiaA, 76 - b.meiaA));
      aviso('Movido para a área segura. Você ainda pode arrastar e ajustar. Ctrl+Z desfaz.');
    }
    _ultimoDesenho = ''; desenhar(); confirmar();
  }
  function conferirAreaSegura() {
    const caixa = document.getElementById('neu-segura-resultado');
    const problemas = problemasAreaSegura();
    caixa.innerHTML = problemas.length
      ? problemas.map((p, k) => `
        <div class="neu-aviso"><b>⚠</b> ${esc(p.texto)}
          <div class="row2" style="margin:8px 0 0">
            <button type="button" class="sec" data-neu-mover="${k}">Mover para a área segura</button>
          </div></div>`).join('')
      : '<div class="neu-ok">✓ Textos, legenda e logo estão fora de onde os botões da Shopee/Instagram tampam.</div>';
    caixa.dataset.problemas = JSON.stringify(problemas);
  }

  /* ---- 5. contraste da legenda (45+) ---- */
  function luminancia(cor) {
    const m = String(cor || '#ffffff').match(/^#?([0-9a-f]{6})$/i);
    if (!m) return 1;
    const n = parseInt(m[1], 16);
    const canal = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * canal(n >> 16) + 0.7152 * canal((n >> 8) & 255) + 0.0722 * canal(n & 255);
  }
  function contrasteEntre(a, b) {
    const [l1, l2] = [luminancia(a), luminancia(b)].sort((x, y) => y - x);
    return (l1 + 0.05) / (l2 + 0.05);
  }
  function corDoQuadro() {
    try {
      const cy = clamp(POSL[E.estiloLeg.pos] + E.estiloLeg.dy / 100, 0.05, 0.95);
      const w = el.cv.width, h = el.cv.height;
      const dados = ctx.getImageData(0, Math.max(0, cy * h - h * 0.05), w, h * 0.1).data;
      let r = 0, g = 0, b = 0, n = 0;
      for (let i = 0; i < dados.length; i += 16) {
        r += dados[i]; g += dados[i + 1]; b += dados[i + 2]; n++;
      }
      const hex = v => Math.round(v / n).toString(16).padStart(2, '0');
      return '#' + hex(r) + hex(g) + hex(b);
    } catch { return '#888888'; }
  }
  let neuContrasteSugestao = null;
  function conferirContraste() {
    const st = document.getElementById('neu-contraste-status');
    const caixa = document.getElementById('neu-contraste-resultado');
    const est = E.estiloLeg;
    const fundoQuadro = corDoQuadro();
    const fundo = est.caixa ? est.cor_caixa : fundoQuadro;
    const razao = contrasteEntre(est.cor, fundo);
    const problemas = [];
    if (razao < 4.5) problemas.push('contraste ' + razao.toFixed(1).replace('.', ',')
      + ' para 1 — o confortável para 45+ é 4,5 para 1 ou mais');
    if (est.tam < 72) problemas.push('letra pequena (' + est.tam + ') para ler no celular');
    if (!est.caixa && est.esp < 5) problemas.push('sem fundo e com contorno fino: a letra some no vídeo');
    if (est.caixa && est.op_caixa < 45) problemas.push('fundo da legenda muito transparente');
    const exemplo = (rotulo, e) => `
      <figure style="flex:1;min-width:200px;margin:0">
        <div class="neu-legenda-exemplo" style="background:${esc(fundoQuadro)};
          color:${esc(e.cor)};font-size:${Math.round(e.tam / 2.6)}px;
          ${e.caixa ? `box-shadow:inset 0 0 0 999px ${esc(e.cor_caixa)}${Math.round(e.op_caixa * 2.55).toString(16).padStart(2, '0')};` : ''}
          text-shadow:${e.esp ? `0 0 ${Math.round(e.esp / 1.5)}px ${esc(e.contorno)},0 0 ${e.esp}px ${esc(e.contorno)}` : 'none'}">
          Confira as avaliações de quem já comprou</div>
        <figcaption>${rotulo}</figcaption></figure>`;
    if (!problemas.length) {
      neuContrasteSugestao = null;
      st.textContent = 'Legenda fácil de ler: contraste ' + razao.toFixed(1).replace('.', ',')
        + ' para 1 sobre o quadro atual, letra ' + est.tam + '. Nada a mexer.';
      caixa.innerHTML = `<div class="neu-antes-depois">${exemplo('como está', est)}</div>`;
      return;
    }
    neuContrasteSugestao = {...est,
      tam: Math.max(est.tam, 80), cor: '#ffffff', contorno: '#000000',
      esp: Math.max(est.esp, 7), caixa: true, cor_caixa: '#000000',
      op_caixa: Math.max(est.op_caixa, 60), negrito: true};
    st.textContent = 'Para o público 45+ ler sem esforço: ' + problemas.join('; ') + '.';
    caixa.innerHTML = `<div class="neu-antes-depois">
        ${exemplo('antes', est)}${exemplo('sugestão legível', neuContrasteSugestao)}
      </div>
      <div class="row2">
        <button type="button" data-neu="contraste-aplicar">Aplicar a sugestão legível</button>
        <button type="button" class="sec" data-neu="contraste-manter">Manter como está</button>
      </div>
      <small>Só muda tamanho, contorno e fundo da legenda — sem poluir a tela. Dá para afinar depois na gaveta LEGENDA.</small>`;
  }

  /* ---- cliques dos grupos 6-10 ---- */
  async function cliqueNeural88(e, acao) {
    const ir = e.target.closest('[data-neu-ir]');
    if (ir) {
      document.getElementById('neu-sec-' + ir.dataset.neuIr)
        ?.scrollIntoView({block: 'start', behavior: 'smooth'});
      return true;
    }
    const tirar = e.target.closest('[data-neu-tirar]');
    if (tirar) {
      tirarDaSelecao(tirar.dataset.neuTirar);
      const r = await conferirFotosModelo();
      const caixa = document.getElementById('neu-confere-resultado');
      if (caixa && r && !r.erro) caixa.innerHTML = htmlConferencia(r, 'neu');
      return true;
    }
    const manter = e.target.closest('[data-neu-manter]');
    if (manter) {
      manter.closest('.neu-aviso')?.remove();
      aviso('Mantida na seleção: ' + manter.dataset.neuManter);
      return true;
    }
    const mover = e.target.closest('[data-neu-mover]');
    if (mover) {
      const caixa = document.getElementById('neu-segura-resultado');
      const problemas = JSON.parse(caixa.dataset.problemas || '[]');
      const p = problemas[Number(mover.dataset.neuMover)];
      if (p) { moverParaAreaSegura(p); conferirAreaSegura(); }
      return true;
    }
    switch (acao) {
      case 'enq-analisar': await analisarEnq(); return true;
      case 'enq-aplicar': await aplicarEnq(); return true;
      case 'enq-manter':
        neuEnq = null;
        document.getElementById('neu-enq-resultado').innerHTML = '';
        document.getElementById('neu-enq-status').textContent =
          'Foto mantida como está. Nada foi gerado nem apagado.';
        return true;
      case 'conferir': {
        const caixa = document.getElementById('neu-confere-resultado');
        const st = document.getElementById('neu-confere-status');
        st.textContent = 'Conferindo as fotos do modelo…';
        const r = await conferirFotosModelo();
        if (!r || r.erro) {
          st.textContent = 'Nenhuma foto no modelo ainda. Colete as fotos do anúncio primeiro.';
          caixa.innerHTML = '';
        } else {
          st.textContent = r.resumo;
          caixa.innerHTML = htmlConferencia(r, 'neu');
        }
        return true;
      }
      case 'igualar-previa': await igualarLuz(false); return true;
      case 'igualar-aplicar': await igualarLuz(true); return true;
      case 'guias-ver': {
        E.guias = true;
        const chk = document.getElementById('ed-guias');
        if (chk) chk.checked = true;
        fecharNeural();
        _ultimoDesenho = ''; desenhar();
        el.cv.scrollIntoView({block: 'center', behavior: 'smooth'});
        aviso('Guias da Shopee/Instagram na prévia: o verde é a área segura. Desligue na gaveta LEGENDA.');
        return true;
      }
      case 'guias-conferir': conferirAreaSegura(); return true;
      case 'contraste': conferirContraste(); return true;
      case 'contraste-aplicar': {
        if (!neuContrasteSugestao) return true;
        Object.assign(E.estiloLeg, neuContrasteSugestao);
        neuContrasteSugestao = null;
        sincEstilo(); _ultimoDesenho = ''; desenhar(); confirmar();
        document.getElementById('neu-contraste-status').textContent =
          'Sugestão legível aplicada. Veja na prévia e afine na gaveta LEGENDA se quiser. Ctrl+Z desfaz.';
        document.getElementById('neu-contraste-resultado').innerHTML = '';
        aviso('Legenda mais fácil de ler para 45+ aplicada.');
        return true;
      }
      case 'contraste-manter':
        neuContrasteSugestao = null;
        document.getElementById('neu-contraste-resultado').innerHTML = '';
        document.getElementById('neu-contraste-status').textContent =
          'Legenda mantida como está.';
        return true;
    }
    return false;
  }

  /* conferencia automatica ao importar/preencher o modelo (sem apagar nada) */
  const preencherSlotsComum88 = preencherSlotsModelo;
  preencherSlotsModelo = function (nomes) {
    preencherSlotsComum88(nomes);
    conferirFotosModelo();
  };
  const abrirProdutoComum88 = abrirProduto;
  abrirProduto = async function (secao) {
    await abrirProdutoComum88(secao);
    conferirFotosModelo();
  };

  async function adicionarCamadaAlpha(nome, faixa, durConhecida) {
    // Elemento 3D com alpha (PNG/WebM importado): entra como PiP transparente
    // na V2/V3, comecando no cursor — sincronizado com o trecho de baixo.
    // Export compoe com overlay; xfade segue nas transicoes dos trechos.
    faixa = faixa === 'v3' ? 'v3' : 'v2';
    if (!E.segs.length) { aviso('Coloque pelo menos um clipe na linha do tempo primeiro.', true); return false; }
    if (!podeEditar(faixa)) return false;
    const m = await infoClip(nome);
    if (!m) { aviso('Não consegui ler o elemento importado: ' + nome, true); return false; }
    const tot = total();
    const t0 = clamp(E.t, 0, Math.max(0, tot - 0.3));
    const dur = Math.max(0.3, Math.min(m.dur || durConhecida || 3, tot - t0));
    E.camadas.push({id: ++E.n, tipo: 'pip', faixa, clip: nome,
      ini: 0, fim: dur, vel: 1, t0, dur,
      entrada: 'nenhuma', saida: 'nenhuma', opac: 100, x: 50, y: 50,
      pos: 'centro', tam: 900, redondo: 0, contorno: '#ffffff', espessura: 0,
      sem_fundo: false, som: false, vol: 100});
    E.selCam = E.camadas.length - 1; E.selA3 = -1; E.selAj = -1;
    tudo();
    aviso('Elemento 3D na faixa ' + faixa.toUpperCase() + ', no tempo do cursor. Arraste o bloco pra ajustar; Ctrl+Z desfaz.');
    return true;
  }

  /* ---------------- lote 95: Biblioteca pronta (Seu Jeito) ----------------
     Modelos, fontes do Windows, sons gerados no Painel e elementos
     desenhados aqui. Nada pirata, nada copiado de outro editor: textos
     escritos para os publicos do Rafael, fontes que ja vem no Windows
     (usadas no PC dele, sem redistribuir), sons sintetizados no servidor
     e formas desenhadas com Pillow. Um clique aplica e tudo continua
     editavel (modelo 10s, legenda, camadas, bloco verde do audio). */
  const FONTES_BIB = [
    ['arial', 'Arial (padrão de hoje)', 'Arial, sans-serif', 'A que o Painel já usava. Clara em qualquer tamanho.'],
    ['segoe', 'Segoe UI', '"Segoe UI", sans-serif', 'Moderna e limpa, boa para gancho e legenda.'],
    ['verdana', 'Verdana larga', 'Verdana, sans-serif', 'Letra larga, fácil de ler de longe (45+).'],
    ['tahoma', 'Tahoma', 'Tahoma, sans-serif', 'Compacta e legível em texto curto.'],
    ['calibri', 'Calibri macia', 'Calibri, sans-serif', 'Suave, combina com bebê e conforto.'],
    ['candara', 'Candara', 'Candara, sans-serif', 'Macia e elegante, sem perder leitura.'],
    ['corbel', 'Corbel', 'Corbel, sans-serif', 'Redondinha e calma para casa e pet.'],
    ['trebuchet', 'Trebuchet', '"Trebuchet MS", sans-serif', 'Viva, boa para oferta sem gritar.'],
    ['georgia', 'Georgia (serifa)', 'Georgia, serif', 'Passa confiança, boa para depoimento.'],
    ['cambria', 'Cambria (serifa)', 'Cambria, serif', 'Serifa calma para texto de confiança.'],
    ['book-antiqua', 'Book Antiqua', '"Book Antiqua", serif', 'Clássica e acolhedora.'],
    ['century', 'Century', '"Century Schoolbook", serif', 'Serifa de livro, leitura tranquila.'],
    ['comic', 'Comic Sans', '"Comic Sans MS", cursive', 'Brincalhona: pet e bebê, com moderação.'],
    ['segoe-print', 'Segoe Print (mão)', '"Segoe Print", cursive', 'Escrita à mão legível, toque pessoal.'],
    ['ink-free', 'Ink Free (mão)', '"Ink Free", cursive', 'Mão leve para recado curto.'],
    ['impact', 'Impact (só gancho curto)', 'Impact, sans-serif', 'Forte demais para legenda: só gancho bem curto.'],
    ['consolas', 'Consolas (números)', 'Consolas, monospace', 'Preço e medida alinhados, cara de ficha técnica.']
  ];
  const nomeFonteBib = id => (FONTES_BIB.find(f => f[0] === id) || FONTES_BIB[0])[1];
  const RITMOS_BIB = {
    calmo: {rotulo: 'calmo · fade suave', trans: 'fade', dur: 0.5, vol: 22,
      tempos: [[0.2, 3.8], [4.0, 7.4], [7.6, 9.9]]},
    leve: {rotulo: 'leve · tempos curtos', trans: 'fadefast', dur: 0.35, vol: 26,
      tempos: [[0.2, 3.4], [3.6, 6.8], [7.0, 9.9]]},
    direto: {rotulo: 'direto · desliza', trans: 'smoothleft', dur: 0.4, vol: 28,
      tempos: [[0.2, 3.2], [3.4, 6.6], [6.8, 9.9]]},
    detalhe: {rotulo: 'detalhe · zoom lento', trans: 'zoom', dur: 0.6, vol: 20,
      tempos: [[0.2, 4.0], [4.2, 7.6], [7.8, 9.9]]}
  };
  /* [id, publico, objetivo, nome, gancho 0-4s, legenda1, legenda2, legenda3,
      fechamento, cor do gancho, ritmo, fonte, som, elemento] */
  const MODELOS_BIB = [
    ['gestante-conforto-barriga', 'Gestante e bebê', 'Conforto', 'Barriga apoiada, dia leve',
      'Conforto pra barriga, sem apertar', 'Veja o tecido de perto na foto real',
      'Confira tamanho e medidas no anúncio', 'Leia as avaliações de quem já usou',
      'Toque no produto e confira com calma', '#f9a8d4', 'calmo', 'calibri',
      'segura-06-ninar-suave.mp3', 'selo-confira'],
    ['gestante-amamentar', 'Gestante e bebê', 'Conforto', 'Amamentar sem complicar',
      'Prático na hora de amamentar', 'Veja a abertura na foto do anúncio',
      'Confira tecido, tamanho e quantidade', '7 dias para devolver se não servir',
      'Toque e veja os detalhes', '#fda4af', 'calmo', 'candara',
      'segura-06-ninar-suave.mp3', 'nuvem-conforto'],
    ['gestante-antes-depois', 'Gestante e bebê', 'Antes e depois honesto', 'Rotina mais prática, sem truque',
      'Antes e depois, sem truque', 'Foto real, mesma luz dos dois lados',
      'O resultado varia de pessoa pra pessoa', 'Confira medidas e avaliações',
      'Toque no produto para ver', '#f0abfc', 'detalhe', 'segoe',
      'segura-07-respiro-da-manha.mp3', 'selo-antes'],
    ['bebe-unboxing-kit', 'Gestante e bebê', 'Unboxing de foto', 'Abrindo o kit do bebê',
      'Veja o que vem no kit', 'Quantidade e peças na foto real',
      'Confira o que está incluído no anúncio', 'Tecido e tamanho nos detalhes',
      'Toque e confira peça por peça', '#93c5fd', 'leve', 'corbel',
      'segura-09-alegria-leve.mp3', 'faixa-foto-real'],
    ['bebe-oferta-cupom', 'Gestante e bebê', 'Oferta com cupom', 'Kit do bebê com cupom',
      'Veja se tem cupom hoje', 'Preço pode mudar: confira no anúncio',
      'Compare tamanho e quantidade', 'Avaliações de quem já comprou',
      'Toque no produto e confira', '#fbbf24', 'direto', 'trebuchet',
      'segura-17-oferta-sem-pressa.mp3', 'faixa-cupom'],
    ['gestante-depoimento', 'Gestante e bebê', 'Depoimento', 'Quem já comprou, o que diz',
      'Veja as avaliações reais', 'Leia os comentários no anúncio',
      'Foto real, sem promessa exagerada', 'Confira medidas antes de pedir',
      'Toque e leia com calma', '#c4b5fd', 'calmo', 'georgia',
      'segura-12-confianca-serena.mp3', 'certo-conferido'],
    ['gestante-noite', 'Gestante e bebê', 'Conforto', 'Noite mais tranquila',
      'Tecido leve pra dormir bem', 'Veja a modelagem na foto real',
      'Confira tamanho e composição', '7 dias para devolver se não servir',
      'Toque no produto para ver', '#a5b4fc', 'calmo', 'calibri',
      'segura-04-noite-serena.mp3', 'nuvem-conforto'],
    ['45-caminhar', '45+', 'Conforto', 'Conforto pra caminhar',
      'Conforto pra andar o dia todo', 'Veja a sola e o material de perto',
      'Confira numeração e medidas', 'Avaliações de quem já caminha com ele',
      'Toque e confira o seu tamanho', '#6ee7b7', 'leve', 'verdana',
      'segura-10-passo-alegre.mp3', 'selo-confira'],
    ['45-leitura', '45+', 'Conforto', 'Ler sem forçar a vista',
      'Leitura calma, letra grande', 'Veja o tamanho real na foto',
      'Confira medidas e o que vem junto', 'Leia as avaliações com calma',
      'Toque no produto para ver', '#fde68a', 'calmo', 'verdana',
      'segura-08-jardim-calmo.mp3', 'certo-conferido'],
    ['45-antes-depois', '45+', 'Antes e depois honesto', 'Rotina antes e depois',
      'Antes e depois, mesma luz', 'Sem filtro escondendo o produto',
      'O resultado varia: confira os detalhes', 'Avaliações de quem já usa',
      'Toque e veja de perto', '#5eead4', 'detalhe', 'segoe',
      'segura-13-compra-com-calma.mp3', 'faixa-mesma-luz'],
    ['45-unboxing', '45+', 'Unboxing de foto', 'Abrindo a caixa com calma',
      'Veja o que vem na caixa', 'Peça por peça, na foto real',
      'Confira quantidade no anúncio', 'Tamanho e material nos detalhes',
      'Toque no produto e confira', '#93c5fd', 'calmo', 'tahoma',
      'segura-02-manha-leve.mp3', 'faixa-foto-real'],
    ['45-oferta-cupom', '45+', 'Oferta com cupom', 'Preço com cupom, sem pressa',
      'Veja se tem cupom hoje', 'Preço aproximado: confira no anúncio',
      'Compare com calma, sem correria', '7 dias para devolver se não servir',
      'Toque e confira o preço', '#fbbf24', 'direto', 'trebuchet',
      'segura-17-oferta-sem-pressa.mp3', 'faixa-cupom'],
    ['45-depoimento', '45+', 'Depoimento', 'Avaliações de quem comprou',
      'Quem comprou conta lá', 'Leia as avaliações no anúncio',
      'Foto real do produto, sem enfeite', 'Confira tamanho e cor com atenção',
      'Toque e leia antes de decidir', '#c4b5fd', 'calmo', 'georgia',
      'segura-12-confianca-serena.mp3', 'balao-avaliacoes'],
    ['45-apoio', '45+', 'Conforto', 'Apoio onde você precisa',
      'Apoio macio pro dia a dia', 'Veja espessura e tecido de perto',
      'Confira medidas: cada corpo é um', 'Não substitui orientação de saúde',
      'Toque no produto para ver', '#6ee7b7', 'calmo', 'candara',
      'segura-01-ambiente-calmo.mp3', 'nuvem-conforto'],
    ['pet-caminha', 'Pet', 'Conforto', 'Caminha macia pro pet',
      'Um cantinho macio pro seu pet', 'Veja o tecido e o enchimento',
      'Confira o tamanho pro seu pet', 'Avaliações de outros tutores',
      'Toque e meça antes de pedir', '#fda4af', 'calmo', 'corbel',
      'segura-14-pet-feliz.mp3', 'pata-pet'],
    ['pet-antes-depois', 'Pet', 'Antes e depois honesto', 'Pelo no sofá: antes e depois',
      'Antes e depois, sem truque', 'Mesma luz, foto real dos dois lados',
      'O resultado varia com o tipo de pelo', 'Veja como usa nos detalhes',
      'Toque no produto para ver', '#5eead4', 'direto', 'segoe',
      'segura-15-passeio-com-pet.mp3', 'selo-depois'],
    ['pet-unboxing', 'Pet', 'Unboxing de foto', 'Abrindo o kit do pet',
      'Veja o que vem pro seu pet', 'Peças e quantidade na foto real',
      'Confira tamanho e material', 'Avaliações de quem já usa',
      'Toque e confira o kit', '#93c5fd', 'leve', 'comic',
      'segura-14-pet-feliz.mp3', 'pata-pet'],
    ['pet-oferta-cupom', 'Pet', 'Oferta com cupom', 'Pro pet, com cupom',
      'Veja se tem cupom hoje', 'Confira peso, validade e quantidade',
      'Preço pode mudar no anúncio', '7 dias para devolver se não servir',
      'Toque no produto e confira', '#fbbf24', 'direto', 'trebuchet',
      'segura-17-oferta-sem-pressa.mp3', 'faixa-cupom'],
    ['pet-depoimento', 'Pet', 'Depoimento', 'Tutores avaliaram',
      'Veja o que os tutores dizem', 'Leia as avaliações no anúncio',
      'Foto real, pet de verdade', 'Confira o tamanho pro seu pet',
      'Toque e leia com calma', '#c4b5fd', 'leve', 'corbel',
      'segura-15-passeio-com-pet.mp3', 'coracao-favorito'],
    ['pet-roupinha', 'Pet', 'Conforto', 'Roupinha sem apertar',
      'Roupinha leve, sem apertar', 'Veja o tecido de perto',
      'Meça o pet e confira a tabela', 'Troca em 7 dias se não servir',
      'Toque e confira as medidas', '#f0abfc', 'leve', 'comic',
      'segura-09-alegria-leve.mp3', 'pata-pet'],
    ['casa-organizada', 'Casa', 'Conforto', 'Casa organizada sem esforço',
      'Organizar ficou mais simples', 'Veja o tamanho real na foto',
      'Confira medidas do seu espaço', 'Avaliações de quem já organizou',
      'Toque no produto para ver', '#6ee7b7', 'leve', 'corbel',
      'segura-16-casa-aconchego.mp3', 'certo-conferido'],
    ['casa-antes-depois', 'Casa', 'Antes e depois honesto', 'Antes e depois da bancada',
      'Antes e depois, mesma luz', 'Sem truque de foto', 'Confira medidas e material',
      'O resultado depende do seu espaço', 'Toque e veja de perto', '#5eead4',
      'detalhe', 'segoe', 'segura-16-casa-aconchego.mp3', 'faixa-mesma-luz'],
    ['casa-unboxing', 'Casa', 'Unboxing de foto', 'Abrindo pra cozinha',
      'Veja o que vem na caixa', 'Peça por peça, foto real',
      'Confira quantidade e material', 'Tamanho nos detalhes do anúncio',
      'Toque no produto e confira', '#93c5fd', 'leve', 'tahoma',
      'segura-11-sol-da-tarde.mp3', 'faixa-foto-real'],
    ['casa-oferta-cupom', 'Casa', 'Oferta com cupom', 'Utilidade com cupom',
      'Veja se tem cupom hoje', 'Preço aproximado: confira no anúncio',
      'Compare medidas com seu espaço', '7 dias para devolver se não servir',
      'Toque e confira o preço', '#fbbf24', 'direto', 'trebuchet',
      'segura-17-oferta-sem-pressa.mp3', 'faixa-cupom'],
    ['casa-depoimento', 'Casa', 'Depoimento', 'Quem usa em casa',
      'Veja as avaliações reais', 'Leia quem já usa no dia a dia',
      'Foto real, sem promessa exagerada', 'Confira material e medidas',
      'Toque e leia antes de decidir', '#c4b5fd', 'calmo', 'cambria',
      'segura-13-compra-com-calma.mp3', 'balao-avaliacoes'],
    ['drone-primeiro-voo', 'Drone', 'Conforto', 'Primeiro voo com calma',
      'Veja o drone de perto', 'Confira bateria e alcance no anúncio',
      'Voe em lugar aberto e permitido', 'Avaliações de quem já voa',
      'Toque no produto para ver', '#7dd3fc', 'detalhe', 'segoe',
      'segura-18-voo-suave.mp3', 'moldura-produto'],
    ['drone-antes-depois', 'Drone', 'Antes e depois honesto', 'De baixo e de cima',
      'A vista muda lá de cima', 'Imagem real, sem promessa de cinema',
      'Confira câmera e bateria no anúncio', 'Resultado varia com luz e vento',
      'Toque e veja os detalhes', '#38bdf8', 'detalhe', 'segoe',
      'segura-18-voo-suave.mp3', 'selo-depois'],
    ['drone-unboxing', 'Drone', 'Unboxing de foto', 'Abrindo a caixa do drone',
      'Veja o que vem na caixa', 'Baterias e peças na foto real',
      'Confira a versão do anúncio', 'Controle e acessórios nos detalhes',
      'Toque no produto e confira', '#93c5fd', 'leve', 'consolas',
      'segura-11-sol-da-tarde.mp3', 'faixa-foto-real'],
    ['drone-oferta-cupom', 'Drone', 'Oferta com cupom', 'Drone com cupom',
      'Veja se tem cupom hoje', 'Confira versão, bateria e preço',
      'Preço pode mudar no anúncio', 'Leia as avaliações de quem voa',
      'Toque e confira antes de pedir', '#fbbf24', 'direto', 'trebuchet',
      'segura-17-oferta-sem-pressa.mp3', 'faixa-cupom'],
    ['drone-depoimento', 'Drone', 'Depoimento', 'Avaliações de quem voa',
      'Quem voa conta lá', 'Leia as avaliações no anúncio',
      'Confira alcance e tempo de voo', 'Voe sempre em lugar permitido',
      'Toque e leia com calma', '#c4b5fd', 'calmo', 'georgia',
      'segura-12-confianca-serena.mp3', 'certo-conferido']
  ];
  /* [id, nome, tipo, forma/ponta, texto, encher, cor do texto, posicao, tam, dur, uso] */
  const ELEMENTOS_BIB = [
    ['selo-confira', 'Selo: confira as avaliações', 'forma', 'selo', 'Confira as avaliações',
      '#059669', '#ffffff', 'dir-topo', 330, 3.5, 'Confiança sem prometer nada'],
    ['selo-7dias', 'Selo: 7 dias para devolver', 'forma', 'selo', '7 dias para devolver',
      '#2563eb', '#ffffff', 'dir-topo', 330, 3.5, 'A garantia que acalma o 45+'],
    ['faixa-cupom', 'Faixa: veja se tem cupom', 'forma', 'faixa', 'Veja se tem cupom hoje',
      '#d97706', '#ffffff', 'base', 620, 3.5, 'Cupom sem inventar desconto'],
    ['faixa-publi', 'Faixa: #publi', 'forma', 'faixa', '#publi',
      '#111827', '#ffffff', 'esq-topo', 300, 10, 'Transparência no vídeo todo'],
    ['faixa-foto-real', 'Faixa: foto real do anúncio', 'forma', 'faixa', 'Foto real do anúncio',
      '#0f766e', '#ffffff', 'base', 560, 3.5, 'Fidelidade à foto, sem IA escondida'],
    ['faixa-mesma-luz', 'Faixa: mesma luz, sem truque', 'forma', 'faixa', 'Mesma luz, sem truque',
      '#0f766e', '#ffffff', 'base', 560, 3.5, 'Antes e depois honesto'],
    ['seta-toque', 'Seta: toque aqui', 'forma', 'seta-direita', '',
      '#e91e63', '#ffffff', 'esq-base', 260, 3, 'Aponta pro produto ou botão'],
    ['seta-detalhe', 'Seta: veja o detalhe', 'forma', 'seta-baixo', '',
      '#7c3aed', '#ffffff', 'dir-topo', 240, 3, 'Chama o olho pro detalhe'],
    ['seta-voltar', 'Seta: volte e confira', 'forma', 'seta-cima', '',
      '#2563eb', '#ffffff', 'esq-topo', 240, 3, 'Aponta pra cima, pro gancho'],
    ['certo-conferido', 'Certo: conferido', 'forma', 'certo', '',
      '#059669', '#ffffff', 'dir-topo', 220, 3, 'Check desenhado aqui no Painel'],
    ['coracao-favorito', 'Coração: favorito', 'forma', 'coracao', '',
      '#e11d48', '#ffffff', 'dir-topo', 220, 3, 'Carinho sem copiar adesivo de ninguém'],
    ['moldura-produto', 'Moldura do produto', 'forma', 'moldura', '',
      '#8b5cf6', '#ffffff', 'centro', 760, 4, 'Quadro em volta do produto'],
    ['balao-avaliacoes', 'Balão: leia as avaliações', 'balao', 'baixo-esq',
      'Leia as avaliações', '#ffffff', '#111827', 'topo', 62, 3.5, 'Balão de fala editável'],
    ['balao-duvida', 'Balão: ficou dúvida?', 'balao', 'baixo-dir',
      'Ficou dúvida? Confira os detalhes', '#fef3c7', '#111827', 'topo', 56, 3.5,
      'Convida a conferir, sem pressão'],
    ['nuvem-conforto', 'Nuvem: conforto', 'forma', 'nuvem', 'Conforto',
      '#e0f2fe', '#075985', 'dir-topo', 340, 3.5, 'Maciez pra gestante, bebê e 45+'],
    ['pata-pet', 'Patinha do pet', 'forma', 'pata', '',
      '#d97706', '#ffffff', 'dir-topo', 240, 3, 'Desenhada aqui, só pro seu pet'],
    ['selo-antes', 'Selo: antes', 'forma', 'selo', 'Antes',
      '#374151', '#ffffff', 'esq-topo', 260, 4, 'Antes e depois com a mesma luz'],
    ['selo-depois', 'Selo: depois', 'forma', 'selo', 'Depois',
      '#059669', '#ffffff', 'esq-topo', 260, 4, 'Depois honesto, sem filtro escondido'],
    ['losango-oferta', 'Losango: oferta', 'forma', 'losango', 'Oferta',
      '#d97706', '#ffffff', 'dir-topo', 280, 3.5, 'Oferta sem preço inventado'],
    ['gota-tecido', 'Gota: tecido leve', 'forma', 'gota', '',
      '#0284c7', '#ffffff', 'dir-topo', 220, 3, 'Leveza e respiro do tecido']
  ];
  const modeloBib = id => MODELOS_BIB.find(m => m[0] === id) || null;
  const elementoBib = id => ELEMENTOS_BIB.find(e => e[0] === id) || null;
  let bibAba = 'modelos', bibBusca = '', bibSons = null;
  const bibNorm = s => String(s || '').toLowerCase().normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');
  const bibCss = document.createElement('style');
  bibCss.textContent = `
  body #ed-biblioteca-det{position:fixed;left:50%;top:50%;right:auto;z-index:63;transform:translate(-50%,calc(-50% - 10px));opacity:0;pointer-events:none;transition:opacity .22s ease;box-sizing:border-box;width:min(760px,92vw);max-width:calc(100vw - 24px);max-height:min(84vh,calc(100vh - 24px));overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;border-radius:26px;padding:24px;background:#12121b;border:1px solid rgba(139,92,246,.5);box-shadow:0 34px 90px rgba(0,0,0,.65);color:#fff}
  body #ed-biblioteca-det.aberto{transform:translate(-50%,-50%);opacity:1;pointer-events:auto}
  #ed-biblioteca-det small{display:block;font-size:13.5px;color:var(--mute,#9a98ad);margin:2px 0 8px}
  #ed-biblioteca-det .bib-abas{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
  #ed-biblioteca-det .bib-abas button{padding:11px 18px;border-radius:999px;font-size:15px}
  #ed-biblioteca-det .bib-abas button.on{background:#6d28d9;color:#fff;border-color:#8b5cf6}
  #ed-biblioteca-det input[type=search]{width:100%;box-sizing:border-box;padding:12px 14px;border-radius:14px;font-size:16px}
  #ed-biblioteca-det .bib-grade{display:grid;grid-template-columns:repeat(auto-fill,minmax(215px,1fr));gap:10px;margin:12px 0}
  #ed-biblioteca-det .bib-card{text-align:left;padding:13px 15px;border-radius:16px;font-size:14.5px;line-height:1.35;white-space:normal;height:100%}
  #ed-biblioteca-det .bib-card b{display:block;font-size:15.5px;margin:0 0 3px}
  #ed-biblioteca-det .bib-card small{margin:3px 0 0}
  #ed-biblioteca-det .bib-card .bib-gancho{display:block;font-size:16px;font-weight:700;margin:5px 0}
  #ed-biblioteca-det .bib-ponto{display:inline-block;width:14px;height:14px;border-radius:50%;vertical-align:-2px;margin-right:6px;border:2px solid rgba(255,255,255,.7)}
  #ed-biblioteca-det .bib-fonte-ex{display:block;font-size:23px;line-height:1.25;margin:5px 0}
  #ed-biblioteca-det .bib-acoes{display:flex;gap:8px;flex-wrap:wrap;margin-top:9px}
  #ed-biblioteca-det .bib-acoes button{padding:9px 15px;border-radius:12px;font-size:14.5px}
  #ed-biblioteca-det .bib-vazio{padding:18px;text-align:center;color:var(--mute,#9a98ad)}`;
  document.head.appendChild(bibCss);

  function gavetaBiblioteca() {
    let g = document.getElementById('ed-biblioteca-det');
    if (g) return g;
    g = document.createElement('div');
    g.id = 'ed-biblioteca-det';
    g.setAttribute('role', 'dialog');
    g.setAttribute('aria-label', 'Biblioteca pronta');
    document.body.appendChild(g);
    g.addEventListener('click', cliqueBiblioteca);
    g.addEventListener('input', e => {
      if (e.target.id === 'bib-busca') { bibBusca = e.target.value; desenharBibLista(); }
    });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && g.classList.contains('aberto')) fecharBiblioteca();
    });
    return g;
  }
  function abrirBiblioteca(aba) {
    if (aba) { bibAba = aba; bibBusca = ''; }
    const g = gavetaBiblioteca();
    g.innerHTML = `
      <div class="gaveta-cabecalho"><h3>Biblioteca pronta</h3>
        <button type="button" class="sec gaveta-x" data-bib="fechar" title="Fechar" aria-label="Fechar">✕</button></div>
      <small>Modelos pros seus públicos, fontes que já vêm no Windows, sons gerados
      no próprio Painel (sem direitos de terceiros) e elementos desenhados aqui.
      Um clique aplica — e tudo continua editável. Nada pirata, nada de milhares:
      é uma biblioteca boa e honesta, do tamanho do seu trabalho.</small>
      <input type="search" id="bib-busca" placeholder="Procurar… (ex.: gestante, cupom, pet, calma, selo, verdana)"
        value="${esc(bibBusca)}" aria-label="Procurar na biblioteca">
      <div class="bib-abas" role="tablist">
        ${[['modelos', '1 · Modelos'], ['fontes', '2 · Fontes'], ['sons', '3 · Sons'],
           ['elementos', '4 · Elementos']].map(([k, r]) =>
          `<button type="button" class="sec${bibAba === k ? ' on' : ''}" data-bib-aba="${k}">${r}</button>`).join('')}
      </div>
      <div id="bib-lista"></div>`;
    g.classList.add('aberto');
    const b = document.querySelector('[data-barra="biblioteca"]');
    if (b) b.classList.add('aceso');
    desenharBibLista();
    if (bibAba === 'sons') carregarSonsBib();
  }
  function fecharBiblioteca() {
    const g = document.getElementById('ed-biblioteca-det');
    if (g) g.classList.remove('aberto');
    const b = document.querySelector('[data-barra="biblioteca"]');
    if (b) b.classList.remove('aceso');
    if (segPreview) segPreview.pause();
  }
  function bibFiltra(texto) {
    const t = bibNorm(bibBusca).trim();
    return !t || bibNorm(texto).includes(t);
  }
  function desenharBibLista() {
    const caixa = document.getElementById('bib-lista');
    if (!caixa) return;
    document.querySelectorAll('[data-bib-aba]').forEach(b =>
      b.classList.toggle('on', b.dataset.bibAba === bibAba));
    if (bibAba === 'modelos') {
      const lista = MODELOS_BIB.filter(m => bibFiltra(m.join(' ')));
      caixa.innerHTML = `<small>${lista.length} de ${MODELOS_BIB.length} modelos · gancho nos primeiros 4s,
        legenda em 3 tempos e fechamento calmo. Aplicar preenche o modelo 10s (Produto)
        e o estilo do Editor — você confere as fotos e só então cria o vídeo.</small>
        <div class="bib-grade">${lista.map(m => `
          <button type="button" class="sec bib-card" data-bib-modelo="${m[0]}">
            <b>${esc(m[3])}</b><small>${esc(m[1])} · ${esc(m[2])}</small>
            <span class="bib-gancho" style="color:${m[9]}">“${esc(m[4])}”</span>
            <small><span class="bib-ponto" style="background:${m[9]}"></span>${RITMOS_BIB[m[10]].rotulo}
            · fonte ${esc(nomeFonteBib(m[11]))} · som e elemento junto</small>
            <small>Legendas: ${esc(m[5])} → ${esc(m[6])} → ${esc(m[7])}</small>
          </button>`).join('') || '<p class="bib-vazio">Nada com esse nome. Tente “gestante”, “cupom” ou “pet”.</p>'}</div>`;
    } else if (bibAba === 'fontes') {
      const lista = FONTES_BIB.filter(f => bibFiltra(f.join(' ')));
      caixa.innerHTML = `<small>${lista.length} fontes que já vêm no Windows deste PC — usadas aqui,
        sem baixar de site duvidoso e sem redistribuir. Aplicar muda a legenda, o texto
        selecionado e os próximos textos. A prévia e o vídeo final usam a mesma fonte.</small>
        <div class="bib-grade">${lista.map(f => `
          <button type="button" class="sec bib-card" data-bib-fonte="${f[0]}">
            <b>${esc(f[1])}${E.estiloLeg.fonte === f[0] ? ' ✓ em uso' : ''}</b>
            <span class="bib-fonte-ex" style="font-family:${f[2]}">Veja de perto, sem pressa 123</span>
            <small>${esc(f[3])}</small>
          </button>`).join('') || '<p class="bib-vazio">Nenhuma fonte com esse nome.</p>'}</div>`;
    } else if (bibAba === 'elementos') {
      const lista = ELEMENTOS_BIB.filter(e => bibFiltra(e.join(' ')));
      caixa.innerHTML = `<small>${lista.length} elementos desenhados no Painel (setas, selos, moldura,
        balões, patinha) — além das formas que já existiam. Um clique põe no cursor como
        camada editável: texto, cor, tamanho, posição e tempo no inspetor.</small>
        <div class="bib-grade">${lista.map(e => `
          <button type="button" class="sec bib-card" data-bib-elemento="${e[0]}">
            <b><span class="bib-ponto" style="background:${e[5]}"></span>${esc(e[1])}</b>
            ${e[4] ? `<span class="bib-gancho">${esc(e[4])}</span>` : ''}
            <small>${esc(e[10])}</small>
          </button>`).join('') || '<p class="bib-vazio">Nenhum elemento com esse nome. Tente “selo” ou “seta”.</p>'}</div>`;
    } else {
      desenharSonsBib(caixa);
    }
  }
  async function carregarSonsBib() {
    const r = await api('/api/musicas-seguras');
    bibSons = (r && !r.erro) ? r : {seguras: [], faltam: []};
    if (bibAba === 'sons') desenharBibLista();
  }
  function desenharSonsBib(caixa) {
    if (!bibSons) { caixa.innerHTML = '<p class="bib-vazio">Carregando os sons…</p>'; return; }
    const volClima = {calma: 22, alegre: 28, 'confiança': 24, pet: 26, casa: 22,
      oferta: 26, drone: 20};
    const prontas = (bibSons.seguras || []).filter(f =>
      bibFiltra([f.rotulo, f.clima, f.nome].join(' ')));
    const faltam = (bibSons.faltam || []).filter(f =>
      bibFiltra([f.rotulo, f.clima, f.nome].join(' ')));
    caixa.innerHTML = `<small>${(bibSons.seguras || []).length} faixas prontas de
      ${bibSons.total_esperadas || (bibSons.seguras || []).length} · ambientes gerados no próprio
      Painel, sem direitos de terceiros. Ao usar, o volume entra baixinho e o
      auto-ducking (baixar quando tem voz) liga junto.</small>
      ${(bibSons.faltam || []).length ? `<div class="bib-acoes">
        <button type="button" data-bib="gerar-sons">Gerar as ${(bibSons.faltam || []).length} faixas que faltam (cerca de 2 minutos)</button>
        <small>Geradas aqui no PC, uma vez só, na pasta das músicas seguras.</small></div>` : ''}
      <div class="bib-grade">${prontas.map(f => `
        <div class="bib-card" style="border:2px solid var(--line,#2a2838);border-radius:16px">
          <b>♪ ${esc(f.rotulo)}</b><small>${esc(f.clima || 'calma')} · ${esc(f.origem_texto)}</small>
          <div class="bib-acoes">
            <button type="button" class="sec" data-seg-ouvir="${esc(f.nome)}">Ouvir</button>
            <button type="button" class="sec" data-seg-usar="${esc(f.nome)}"
              data-seg-vol="${volClima[f.clima] || 25}">${f.nome === E.musica ? 'Escolhida ✓' : 'Usar esta'}</button>
          </div></div>`).join('')}
        ${faltam.map(f => `
        <div class="bib-card" style="border:2px dashed var(--line,#2a2838);border-radius:16px;opacity:.75">
          <b>♪ ${esc(f.rotulo)}</b><small>${esc(f.clima || 'calma')} · ainda não gerada — use o botão acima</small>
        </div>`).join('')}
        ${!prontas.length && !faltam.length ? '<p class="bib-vazio">Nenhum som com esse nome. Tente “calma”, “alegre” ou “pet”.</p>' : ''}
      </div>`;
  }
  async function aplicarModeloBib(id) {
    const m = modeloBib(id);
    if (!m) return;
    E.modeloBib = id;
    E.fontePadrao = m[11];
    Object.assign(E.estiloLeg, {fonte: m[11], cor: '#ffffff', contorno: '#000000',
      caixa: true, cor_caixa: '#000000', op_caixa: 55, negrito: true, anim: 'fade'});
    E.audioCfg.ducking = true;
    if (!E.audioCfg.duck_nivel) E.audioCfg.duck_nivel = 'medio';
    E.produto = {...(E.produto || {}), publi: true, avaliacao: true, cor: true};
    fecharBiblioteca();
    await abrirProduto('modelo');
    const por = (campo, valor) => {
      const e = document.getElementById(campo);
      if (e) { e.value = valor; e.dispatchEvent(new Event('input', {bubbles: true})); }
    };
    por('prod-gancho', m[4]); por('prod-fecho', m[8]);
    por('prod-leg1', m[5]); por('prod-leg2', m[6]); por('prod-leg3', m[7]);
    const sel = document.getElementById('prod-musica');
    let somOk = false;
    if (sel) {
      if (![...sel.options].some(o => o.value === m[12])) {
        const r = await api('/api/musicas-seguras');
        const achou = r && (r.seguras || []).some(f => f.nome === m[12]);
        if (achou) sel.add(new Option(m[12], m[12]));
      }
      somOk = [...sel.options].some(o => o.value === m[12]);
      if (somOk) sel.value = m[12];
    }
    const legenda = [m[4] + '.', m[5] + '.', m[6] + '.', m[7] + '.',
      'Antes de comprar, confira as avaliações de quem já comprou e a cor e o item com atenção.',
      'Você tem 7 dias para devolver se não servir.', '#publi'].join('\n');
    por('prod-legenda-txt', legenda);
    const avisoModelo = document.getElementById('prod-modelo-bib');
    if (avisoModelo) avisoModelo.textContent =
      'Modelo da biblioteca: ' + m[3] + ' (' + m[1] + ' · ' + m[2] + ') · ritmo ' +
      RITMOS_BIB[m[10]].rotulo + ' · fonte ' + nomeFonteBib(m[11]) +
      (somOk ? ' · som do modelo escolhido' :
        ' · o som do modelo ainda não foi gerado (Biblioteca → Sons → Gerar)') +
      ' · elemento junto ao criar. Tudo editável abaixo.';
    sincEstilo(); confirmar();
    aviso('Modelo “' + m[3] + '” aplicado ao modelo 10s: confira as fotos reais e crie o vídeo. Textos, fonte, ritmo e som já entraram — tudo editável.');
  }
  function aplicarFonteBib(id) {
    E.fontePadrao = id;
    E.estiloLeg.fonte = id;
    const c = E.camadas[E.selCam];
    if (c && ['texto', 'balao', 'forma'].includes(c.tipo)) c.fonte = id;
    sincEstilo(); renderLegendas(); renderCamadas(); confirmar();
    desenharBibLista();
    aviso('Fonte ' + nomeFonteBib(id) + ' em uso na legenda' +
      (c && ['texto', 'balao', 'forma'].includes(c.tipo) ? ' e na camada selecionada' : '') +
      ' — prévia e vídeo final iguais.');
  }
  function aplicarElementoBib(id) {
    const e = elementoBib(id);
    if (!e) return;
    if (!E.segs.length)
      return aviso('Coloque um clipe na linha do tempo primeiro (ou crie o vídeo de produto 10s) — o elemento entra no cursor.', true);
    if (!podeEditar('camadas')) return;
    const t0 = clamp(E.t, 0, Math.max(0, total() - 0.5));
    const c = {id: ++E.n, tipo: e[2], faixa: 'camadas', t0,
      dur: Math.max(0.5, Math.min(e[9], total() - t0)),
      entrada: 'pop', saida: 'fade', opac: 100, x: 50, y: 50, sem: false,
      texto: e[4], tam: e[8], cor_texto: e[6], enche: e[5], contorno: '#ffffff',
      espessura: 4, redondo: 40, pos: e[7], fonte: E.fontePadrao || 'arial'};
    if (e[2] === 'forma') c.forma = e[3]; else c.ponta = e[3];
    E.camadas.push(c);
    E.selCam = E.camadas.length - 1; E.selLeg = -1; E.selMus = false; E.selAj = -1;
    fecharBiblioteca();
    tudo();
    aviso('Elemento “' + e[1] + '” no cursor, como camada editável: texto, cor, tamanho e tempo no inspetor. Ctrl+Z desfaz.');
  }
  async function cliqueBiblioteca(ev) {
    const aba = ev.target.closest && ev.target.closest('[data-bib-aba]');
    if (aba) {
      bibAba = aba.dataset.bibAba; bibBusca = '';
      const busca = document.getElementById('bib-busca');
      if (busca) busca.value = '';
      desenharBibLista();
      if (bibAba === 'sons') carregarSonsBib();
      return;
    }
    const modelo = ev.target.closest && ev.target.closest('[data-bib-modelo]');
    if (modelo) return aplicarModeloBib(modelo.dataset.bibModelo);
    const fonte = ev.target.closest && ev.target.closest('[data-bib-fonte]');
    if (fonte) return aplicarFonteBib(fonte.dataset.bibFonte);
    const elemento = ev.target.closest && ev.target.closest('[data-bib-elemento]');
    if (elemento) return aplicarElementoBib(elemento.dataset.bibElemento);
    const acao = ev.target.closest && ev.target.closest('[data-bib]');
    if (!acao) return;
    if (acao.dataset.bib === 'fechar') return fecharBiblioteca();
    if (acao.dataset.bib === 'gerar-sons') {
      acao.disabled = true;
      acao.textContent = 'Gerando as faixas aqui no PC… cerca de 2 minutos';
      const r = await api('/api/musicas-seguras/gerar', {method: 'POST',
        headers: {'Content-Type': 'application/json'}, body: '{}'});
      if (r.erro) {
        acao.disabled = false;
        return aviso('Não deu para gerar: ' + r.erro, true);
      }
      bibSons = r.faixas || bibSons;
      const l = await api('/api/musicas');
      if (el.mus) {
        el.mus.innerHTML = '<option value="">Sem áudio</option>' +
          (Array.isArray(l) ? l : []).map(n =>
            `<option value="${esc(n)}">${esc(n)}</option>`).join('');
        el.mus.value = E.musica || '';
      }
      desenharBibLista();
      aviso('Faixas seguras prontas, sem direitos de terceiros. Toque em “Usar esta”.');
    }
  }
  /* botao BIBLIOTECA na barra do Editor, antes de FERRAMENTAS */
  function montarBotaoBiblioteca() {
    const barra = document.getElementById('barra-capcut');
    if (!barra || barra.querySelector('[data-barra="biblioteca"]')) return;
    const b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('data-barra', 'biblioteca');
    b.title = 'Modelos, fontes, sons e elementos prontos — um clique aplica';
    b.innerHTML = '<span class="ic"><svg viewBox="0 0 24 24" fill="none" ' +
      'stroke="#c4b5fd" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V4a2 2 0 0 0-2-2H6.5A2.5 2.5 0 0 0 4 4.5z"/>' +
      '<path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5" fill="rgba(232,121,249,.30)"/></svg></span>BIBLIOTECA PRONTA';
    b.addEventListener('click', e => {
      e.preventDefault(); e.stopPropagation();
      const g = document.getElementById('ed-biblioteca-det');
      if (g && g.classList.contains('aberto')) fecharBiblioteca();
      else abrirBiblioteca();
    });
    const ferr = barra.querySelector('[data-barra="ferramentas"]');
    if (ferr) barra.insertBefore(b, ferr); else barra.appendChild(b);
  }
  montarBotaoBiblioteca();
  new MutationObserver(montarBotaoBiblioteca)
    .observe(document.body, {childList: true, subtree: true});


  window.PainelEditor = {
    abrirBiblioteca,
    fecharBiblioteca,
    abrirProduto,
    abrirNeural,
    fecharNeural,
    fecharProduto,
    abrirTransicao,
    fecharTransicao,
    abrirAudio,
    fecharAudio,
    importado,
    novaCamada,
    adicionarCamadaAlpha,
    prepararAcabamento,
    trechoSelecionado: () => {
      const s = E.segs[E.sel];
      return s ? {clip: s.clip, ini: s.ini, fim: s.fim, indice: E.sel, total: E.segs.length} : null;
    },
    adicionarAposSelecionado: async nome => {
      const r = await api('/api/editor/info?n=' + encodeURIComponent(nome));
      if (r.erro || !r.dur) { aviso('O clipe novo foi gerado, mas não consegui lê-lo: ' + nome, true); return false; }
      E.info[nome] = r;
      const onde = E.sel >= 0 ? E.sel + 1 : E.segs.length;
      E.segs.splice(onde, 0, {clip: nome, ini: 0, fim: r.dur, vel: 1, trans: 'corte', trans_dur: 0.5, ...FX0});
      E.sel = onde; E.selCam = -1; E.selLeg = -1; E.selMus = false;
      carregarClipes(); tudo();
      aviso('Clipe novo na linha do tempo, logo depois do original: ' + nome + ' (Ctrl+Z desfaz)');
      return true;
    },
    montarLongo: async (status) => {
      const pedacos = (status && status.pedacos || []).filter(p => p.estado === 'pronto' && p.arquivo);
      if (!pedacos.length) { aviso('Nenhum pedaço pronto para pôr na linha do tempo.', true); return false; }
      const segs = [];
      for (let i = 0; i < pedacos.length; i++) {
        const m = await infoClip(pedacos[i].arquivo);
        if (!m || !m.dur) { aviso('Não consegui ler o pedaço ' + pedacos[i].i + '.', true); return false; }
        segs.push({clip: pedacos[i].arquivo, ini: 0, fim: m.dur, vel: 1,
          trans: i === 0 ? 'corte' : 'fade', trans_dur: 0.4, ...FX0});
      }
      const legendas = pedacos.filter(p => p.legenda).map(p => ({
        ini: +p.ini || 0, fim: +p.fim || ((+p.ini || 0) + (+p.dur || 5)), texto: p.legenda}));
      const novo = {...estado(), segs, legendas, camadas: [],
        marcadores: [{t: 4, cor: '#f43f5e', nota: 'fim do gancho (4s)'}],
        entrada: null, saida: null, aspecto: '9:16', modo: 'borrar',
        produto: {...E.produto, ia: status.modo === 'pixverse'}};
      await aplicar(novo, true);
      const ed = document.getElementById('editor-card');
      if (ed) ed.scrollIntoView({behavior: 'smooth', block: 'start'});
      aviso('Vídeo longo na linha do tempo: ' + segs.length + ' pedaço(s), transição e legendas. Ctrl+Z volta ao anterior.');
      return true;
    },
    linhaDoTempo: acaoLinha => {
      if (acaoLinha === 'marcador') addMarcador();
      else if (acaoLinha === 'entrada') marcarInOut('entrada');
      else if (acaoLinha === 'saida') marcarInOut('saida');
      else if (acaoLinha === 'ajuste') novaAjuste();
      else if (acaoLinha === 'zoom') zoomAjustar();
      else if (acaoLinha === 'cortar-inout') cortarInOut();
      else if (acaoLinha === 'snap') { E.snap = !E.snap; aplicarFaixas(); confirmar();
        aviso('Aderência (snap) ' + (E.snap ? 'ligada.' : 'desligada.')); }
      else if (acaoLinha === 'ripple') { E.ripple = !E.ripple; aplicarFaixas(); confirmar();
        aviso('Ripple ' + (E.ripple ? 'ligado.' : 'desligado.')); }
      else if (acaoLinha === 'lift') acao('lift');
      else if (acaoLinha === 'fundo' || acaoLinha === 'melhorar') {
        renderInsp();
        const b = el.insp.querySelector('[data-tratar-trecho="' + acaoLinha + '"], [data-tratar="' + acaoLinha + '"]');
        if (b) { b.click(); el.insp.scrollIntoView({behavior: 'smooth', block: 'center'}); }
        else aviso('Clique num trecho, PiP ou foto primeiro — o botão mora no painel dele.', true);
        return;
      }
      else if (acaoLinha === 'faixas') { const f = document.getElementById('ed-faixas');
        if (f) f.scrollIntoView({behavior: 'smooth', block: 'center'}); return; }
      const l = document.getElementById('ed-linha');
      if (l) l.scrollIntoView({behavior: 'smooth', block: 'center'});
    },
    adicionarEfeito3D: async (nome, faixa) => {
      if (!E.segs.length) { aviso('Efeito 3D guardado na pasta de clipes (' + nome + '). Coloque um clipe na linha do tempo e ponha ele pela gaveta Efeitos 3D.', true); return false; }
      const m = await infoClip(nome);
      if (!m || !m.dur) { aviso('Efeito renderizado, mas não consegui lê-lo: ' + nome, true); return false; }
      const [W, H] = TAM[E.aspecto], s = Math.min(W, H) / 1080;
      const c = {id: ++E.n, tipo: 'pip', faixa: faixa === 'v3' ? 'v3' : 'v2',
        t0: clamp(E.t, 0, Math.max(0, total() - 0.5)), dur: m.dur,
        entrada: 'fade', saida: 'fade', opac: 100, x: 50, y: 50, sem: false,
        clip: nome, ini: 0, fim: m.dur, vel: 1, tam: Math.round(W / s),
        redondo: 0, contorno: '#ffffff', espessura: 0, pos: 'centro', som: false, vol: 100};
      c.dur = Math.max(0.3, Math.min(m.dur, total() - c.t0)); c.fim = c.dur;
      E.camadas.push(c); E.selCam = E.camadas.length - 1; E.selAj = -1; E.selA3 = -1;
      tudo();
      return true;
    },
    totalCamadas: () => E.camadas.length,
    temTimeline: () => E.segs.length > 0
  };

  let iniciado = false;
  const abrir = () => { if (det.open && !iniciado) { iniciado = true; montar(); } };
  det.addEventListener('toggle', abrir);
  abrir();
})();

