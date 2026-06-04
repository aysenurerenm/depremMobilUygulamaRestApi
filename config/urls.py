"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from . import views
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import *

router = DefaultRouter()
router.register(r'ihtiyaclar', IhtiyacViewSet)
router.register(r'depolar', DepoViewSet)
router.register(r'araclar', AracViewSet)

router.register(r'alanlar', AlanViewSet)
router.register(r'urunler', UrunViewSet)
router.register(r'kullanicilar', KullaniciViewSet)

urlpatterns = [


    path('api/depo-stok/<str:kullanici_id>/', DepoStokAPIView.as_view()),
    path('api/depoalan-ihtiyaclari/<str:kullanici_id>/', AlanIhtiyacListView.as_view(), name='alan-ihtiyaclari'),
    path("api/ihtiyac-onayla/<str:id>/", views.ihtiyac_onayla),
    path("api/depo-sevkiyat/<str:kullanici_id>/", DepoSevkiyatListView.as_view()),
    path('api/sevkiyat-baslat/<str:kullanici_id>/', SevkiyatBaslatAPIView.as_view()),
    path(
    'api/tamamlanan-yardimlar/<str:kullanici_id>/',
    TamamlananYardimListView.as_view()
),
    path('api/depodakiurunler/', views.tum_urunler, name='tum_urunler'),
    path('api/depo-urun-ekle/', views.depo_urun_ekle, name='depo_urun_ekle'),
    # config/urls.py veya uygulamanın urls.py dosyasına:
    path('api/surucu-panel/<str:kullanici_id>/', SurucuPanelAPIView.as_view(), name='surucu-panel-api'),
    path('api/sevkiyat-tamamla/<str:kullanici_id>/', views.sevkiyat_tamamla, name='sevkiyat_tamamla'),
    path('api/tamamlanan-sevkiyatlar/<str:kullanici_id>/',TamamlananYardimListSürücüView.as_view(), name='tamamlanan-sevkiyatlar'), 
    path('api/getDurumGuncellemeleri/<int:pk>/', views.acil_durum_bildirimlerini_cek, name='get_durum_guncellemeleri'),
    
    path('api/yeni_bildirimler/<str:pk>/', views.yeni_bildirimleri_kontrol_et, name='yeni_bildirimler'),
    path('api/alan-yetkilis-durum-guncelle/', views.alanYetkilisiDurumGuncelle, name='alan_yetkilisi_durum_guncelle'),
    path('api/sahaKullaniciKayit/', views.sahaKullaniciKayit, name="saha_kullanici_kayit"),
    # urls.py dosmanda şuna benzer bir satır olmalı:
    path('api/get-yetkili-alan/<int:citizenId>/', views.get_yetkili_alan, name='get_yetkili_alan'),
    path("api/alan-ihtiyaclari/<int:pk>/", views.alan_ihtiyaclari, name="alan_ihtiyaclari"),
    path('api/toplanma-alanina-ihtiyac-ekle/<int:pk>/', views.toplanmaAlaninaİhtiyacEkle, name='toplanma_alani_ihtiyac_ekle'),
    path('api/yakin-ekle/<int:pk>/', views.yakinEkle, name='yakin_ekle'),
    path('api/update-location/<int:pk>/', views.update_location, name='update_location'),
    path('api/register/', views.register_api, name='register'),
    path('api/toplanma-alanim/<int:pk>/', views.toplanmaAlanim),
    path('api/update-status/<int:pk>/', views.update_status),
    path('api/family/<int:pk>/', views.family_detailss),
    path('api/login/', views.login_control, name='mobile_login_api'),
    path('api/', include(router.urls)),
    path('api/citizen/<int:pk>/', views.get_citizen_details, name='citizen-detail'),
]
