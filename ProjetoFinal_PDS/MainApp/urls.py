from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("sobre/", views.sobre, name="sobre"),

    # Rotas das formas de onda (Tempo)
    path("img/original/", views.img_original, name="img_original"),
    path("img/harmonico/", views.img_harmonico, name="img_harmonico"),
    path("img/percussao/", views.img_percussao, name="img_percussao"),

    # Rotas dos espectrogramas (Tempo x Frequência)
    path("espec/original/", views.espec_original, name="espec_original"),
    path("espec/harmonico/", views.espec_harmonico, name="espec_harmonico"),
    path("espec/percussao/", views.espec_percussao, name="espec_percussao"),

    # Rotas dos áudios separados
    path("audio/harmonico/", views.audio_harmonico, name="audio_harmonico"),
    path("audio/percussao/", views.audio_percussao, name="audio_percussao"),
]