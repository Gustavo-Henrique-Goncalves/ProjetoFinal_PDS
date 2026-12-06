import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as mt
import matplotlib.ticker as ticker
import soundfile as sf
import numpy as np
from scipy import signal, ndimage


def processar_audio(arquivo):
    # Lê o áudio em float32 (metade da memória e mais rápido nos filtros)
    x, fs = sf.read(arquivo, dtype="float32")

    # Se o áudio for estéreo, faz a média dos dois canais
    if x.ndim > 1:
        x = np.mean(x, axis=1)

    tamanho_janela = 2048
    sobreposicao = 1536

    # 1. Transforma o sinal do tempo para o espectrograma (STFT)
    f, t_espec, Zxx = signal.stft(x, fs=fs, nperseg=tamanho_janela, noverlap=sobreposicao)
    magnitude = np.abs(Zxx)

    # 2. Comprime a magnitude antes do filtro de mediana
    mag_comprimida = np.sqrt(magnitude)
    H_comp = ndimage.median_filter(mag_comprimida, size=(1, 19))
    P_comp = ndimage.median_filter(mag_comprimida, size=(41, 1))

    H = H_comp ** 2
    P = P_comp ** 2

    # 3. Máscara com limiares independentes para cada faixa
    beta_H = 1.2
    beta_P = 1.65

    raz_H = H / (P + 1e-10)
    raz_P = P / (H + 1e-10)

    energia_total = (H ** 3) + (P ** 3) + 1e-10
    mascara_H = (H ** 3) / energia_total
    mascara_P = (P ** 3) / energia_total

    mascara_H = np.where(raz_H >= beta_H, mascara_H, 0.0)
    mascara_P = np.where(raz_P >= beta_P, mascara_P, 0.0)

    Zxx_harm = Zxx * mascara_H
    Zxx_perc = Zxx * mascara_P

    # 4. Reconstrói os sinais no tempo (ISTFT)
    _, x_harmonico = signal.istft(Zxx_harm, fs=fs, nperseg=tamanho_janela, noverlap=sobreposicao)
    _, x_percussao = signal.istft(Zxx_perc, fs=fs, nperseg=tamanho_janela, noverlap=sobreposicao)

    # Normaliza o volume de saída
    max_h = np.max(np.abs(x_harmonico))
    if max_h > 0:
        x_harmonico = x_harmonico / max_h

    max_p = np.max(np.abs(x_percussao))
    if max_p > 0:
        x_percussao = x_percussao / max_p

    # Salva os dois áudios separados
    sf.write("harmonico.wav", x_harmonico, fs)
    sf.write("percussao.wav", x_percussao, fs)

    # Gera os gráficos no domínio do tempo (com subamostragem visual)
    gerar_grafico(x, fs, "grafico_original.png")
    gerar_grafico(x_harmonico, fs, "grafico_harmonico.png")
    gerar_grafico(x_percussao, fs, "grafico_percussao.png")

    # Gera os espectrogramas (Antes e Depois)
    gerar_espectrograma(f, t_espec, Zxx, "espec_original.png")
    gerar_espectrograma(f, t_espec, Zxx_harm, "espec_harmonico.png")
    gerar_espectrograma(f, t_espec, Zxx_perc, "espec_percussao.png")


def gerar_grafico(x, fs, nome_imagem):
    passo = max(1, len(x) // 15000)
    x_plot = x[::passo]
    t = np.arange(len(x_plot)) * (passo / fs)

    fig, ax = mt.subplots(figsize=(16, 3.5), dpi=100)
    ax.plot(t, x_plot, color="#43b8dc", linewidth=0.8)

    ax.set_xlim(0, t[-1])
    ax.set_xlabel("Tempo (s)", color="#FFFFFF")
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_color("#FFFFFF")
    ax.spines['left'].set_color("#FFFFFF")
    ax.tick_params(colors="#FFFFFF")
    ax.xaxis.set_major_locator(ticker.MaxNLocator(nbins=15))

    fig.savefig(nome_imagem, transparent=True, bbox_inches='tight')
    mt.close(fig)


def gerar_espectrograma(f, t, Zxx, nome_imagem):
    mag = np.abs(Zxx).astype(np.float32)
    mag_db = 20 * np.log10(mag + 1e-10)

    indice_8khz = np.searchsorted(f, 8000)
    mag_db = mag_db[:indice_8khz, :]

    vmax = np.max(mag_db)
    vmin = vmax - 80

    fig, ax = mt.subplots(figsize=(16, 3.5), dpi=100)
    im = ax.imshow(
        mag_db,
        aspect="auto",
        origin="lower",
        extent=[t[0], t[-1], 0, 8000],
        cmap="magma",
        vmin=vmin,
        vmax=vmax
    )

    ax.set_xlim(0, t[-1])
    ax.set_ylabel("Frequência (Hz)", color="#FFFFFF")
    ax.set_xlabel("Tempo (s)", color="#FFFFFF")
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_color("#FFFFFF")
    ax.spines['left'].set_color("#FFFFFF")
    ax.tick_params(colors="#FFFFFF")
    ax.xaxis.set_major_locator(ticker.MaxNLocator(nbins=15))

    cbar = fig.colorbar(im, ax=ax, format="%+2.0f dB")
    cbar.ax.yaxis.set_tick_params(color="#FFFFFF")
    mt.setp(mt.getp(cbar.ax.axes, "yticklabels"), color="#FFFFFF")

    fig.savefig(nome_imagem, transparent=True, bbox_inches='tight')
    mt.close(fig)