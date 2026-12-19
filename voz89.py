"""Lote 89 (Etapa 3): voz — legenda pela voz, limpeza antes/depois e
narracao gerada local.

Tudo neste PC, sem custo escondido:
- Legenda pela voz: se ja houver um transcritor local COM modelo ja baixado
  (Whisper), ele transcreve; nada e baixado nem instalado aqui. Sem isso,
  o caminho honesto e colar o texto falado (ou importar .srt, que ja existe)
  e o Painel sincroniza o texto pelas pausas reais da gravacao.
- Limpeza: gera um arquivo NOVO tratado (ruido, pausa longa, voz, volume
  parelho) para ouvir antes/depois; o original nunca e tocado.
- Narracao gerada: voz do proprio Windows (SAPI), rotulada "voz gerada",
  sem custo e sem clonar a voz de ninguem. Voz de IA com a chave da
  Etapa 2 fica como estrutura: nada e chamado nem cobrado sem clique e
  confirmacao da pessoa.
Os dados ficam nas pastas do Painel e podem ser apagados na tela.
"""
import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
import time

SEM_JANELA = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_cache_estado = None


def _rodar(args, timeout=180):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", stdin=subprocess.DEVNULL,
                          creationflags=SEM_JANELA, timeout=timeout)


def _duracao(caminho):
    try:
        r = _rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                    "-of", "csv=p=0", caminho], timeout=30)
        return max(0.0, float((r.stdout or "0").strip() or 0))
    except Exception:
        return 0.0


# ---------------- o que ja existe neste PC (sem instalar nada) ----------------
def _modelo_whisper_local():
    """Modelo Whisper ja baixado? So usa se ja estiver no PC (nunca baixa)."""
    candidatos = [os.path.join(os.path.expanduser("~"), ".cache", "whisper")]
    for pasta in candidatos:
        try:
            for nome in sorted(os.listdir(pasta)):
                if nome.lower().endswith(".pt"):
                    return os.path.join(pasta, nome)
        except OSError:
            pass
    return ""


def _modelo_faster_local():
    """Modelo faster-whisper ja no PC (pasta modelos, lote 102).

    So usa se ja estiver baixado aqui; nunca baixa nada sozinho.
    Devolve a pasta do modelo (com model.bin) ou "".
    """
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modelos")
    try:
        for nome in sorted(os.listdir(base)):
            pasta = os.path.join(base, nome)
            if (nome.startswith("faster-whisper")
                    and os.path.isfile(os.path.join(pasta, "model.bin"))):
                return pasta
    except OSError:
        pass
    return ""


_modelo_faster = None


def _transcrever_faster(caminho, desloc=0.0):
    """Transcreve neste PC com faster-whisper (int8, CPU).

    O audio e decodificado pelo ffmpeg que o Painel ja usa (16 kHz
    mono), entao nao depende de biblioteca de audio extra. Medido no
    i7: cerca de 12 s por minuto de audio com o modelo base.
    """
    global _modelo_faster
    pasta = _modelo_faster_local()
    if not pasta:
        return {"erro": "sem transcritor local neste PC"}
    try:
        import numpy as np
        from faster_whisper import WhisperModel
    except Exception:
        return {"erro": "sem transcritor local neste PC"}
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", caminho, "-ac", "1", "-ar", "16000",
         "-f", "f32le", "-"],
        capture_output=True, stdin=subprocess.DEVNULL,
        creationflags=SEM_JANELA, timeout=300)
    x = np.frombuffer(r.stdout, dtype=np.float32).copy()
    if x.size < 16000:
        return {"erro": "a transcrição local não devolveu texto"}
    try:
        if _modelo_faster is None:
            _modelo_faster = WhisperModel(pasta, device="cpu",
                                          compute_type="int8")
        segs, _info = _modelo_faster.transcribe(
            x, language="pt", beam_size=1, vad_filter=True)
        brutos = [(float(s.start), float(s.end), s.text.strip())
                  for s in segs if s.text.strip()]
    except Exception as e:
        return {"erro": "a transcrição local falhou: " + str(e)[-120:]}
    legendas = []
    for ini, fim, texto in brutos:
        frases = _frases(texto) or [texto]
        pesos = [max(len(f), 10) for f in frases]
        soma = sum(pesos) or 1
        cursor = ini
        for frase, peso in zip(frases, pesos):
            span = max(0.7, (fim - ini) * peso / soma)
            legendas.append({"ini": round(desloc + cursor, 2),
                             "fim": round(desloc + min(fim, cursor + span)
                                          if cursor + span < fim else
                                          desloc + cursor + span, 2),
                             "texto": frase})
            cursor += span
    if not legendas:
        return {"erro": "a transcrição local não devolveu texto"}
    nome = os.path.basename(pasta).replace("faster-whisper-", "")
    return {"legendas": legendas[:200],
            "origem": "transcrição local da voz neste PC (Whisper %s, "
                      "sem custo) — confira o texto" % nome}


