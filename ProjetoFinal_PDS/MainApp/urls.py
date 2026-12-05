from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("sobre/", views.sobre, name="sobre"),

    # Rotas dos gráficos
    path("img/original/", views.img_original, name="img_original"),
    path("img/harmonico/", views.img_harmonico, name="img_harmonico"),
    path("img/percussao/", views.img_percussao, name="img_percussao"),

    # Rotas dos áudios separados
    path("audio/harmonico/", views.audio_harmonico, name="audio_harmonico"),
    path("audio/percussao/", views.audio_percussao, name="audio_percussao"),
]