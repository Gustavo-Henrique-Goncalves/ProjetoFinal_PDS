import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as mt
import matplotlib.ticker as ticker
import soundfile as sf
import numpy as np
from scipy import signal, ndimage


def processar_audio(arquivo):
    # Lê o áudio enviado (x = amostras, fs = frequência de amostragem)
    x, fs = sf.read(arquivo)

    # Se o áudio for estéreo, faz a média dos dois canais
    if x.ndim > 1:
        x = np.mean(x, axis=1)

    # Define janela e sobreposição uma única vez para usar igual na STFT e na ISTFT
    tamanho_janela = 2048
    sobreposicao = 1536

    # 1. Transforma o sinal do tempo para o espectrograma (STFT)
    _, _, Zxx = signal.stft(x, fs=fs, nperseg=tamanho_janela, noverlap=sobreposicao)
    magnitude = np.abs(Zxx)

    # 2. Comprime a magnitude (raiz quadrada) antes do filtro de mediana
    # Isso equilibra graves (baixo/bumbo) com médios/agudos (voz/caixa)
    mag_comprimida = np.sqrt(magnitude)

    H_comp = ndimage.median_filter(mag_comprimida, size=(1, 19))
    P_comp = ndimage.median_filter(mag_comprimida, size=(41, 1))

    # Volta para a escala original de magnitude
    H = H_comp ** 2
    P = P_comp ** 2

    # 3. Máscara de Wiener com potência 3 e margem leve para limpar o vazamento
    H_ponderado = H * 1.3
    energia_total = (H_ponderado ** 3) + (P ** 3) + 1e-10
    mascara_H = (H_ponderado ** 3) / energia_total
    mascara_P = (P ** 3) / energia_total

    # 4. Reconstrói os sinais no tempo (ISTFT) usando exatamente os mesmos parâmetros
    _, x_harmonico = signal.istft(Zxx * mascara_H, fs=fs, nperseg=tamanho_janela, noverlap=sobreposicao)
    _, x_percussao = signal.istft(Zxx * mascara_P, fs=fs, nperseg=tamanho_janela, noverlap=sobreposicao)

    # Normaliza o volume de saída mantendo bom ganho
    if np.max(np.abs(x_harmonico)) > 0:
        x_harmonico = x_harmonico / np.max(np.abs(x_harmonico))
    if np.max(np.abs(x_percussao)) > 0:
        x_percussao = x_percussao / np.max(np.abs(x_percussao))

    # Salva os dois áudios separados
    sf.write("harmonico.wav", x_harmonico, fs)
    sf.write("percussao.wav", x_percussao, fs)

    # Gera os três gráficos mantendo o visual que vocês criaram
    gerar_grafico(x, fs, "grafico_original.png")
    gerar_grafico(x_harmonico, fs, "grafico_harmonico.png")
    gerar_grafico(x_percussao, fs, "grafico_percussao.png")


def gerar_grafico(x, fs, nome_imagem):
    n = len(x)
    t = np.arange(n) / fs

    mt.figure(figsize=(20, 4))
    mt.plot(t, x, color="#43b8dc")

    ax = mt.gca()
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_color("#FFFFFF")
    ax.spines['left'].set_color("#FFFFFF")
    ax.tick_params(colors="#FFFFFF")
    ax.xaxis.set_major_locator(ticker.MultipleLocator(5))

    mt.savefig(nome_imagem, transparent=True, bbox_inches='tight')
    mt.close()