def _vozes_windows():
    if os.name != "nt":
        return []
    script = ("Add-Type -AssemblyName System.Speech; "
              "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
              "$s.GetInstalledVoices() | ForEach-Object { $_.VoiceInfo.Name + '|' + $_.VoiceInfo.Culture.Name }")
    try:
        r = _rodar(["powershell", "-NoProfile", "-Command", script], timeout=30)
        vozes = []
        for linha in (r.stdout or "").splitlines():
            nome, _, cultura = linha.strip().partition("|")
            if nome:
                vozes.append({"nome": nome, "cultura": cultura})
        return vozes
    except Exception:
        return []


def estado():
    global _cache_estado
    if _cache_estado is not None:
        return _cache_estado
    modelo = _modelo_whisper_local()
    tem_whisper = bool(shutil.which("whisper")) or bool(
        importlib.util.find_spec("whisper")) if True else False
    tem_faster = bool(importlib.util.find_spec("faster_whisper")
                      and _modelo_faster_local())
    vozes = _vozes_windows()
    pt = [v for v in vozes if v["cultura"].lower().startswith("pt")]
    transcricao = bool(tem_faster or (modelo and tem_whisper))
    _cache_estado = {
        "transcricao_local": transcricao,
        "transcricao_resumo": (
            "Transcrição local pronta neste PC (modelo Whisper já aqui, "
            "sem baixar nem cobrar): deixe o texto vazio e a legenda nasce "
            "da própria voz, cerca de 12 segundos por minuto de áudio. "
            "Confira o texto depois — ele fica editável."
            if transcricao else
            "Neste PC ainda não há transcritor local com modelo baixado, e o "
            "Painel não baixa modelo gigante nem cobra nada. Caminho que "
            "funciona hoje: cole o texto que você falou e o Painel encaixa "
            "cada frase nas pausas da gravação — ou importe um .srt pronto."),
        "vozes_windows": vozes,
        "voz_pt": bool(pt),
        "narracao_resumo": (
            "Voz gerada do próprio Windows, sem custo. É uma voz de robô "
            "rotulada como gerada — não é a sua voz clonada."
            if vozes else
            "Nenhuma voz do Windows encontrada neste PC para gerar narração."),
    }
    return _cache_estado


# ---------------- pausas reais da gravacao ----------------
def trechos_de_fala(caminho, dur=None):
    """Trechos com fala [(ini, fim)] pelo silencedetect do ffmpeg."""
    dur = dur or _duracao(caminho)
    if dur <= 0:
        return []
    try:
        r = _rodar(["ffmpeg", "-i", caminho, "-vn", "-af",
                    "silencedetect=noise=-38dB:d=0.35", "-f", "null", "-"],
                   timeout=120)
    except Exception:
        return [(0.0, dur)]
    inicios = [float(x) for x in re.findall(r"silence_start:\s*([\d.]+)", r.stderr)]
    fins = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", r.stderr)]
    trechos, cursor = [], 0.0
    for i, ini_sil in enumerate(inicios):
        fim_sil = fins[i] if i < len(fins) else dur
        if ini_sil > cursor + 0.15:
            trechos.append((round(cursor, 3), round(min(ini_sil, dur), 3)))
        cursor = max(cursor, fim_sil)
    if cursor < dur - 0.1:
        trechos.append((round(cursor, 3), round(dur, 3)))
    return trechos or [(0.0, round(dur, 3))]


def _frases(texto):
    """Uma legenda por linha; sem linhas, separa por frase e corta as longas."""
    linhas = [l.strip() for l in str(texto or "").splitlines() if l.strip()]
    if len(linhas) <= 1:
        bruto = linhas[0] if linhas else ""
        linhas = [f.strip() for f in re.split(r"(?<=[.!?…])\s+", bruto) if f.strip()]
    frases = []
    for linha in linhas:
        while len(linha) > 84:  # legenda 45+: curta, no maximo ~2 linhas na tela
            corte = linha.rfind(" ", 0, 84)
            if corte < 30:
                corte = 84
            frases.append(linha[:corte].strip())
            linha = linha[corte:].strip()
        if linha:
            frases.append(linha)
    return frases[:200]


