from django.urls import path
from fibonacci.views import user_views as views  # Importa o arquivo onde as funções estão de fato escritas

urlpatterns = [
    path('', views.getArtists, name='artists-list'),
    path('<str:pk>/', views.getArtistProfileAndProducts, name='artist-detail-portfolio'),
]