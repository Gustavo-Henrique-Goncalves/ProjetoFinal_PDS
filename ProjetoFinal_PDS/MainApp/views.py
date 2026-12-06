import time
from django.shortcuts import render
from django.http import HttpRequest, HttpResponse
from django.contrib import messages
from . import grafico


def home(request: HttpRequest):
    processado = False
    error_received = False

    if request.method == "POST":
        arquivo = request.FILES.get("arquivo")

        if arquivo is not None:
            nome = arquivo.name.lower()

            if nome.endswith(".wav") or nome.endswith(".mp3"):
                try:
                    grafico.processar_audio(arquivo)
                    processado = True
                except Exception as erro:
                    messages.error(request, f"Erro ao processar o áudio: {erro}")
                    error_received = True
            else:
                messages.error(request, "Erro: Tipo de arquivo inválido")
                error_received = True
        else:
            messages.error(request, "Erro: Nenhum arquivo selecionado")
            error_received = True

    return render(request, "home.html", {
        "processado": processado,
        "ts": int(time.time())
    })


def sobre(request):
    return render(request, "sobre.html")


def servir_arquivo(caminho, tipo_conteudo):
    try:
        with open(caminho, "rb") as f:
            dados = f.read()
        return HttpResponse(dados, content_type=tipo_conteudo)
    except FileNotFoundError:
        return HttpResponse("", status=404)


def img_original(request):
    return servir_arquivo("grafico_original.png", "image/png")


def img_harmonico(request):
    return servir_arquivo("grafico_harmonico.png", "image/png")


def img_percussao(request):
    return servir_arquivo("grafico_percussao.png", "image/png")


def audio_harmonico(request):
    return servir_arquivo("harmonico.wav", "audio/wav")


def audio_percussao(request):
    return servir_arquivo("percussao.wav", "audio/wav")


def espec_original(request):
    return servir_arquivo("espec_original.png", "image/png")


def espec_harmonico(request):
    return servir_arquivo("espec_harmonico.png", "image/png")


def espec_percussao(request):
    return servir_arquivo("espec_percussao.png", "image/png")