def sincronizar_texto(texto, caminho, desloc=0.0):
    """Encaixa o texto falado nas pausas: cada frase ocupa fala de verdade,
    na proporcao do tamanho dela. Devolve [{ini, fim, texto}] editavel."""
    frases = _frases(texto)
    if not frases:
        return {"erro": "Cole o texto que foi falado (uma frase por linha fica melhor)."}
    dur = _duracao(caminho)
    trechos = trechos_de_fala(caminho, dur)
    fala_total = sum(f - i for i, f in trechos) or dur
    pesos = [max(len(f), 10) for f in frases]
    soma = sum(pesos)
    # posicao em "tempo de fala" -> tempo real do audio
    def real(t_fala):
        resto = t_fala
        for ini, fim in trechos:
            if resto <= fim - ini:
                return ini + resto
            resto -= fim - ini
        return trechos[-1][1]
    legendas, cursor = [], 0.0
    for frase, peso in zip(frases, pesos):
        span = fala_total * peso / soma
        ini = real(cursor)
        fim = real(min(fala_total, cursor + span))
        cursor += span
        if fim - ini < 0.7:
            fim = ini + 0.7
        legendas.append({"ini": round(desloc + ini, 2),
                         "fim": round(desloc + fim, 2), "texto": frase})
    return {"legendas": legendas, "origem": "texto colado, encaixado nas pausas da voz"}


def transcrever_local(caminho, desloc=0.0):
    """So roda com modelo ja no PC. Sem modelo: erro honesto, sem baixar nada."""
    r = _transcrever_faster(caminho, desloc)
    if not r.get("erro"):
        return r
    modelo = _modelo_whisper_local()
    if not modelo:
        return {"erro": "sem transcritor local neste PC"}
    exe = shutil.which("whisper")
    if not exe:
        return {"erro": "sem transcritor local neste PC"}
    nome_modelo = os.path.splitext(os.path.basename(modelo))[0]
    with tempfile.TemporaryDirectory() as tmp:
        try:
            r = _rodar([exe, caminho, "--model", nome_modelo, "--language", "pt",
                        "--output_format", "srt", "--output_dir", tmp,
                        "--fp16", "False"], timeout=900)
        except Exception as e:
            return {"erro": "a transcrição local falhou: " + str(e)[-120:]}
        srt = ""
        for nome in os.listdir(tmp):
            if nome.lower().endswith(".srt"):
                srt = open(os.path.join(tmp, nome), encoding="utf-8",
                           errors="replace").read()
        if r.returncode != 0 or not srt:
            return {"erro": "a transcrição local não devolveu texto"}
    legendas = []
    for bloco in re.split(r"\n\s*\n", srt.replace("\r", "")):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", bloco)
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        ini = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        fim = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        texto = " ".join(bloco[m.end():].split())
        if texto:
            legendas.append({"ini": round(desloc + ini, 2),
                             "fim": round(desloc + max(fim, ini + 0.7), 2),
                             "texto": texto})
    if not legendas:
        return {"erro": "a transcrição local não devolveu texto"}
    return {"legendas": legendas[:200], "origem": "transcrição local da voz (neste PC)"}


def legenda_da_voz(caminho, texto="", desloc=0.0):
    if str(texto or "").strip():
        return sincronizar_texto(texto, caminho, desloc)
    r = transcrever_local(caminho, desloc)
    if r.get("erro"):
        return {"erro": ("Cole o texto que você falou na caixa acima e toque de "
                         "novo — o Painel encaixa cada frase nas pausas. " +
                         estado()["transcricao_resumo"])}
    return r


# ---------------- limpeza antes/depois (original preservado) ----------------
def _volume_medio(caminho):
    try:
        r = _rodar(["ffmpeg", "-i", caminho, "-vn", "-af", "volumedetect",
                    "-f", "null", "-"], timeout=60)
        m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", r.stderr)
        return float(m.group(1)) if m else None
    except Exception:
        return None


def limpar_previa(caminho, pasta_destino, cfg_bruta):
    """Gera <nome>-limpo.mp3 novo com os tratamentos marcados na gaveta
    (mesma cadeia do Compartilhar, via editor.py). Original intocado."""
    import editor as ed
    cfg = ed._audio_cfg(cfg_bruta if isinstance(cfg_bruta, dict) else {})
    dur = _duracao(caminho)
    if dur <= 0:
        return {"erro": "não consegui ler esse áudio"}
    cadeia = list(ed._cadeia_limpeza(cfg))
    trechos = [(0.0, dur)]
    if cfg["silencio"]:
        trechos = ed._trechos_sem_pausa_longa(
            caminho, 0.0, dur, cfg["silencio_de"], cfg["silencio_para"],
            limpeza=cadeia)
    resto = list(ed._cadeia_voz_resto(cfg))
    if cfg["loudness"]:
        resto.append("loudnorm=I=-16:TP=-1.5:LRA=11")
    base = os.path.splitext(os.path.basename(caminho))[0]
    nome = "%s-limpo-%s.mp3" % (re.sub(r"[^\w\- ]", "", base)[:60] or "audio",
                                time.strftime("%H%M%S"))
    destino = os.path.join(pasta_destino, nome)
    if len(trechos) == 1 and trechos[0] == (0.0, dur):
        filtros = cadeia + resto
        args = ["ffmpeg", "-y", "-i", caminho, "-vn"]
        if filtros:
            args += ["-af", ",".join(filtros)]
        args += ["-codec:a", "libmp3lame", "-q:a", "2", destino]
    else:
        partes, rotulos = [], []
        for i, (ini, fim) in enumerate(trechos):
            cadeia_i = [f"atrim=start={ini:.3f}:end={fim:.3f}",
                        "asetpts=PTS-STARTPTS"] + cadeia
            partes.append("[0:a]%s[a%d]" % (",".join(cadeia_i), i))
            rotulos.append("[a%d]" % i)
        grafo = ";".join(partes) + ";" + "".join(rotulos) + \
            "concat=n=%d:v=0:a=1[cat]" % len(trechos)
        if resto:
            grafo += ";[cat]%s[aout]" % ",".join(resto)
            saida = "[aout]"
        else:
            saida = "[cat]"
        args = ["ffmpeg", "-y", "-i", caminho, "-vn", "-filter_complex", grafo,
                "-map", saida, "-codec:a", "libmp3lame", "-q:a", "2", destino]
    try:
        r = _rodar(args, timeout=300)
    except Exception as e:
        return {"erro": "a limpeza falhou: " + str(e)[-120:]}
    if r.returncode != 0 or not os.path.isfile(destino):
        return {"erro": "a limpeza falhou neste áudio"}
    return {"nome": nome, "dur_antes": round(dur, 1),
            "dur_depois": round(_duracao(destino), 1),
            "volume_antes": _volume_medio(caminho),
            "volume_depois": _volume_medio(destino)}


# ---------------- narracao gerada (voz do Windows, sem custo) ----------------
def narrar_windows(texto, pasta_destino, voz="", velocidade=0):
    texto = str(texto or "").strip()[:2000]
    if len(texto) < 3:
        return {"erro": "Escreva o texto da narração primeiro."}
    vozes = _vozes_windows()
    if not vozes:
        return {"erro": estado()["narracao_resumo"]}
    nomes = [v["nome"] for v in vozes]
    escolhida = voz if voz in nomes else ""
    if not escolhida:
        pt = [v["nome"] for v in vozes if v["cultura"].lower().startswith("pt")]
        escolhida = pt[0] if pt else nomes[0]
    try:
        rate = max(-3, min(3, int(velocidade)))
    except Exception:
        rate = 0
    nome = "voz-gerada-%s.mp3" % time.strftime("%Y%m%d-%H%M%S")
    destino = os.path.join(pasta_destino, nome)
    with tempfile.TemporaryDirectory() as tmp:
        txt = os.path.join(tmp, "texto.txt")
        wav = os.path.join(tmp, "voz.wav")
        with open(txt, "w", encoding="utf-8") as f:
            f.write(texto)
        def q(p):
            return "'" + p.replace("'", "''") + "'"
        script = (
            "Add-Type -AssemblyName System.Speech; "
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "try { $s.SelectVoice(%s) } catch {}; "
            "$s.Rate = %d; "
            "$s.SetOutputToWaveFile(%s); "
            "$s.Speak([IO.File]::ReadAllText(%s, [Text.Encoding]::UTF8)); "
            "$s.Dispose()" % (q(escolhida), rate, q(wav), q(txt)))
        try:
            r = _rodar(["powershell", "-NoProfile", "-Command", script], timeout=300)
        except Exception as e:
            return {"erro": "a voz do Windows falhou: " + str(e)[-120:]}
        if r.returncode != 0 or not os.path.isfile(wav):
            return {"erro": "a voz do Windows não gerou o áudio"}
        r2 = _rodar(["ffmpeg", "-y", "-i", wav, "-vn", "-codec:a",
                     "libmp3lame", "-q:a", "2", destino], timeout=120)
        if r2.returncode != 0 or not os.path.isfile(destino):
            return {"erro": "não consegui converter a narração gerada"}
    return {"nome": nome, "voz": escolhida, "dur": round(_duracao(destino), 1),
            "rotulo": "voz gerada (Windows), sem custo — não é a sua voz"}


def apagar_gerado(pasta, nome):
    """Apaga so arquivo gerado por esta etapa (limpo/voz-gerada), na pasta certa."""
    nome = os.path.basename(str(nome or ""))
    if not re.match(r"^.+(-limpo-\d{6}|voz-gerada-\d{8}-\d{6})\.mp3$", nome):
        return {"erro": "só apago arquivos gerados aqui (limpo / voz gerada)"}
    caminho = os.path.join(pasta, nome)
    try:
        os.remove(caminho)
        return {"ok": True, "apagado": nome}
    except OSError:
        return {"erro": "não achei esse arquivo para apagar"}
