from attrs import field
from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import check_password
import json

# Modelleri ve Serializer'ları tek bir yerden güvenlice al
from .models import *
from .serializers import * 

# Eğer CitizenInfoSerializer hatası alırsan, serializers.py'da tanımlı olduğundan emin ol


class IhtiyacViewSet(viewsets.ModelViewSet):
    queryset = Ihtiyac.objects.all()
    serializer_class = IhtiyacSerializer

class DepoViewSet(viewsets.ModelViewSet):
    queryset = Depo.objects.all()
    serializer_class = DepoSerializer

class AracViewSet(viewsets.ModelViewSet):
    queryset = Arac.objects.all()
    serializer_class = AracSerializer



class AlanViewSet(viewsets.ModelViewSet):
    queryset = ToplanmaAlanlari.objects.all()
    serializer_class = ToplanmaAlanlariSerializer

class UrunViewSet(viewsets.ModelViewSet):
    queryset = Urunler.objects.all()
    serializer_class = UrunlerSerializer

class KullaniciViewSet(viewsets.ModelViewSet):
    queryset = Kullanici.objects.all()
    serializer_class = KullaniciSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.hashers import check_password
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.hashers import check_password
from .models import Kullanici # Kendi model yoluna göre düzenle
class MobileLoginAPIView(APIView):
    def post(self, request):

        identifier = (request.data.get("tc") or "").strip()
        password = request.data.get("sifre") or ""

        if not identifier or not password:
            return Response({
                "status": "error",
                "message": "TC/Email ve şifre boş bırakılamaz."
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Kullanıcıyı bul
            user = Kullanici.objects.filter(email=identifier).first()

            if user is None and identifier.isdigit():
                user = Kullanici.objects.filter(TC=identifier).first()

            if user is None:
                return Response({
                    "status": "error",
                    "message": "Kullanıcı bulunamadı."
                }, status=status.HTTP_404_NOT_FOUND)

            # 🔥 KRİTİK FIX: şifre NULL veya boş mu kontrol et
            if not user.Sifre:
                return Response({
                    "status": "error",
                    "message": "Kullanıcının şifresi sistemde yok."
                }, status=status.HTTP_400_BAD_REQUEST)

            # 🔥 KRİTİK FIX: güvenli password check
            try:
                is_valid = check_password(password, user.Sifre)
            except Exception as e:
                print("CHECK PASSWORD ERROR:", str(e))
                return Response({
                    "status": "error",
                    "message": "Şifre doğrulama hatası"
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            if not is_valid:
                return Response({
                    "status": "error",
                    "message": "Şifre hatalı."
                }, status=status.HTTP_400_BAD_REQUEST)

            return Response({
                "status": "success",
                "message": "Giriş Başarılı",
                "kullaniciID": user.kullaniciID,
                "ad": user.Ad,
                "soyad": user.Soyad,
                "rolID": user.rolID_id
            }, status=status.HTTP_200_OK)

        except Exception as e:
            print("LOGIN ERROR:", str(e))
            return Response({
                "status": "error",
                "message": "Server error"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# views.py (Django)
from django.http import JsonResponse
from .models import Kullanici
from django.views.decorators.csrf import csrf_exempt # CSRF muafiyeti için
import json

import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Kullanici
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import check_password # Şifre kontrolü için gerekli
from .models import Kullanici

@csrf_exempt
def login_control(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            gelen_tc = data.get('tc')
            gelen_sifre = data.get('sifre')

            # 1. Kullanıcıyı TC ile bul
            user = Kullanici.objects.get(TC=gelen_tc)
            
            # 2. Şifreyi check_password ile kontrol et
            # check_password(gelen_duz_sifre, vt_deki_hashli_sifre)
            if check_password(gelen_sifre, user.Sifre):
                return JsonResponse({
                    'status': 'success', 
                    'message': f'Hoş geldin {user.Ad} {user.Soyad}',
                    'ad': user.Ad,
                    'soyad': user.Soyad,
                    'rolID': user.rolID_id,  # ForeignKey'in ID'sini çeker
                    'kullaniciID': user.kullaniciID 
                })
            else:
                # Şifre uyuşmazsa
                return JsonResponse({'status': 'error', 'message': 'Şifre Hatalı'}, status=401)
        
        except Kullanici.DoesNotExist:
            # TC bulunamazsa
            return JsonResponse({'status': 'error', 'message': 'Kullanıcı Bulunamadı'}, status=404)
        except Exception as e:
            # Diğer hatalar
            return JsonResponse({'status': 'error', 'message': 'Bir hata oluştu'}, status=500)

    return JsonResponse({'status': 'error', 'message': 'Sadece POST metodu desteklenir'}, status=405)

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Kullanici
from .serializers import CitizenInfoSerializer

@api_view(['GET'])
def get_citizen_details(request, pk):
    try:
        # Kotlin'den gelen 'id' ile veritabanında kullaniciID'yi sorguluyoruz
        kullanici = Kullanici.objects.get(kullaniciID=pk)
        serializer = CitizenInfoSerializer(kullanici)
        return Response(serializer.data)
    except Kullanici.DoesNotExist:
        return Response({"error": "Kullanıcı bulunamadı"}, status=404)

@api_view(['GET'])
def family_detailss(request, pk):
    yakınlar=KullaniciYakinView.objects.filter(kullanici_id=pk)
    serializer=KullaniciYakinSerializer(yakınlar,many=True)
    return Response(serializer.data)

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Kullanici
from django.utils import timezone # Zaman damgası için

"""@api_view(['POST'])
def update_status(request, pk):
    try:
        user = Kullanici.objects.get(kullaniciID=pk)
        new_status = request.data.get("status")

        if not new_status:
            return Response({"error": "status gerekli"}, status=400)

        user.kullaniciDurum = new_status
        
        # 1. SEÇENEK: Tarihi sunucu saatiyle otomatik güncelle (En güvenlisi)
        user.durumGuncellemeZamani = timezone.now() # Sunucu saatini al
        
        user.save(update_fields=['kullaniciDurum', 'durumGuncellemeZamani'])

        # Tarihi okunabilir formata çevir (Örn: 10/05/2026 18:22)
        formatted_date = user.durumGuncellemeZamani.strftime("%d/%m/%Y %H:%M")

        return Response({
            "message": "Durum ve zaman güncellendi",
            "new_status": new_status,
            "last_update": formatted_date
        })

    except Kullanici.DoesNotExist:
        return Response({"error": "Kullanıcı bulunamadı"}, status=404)"""

from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone
from .models import Kullanici, Bildirim # Bildirim modelini de import etmeyi unutma

# views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone
from .models import Kullanici, KullaniciDurumBildirim # Yeni modeli import ettik

@api_view(['POST'])
def update_status(request, pk):
    """
    Butona basıldığında çalışır. Kullanıcının durumunu günceller 
    ve yeni bağımsız tabloya yakınları için acil durum kayıtları yazar.
    """
    try:
        # 1. Butona basan kullanıcıyı bul ve durumunu kaydet
        user = Kullanici.objects.get(kullaniciID=pk)
        new_status = request.data.get("status")

        if not new_status:
            return Response({"error": "status gerekli"}, status=400)

        user.kullaniciDurum = new_status
        user.durumGuncellemeZamani = timezone.now()
        user.save(update_fields=['kullaniciDurum', 'durumGuncellemeZamani'])

        # 2. Bildirim metinlerini hazırla
        is_danger = (new_status == "DANGER")
        unvan = "TEHLİKEDE!" if is_danger else "GÜVENDE"
        bildirim_metni = f"{user.Ad} {user.Soyad} şu an {unvan} olduğunu bildirdi."

        # 3. TERS SORGU: Bu kullanıcıyı yakınlar listesine (yakinID array) eklemiş olan diğer insanları bul
        beni_ekleyenler = Kullanici.objects.filter(yakinID__contains=[int(pk)]).exclude(kullaniciID=pk)

        # 4. YENI AYRI TABLOYA YAZMA:
        # Sosyal bildirim tablosuna dokunmadan, sadece acil durum tablosuna kayıt atıyoruz
        for yakin_kisi in beni_ekleyenler:
            KullaniciDurumBildirim.objects.create(
                gonderen=user,       # Nesne olarak atıyoruz, Django arka planda gonderen_id'yi bağlar
                alici=yakin_kisi,    # Alacak olan yakının nesnesi
                durum=new_status,    # SAFE veya DANGER
                mesaj=bildirim_metni,
                gosterildi_mi=False
            )

        formatted_date = user.durumGuncellemeZamani.strftime("%d/%m/%Y %H:%M")
        return Response({
            "status": "success",
            "message": "Durum guncellendi ve acil durum bildirimi yeni tabloya kaydedildi.",
            "new_status": new_status,
            "last_update": formatted_date
        }, status=200)

    except Kullanici.DoesNotExist:
        return Response({"error": "Kullanıcı bulunamadı"}, status=404)
    except Exception as e:
        print("ACİL DURUM TABLOSUNA YAZMA HATASI:", str(e))
        return Response({"error": str(e)}, status=500)
@csrf_exempt  # <--- Bu satırı ekle
@api_view(['POST'])
def update_location(request, pk):
    try:
        user = Kullanici.objects.get(kullaniciID=pk)

        new_lat = request.data.get("enlem")
        new_lon = request.data.get("boylam")

        if new_lat is None or new_lon is None:
            return Response({"error": "enlem ve boylam gerekli"}, status=400)

        user.enlem = new_lat
        user.boylam = new_lon
        user.save(update_fields=['enlem', 'boylam'])

        return Response({
            "message": "Konum güncellendi",
            "new_enlem": new_lat,
            "new_boylam": new_lon
        })

    except Kullanici.DoesNotExist:
        return Response({"error": "Kullanıcı bulunamadı"}, status=404)
@csrf_exempt
@api_view(['POST'])
def yakinEkle(request, pk):
    try:
        user = Kullanici.objects.get(kullaniciID=pk) # Giriş yapan kullanıcı (Örn: 55)
        yakin_tc = request.data.get("yakin_tc")
        
        if not yakin_tc:
            return Response({"error": "TC gerekli"}, status=400)

        yakin_kisi = Kullanici.objects.filter(TC=yakin_tc).first()
        if not yakin_kisi:
            return Response({"error": "Kullanıcı bulunamadı"}, status=404)

        # HATA ÖNLEME: yakinlar sütunu None ise boş liste yap
        if user.yakinID is None:
            user.yakinID = []
        
        # Tip dönüşümü (Emin olmak için)
        yakin_id = int(yakin_kisi.kullaniciID)

        if yakin_id in user.yakinID:
            return Response({"message": "Zaten ekli"}, status=200)

        # Ekleme işlemi
        user.yakinID.append(yakin_id)
        
        # save() sırasında zorunlu alan hatası almamak için sadece yakinlar'ı güncelle
        user.save(update_fields=['yakinID'])

        # =========================================================================
        # 🔔 OTOMATİK BİLDİRİM TETİKLEYİCİ (TEST SİHRETTİ)
        # =========================================================================
        # Sen birini eklediğinde, o eklediğin kişi (yakin_kisi) otomatik olarak 
        # veritabanına "Ben (yakin_kisi) seni (user) ekledim" diye taze bir bildirim bırakıyor.
        # Böylece döngü kuruluyor; tetiklenen Worker bu kaydı yakalayıp ekrana basacak!
        Bildirim.objects.create(
            ekleyen_id=user.kullaniciID,         # Bildirimi başlatan: Giriş yapan kişi (a b)
            eklenen_id=yakin_kisi.kullaniciID,   # Bildirimi alacak hedef: T.C.'si girilen kişi
            ekleyen_ad=user.Ad,                  # Bildirimde görünecek ad: Giriş yapanın adı
            ekleyen_soyad=user.Soyad,            # Bildirimde görünecek soyad: Giriş yapanın soyadı
            gosterildi_mi=False
        )
        # =========================================================================

        return Response({
            "message": "Başarılı",
            "eklenen_yakin": {"ad": yakin_kisi.Ad, "soyad": yakin_kisi.Soyad}
        })

    except Exception as e:
        # 500 hatasının gerçek sebebini terminalde görmek için:
        print(f"HATA DETAYI: {e}") 
        return Response({"error": str(e)}, status=500)
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Kullanici, ToplanmaAlanlari, ViewAlanYetkilileri
from .serializers import ToplanmaAlaniSerializer, AlanYetkilisiSerializer

@api_view(['GET'])
def toplanmaAlanim(request, pk):
    try:
        # Kullanıcıyı bul
        kullanici_obj = Kullanici.objects.get(kullaniciID=pk)
        
        alan_id = kullanici_obj.alanID_id
        # Verileri çek
        alanlar_queryset = ToplanmaAlanlari.objects.filter(alanID=alan_id)
        yetkililer_queryset = ViewAlanYetkilileri.objects.filter(alanID=alan_id)
        
        # Serializer ile veriyi dönüştür
        alan_serializer = ToplanmaAlaniSerializer(alanlar_queryset, many=True)
        yetkili_serializer = AlanYetkilisiSerializer(yetkililer_queryset, many=True)
        print(yetkili_serializer.data)
        return Response({
            "alanlar": alan_serializer.data,
            "yetkililer": yetkili_serializer.data
        }, status=200)
        
    except Kullanici.DoesNotExist:
        return Response({"error": "Kullanıcı bulunamadı"}, status=404)
    except Exception as e:
        return Response({"error": str(e)}, status=500)
    
from django.contrib.auth.hashers import make_password  
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.hashers import make_password
from .serializers import KullaniciSerializer
from .models import Rol
from django.db import IntegrityError
@api_view(['POST'])
def register_api(request):
    serializer = KullaniciKayitSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            # 1. Veritabanına dokunmadan önce hazırlıkları yapalım
            varsayilan_rol = Rol.objects.get(rolID=1)
            raw_password = serializer.validated_data.get('Sifre')
            
            if not raw_password:
                return Response({"error": "Şifre alanı boş olamaz."}, status=status.HTTP_400_BAD_REQUEST)

            # 2. KRİTİK NOKTA: serializer.save() YERİNE Nesneyi Manuel Oluşturuyoruz
            # Bu işlem veritabanına hemen kayıt atmaz, sadece Python nesnesi oluşturur.
            user = Kullanici(**serializer.validated_data)

            # 3. Eksik alanları (Rol ve Hashlenmiş Şifre) üzerine ekleyelim
            user.Sifre = make_password(raw_password)
            user.rolID = varsayilan_rol 

            # 4. ŞİMDİ veritabanına tek seferde gönderiyoruz (Hata almaz çünkü rol dolu)
            user.save()
            
            return Response({
                "status": "success",
                "message": "Kullanıcı başarıyla oluşturuldu.",
                "kullaniciID": user.kullaniciID
            }, status=status.HTTP_201_CREATED)

        except Rol.DoesNotExist:
            return Response({"error": "Sistemde varsayılan rol (ID=1) bulunamadı."}, status=500)
       
        except IntegrityError as e:
            error_msg = str(e).lower()
            if "tc" in error_msg:
                final_error = "Bu TC Kimlik numarası zaten kayıtlı."
            elif "email" in error_msg:
                final_error = "Bu E-posta adresi zaten kullanılıyor."
            elif "telefon" in error_msg:
                final_error = "Bu telefon numarası zaten sistemde mevcut."
            else:
                final_error = "Girdiğiniz bilgilerden bazıları zaten kullanımda."
            print(final_error)
            return Response({"error": final_error}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            # Genel bir hata yakalarsan teknik detay verme, kullanıcıya nazik ol
            return Response({"error": "Sistemde bir hata oluştu, lütfen daha sonra tekrar deneyin."}, status=500)
    
import logging
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from .models import ToplanmaAlanlari, Urunler, Ihtiyac

logger = logging.getLogger(__name__)

@csrf_exempt
@api_view(['POST'])
def toplanmaAlaninaİhtiyacEkle(request, pk):
    if request.method == 'POST':
        try:
            data = request.data
            urun_id = data.get('urunID')
            miktar = data.get('ihtiyacmiktar')
            """durum = data.get('Bekliyor')"""

            if not urun_id or not miktar:
                return JsonResponse({'status': 'error', 'message': 'urunID ve ihtiyaç miktarı zorunludur'}, status=400)

            # 1. Alan ve Ürün var mı diye kontrol ediyoruz
            alan = ToplanmaAlanlari.objects.get(alanID=pk)
            urun = Urunler.objects.get(urunID=urun_id)

            # 2. 🎯 DOĞRUDAN YENİ SATIR OLUŞTURMA
            # get_or_create yerine doğrudan .create() kullanarak her talebi yeni bir satır olarak basıyoruz
            ihtiyac = Ihtiyac.objects.create(
                alanID=alan,
                urunID=urun,
                ihtiyacmiktar=int(miktar),
                ihtiyacdurum="Bekliyor",
                talepZamanı=timezone.now() # Her kaydın zamanı böylece kendi isteğin anı olur
            )

            return JsonResponse({
                'status': 'success', 
                'message': 'Yeni ihtiyaç talebi başarıyla oluşturuldu.'
            }, status=201)

        except ToplanmaAlanlari.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Toplanma alanı bulunamadı'}, status=404)
        except Urunler.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Ürün bulunamadı'}, status=404)
        except Exception as e:
            logger.error(f"İhtiyac Ekleme Hatası: {str(e)}", exc_info=True)
            return JsonResponse({'status': 'error', 'message': f'Sunucu hatası: {str(e)}'}, status=500)

    return JsonResponse({'status': 'error', 'message': 'Sadece POST metodu desteklenir'}, status=405)
def alan_ihtiyaclari(request, pk):
    try:
        alan = ToplanmaAlanlari.objects.get(alanID=pk)
        ihtiyaclar = Ihtiyac.objects.filter(alanID=alan)
        serializer = IhtiyacSerializer(ihtiyaclar, many=True)

        
        return JsonResponse(serializer.data, safe=False)
    except ToplanmaAlanlari.DoesNotExist:
        return JsonResponse({'error': 'Toplanma alanı bulunamadı'}, status=404)
    

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import ToplanmaAlanlari  # Model ismini kendi projenle eşleştir
@csrf_exempt

def get_yetkili_alan(request, citizenId):
    try:
        # 1. Model ismin tam olarak neyse onu yaz (Örn: ToplanmaAlani)
        # 2. 'yetkili_id' yerine 'yetkili' (eğer ForeignKey ise) kullanmayı dene
        alan = ToplanmaAlanlari.objects.get(kullaniciID_id=citizenId)
        
        data = {
            "alanID": alan.alanID, # Android'deki AlanResponse ile uyuşmalı
        }
        return JsonResponse(data, status=200)
        
    except ToplanmaAlanlari.DoesNotExist:
        return JsonResponse({"error": "Alan bulunamadı"}, status=404)
    except Exception as e:
        # BU SATIR ÇOK ÖNEMLİ: Django terminaline hatanın adını basar
        print(f"--- SUNUCU HATASI: {e} ---") 
        return JsonResponse({"error": str(e)}, status=500)

@api_view(['POST'])
def sahaKullaniciKayit(request):

    # Veriyi kopyala
    data = request.data.copy()

    print("GELEN DATA:", data)

    # Boş stringleri None yap
    for key, value in data.items():
        if value == "":
            data[key] = None

    # TC kontrolü
    tc_raw = str(data.get('TC', '')).strip()

    if not tc_raw:
        return Response({
            "error": "TC alanı boş olamaz"
        }, status=400)

    try:
        data['TC'] = int(tc_raw)
        print("TC sayısal olarak geçerli:", data['TC'])
    except ValueError:
        return Response({
            "error": "TC sadece rakamlardan oluşmalıdır"
        }, status=400)

    # Serializer oluştur
    serializer = SahaKullaniciKayitSerializer(data=data)
   
    # VALIDATION
    if serializer.is_valid():
        print("SERIALIZER VALID, KAYDEDİLEN VERİ:", serializer.validated_data)
        try:
            user = serializer.save(
                rolID_id=1,)
            
                
            

            return Response({
                "status": "success",
                "kullaniciID": user.kullaniciID
            }, status=201)

        except Exception as e:

            print("POSTGRESQL HATASI:", str(e))

            return Response({
                "error": str(e)
            }, status=500)

    # is_valid FALSE ise buraya düşer
    print("SERIALIZER ERRORS:", serializer.errors)

    return Response(serializer.errors, status=400)


from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Kullanici

@api_view(['POST', 'PATCH'])
def alanYetkilisiDurumGuncelle(request):
    data = request.data
    tc_no = data.get('TC')
    yeni_durum = data.get('kullaniciDurum')
    yeni_aciklama = data.get('aciklama')

    # 1. TC Kontrolü
    if not tc_no:
        return Response({"error": "Güncelleme için TC numarası gerekli."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        # 2. Kullanıcıyı Bul
        kullanici = Kullanici.objects.get(TC=tc_no)
        
        # 3. Sadece Gelen Alanları Güncelle
        if yeni_durum is not None:
            kullanici.kullaniciDurum = yeni_durum
            
        if yeni_aciklama is not None:
            kullanici.aciklama = yeni_aciklama

        kullanici.save()

        return Response({
            "status": "success",
            "message": f"{tc_no} numaralı kullanıcının durumu güncellendi.",
            "yeni_durum": kullanici.kullaniciDurum
        }, status=status.HTTP_200_OK)

    except Kullanici.DoesNotExist:
        return Response({"error": "Bu TC numarasına ait kullanıcı bulunamadı."}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Kullanici  # Model adınızın doğru olduğunu varsayıyorum

# models.py
from django.db import models
from django.contrib.auth.models import User # Eğer Django'nun kendi User modelini kullanıyorsan


from channels.db import database_sync_to_async # Kullanıyorsan
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Bildirim
@api_view(['GET'])
def yeni_bildirimleri_kontrol_et(request, pk):
    try:
        # Gelen '55' değerini tam sayıya (Integer) çeviriyoruz
        aktif_kullanici_id = int(pk)  
        
        # ❌ HATALI SATIR: yeni_bildirimler = Bildirim.objects.filter(eklenen_tc=aktif_tc, gosterildi_mi=False)
        #       vvvvvvvvvvvvv
        # ✔️ DÜZELTİLEN SATIR: 'eklenen_tc' yerine 'eklenen_id' kullanıyoruz
        yeni_bildirimler = Bildirim.objects.filter(eklenen_id=aktif_kullanici_id, gosterildi_mi=False)
        
        response_data = []
        for bildirim in yeni_bildirimler:
            response_data.append({
                "id": bildirim.ekleyen_id,    # Android tarafında gonderenId olarak okunuyor
                "ekleyenAd": bildirim.ekleyen_ad or "",
                "ekleyenSoyad": bildirim.ekleyen_soyad or ""
            })
        
        # Okundu olarak işaretle
        yeni_bildirimler.update(gosterildi_mi=True)
        
        return Response(response_data, status=200)
        
    except Exception as e:
        print("BİLDİRİM HATASI:", str(e))
        return Response([], status=500)
import requests
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Kullanici

def send_fcm_notification(registration_ids, title, body, sender_id):
    """ Firebase API'sine istek atarak hedef cihazları uyandıran fonksiyon """
    # Firebase Console -> Proje Ayarları -> Bulut Mesajlaşma altındaki Sunucu Anahtarın (Server Key)
    fcm_server_key = "BURAYA_FIREBASE_SERVER_KEY_GELECEK"
    
    headers = {
        'Authorization': f'key={fcm_server_key}',
        'Content-Type': 'application/json',
    }
    
    payload = {
        'registration_ids': registration_ids, # Bildirimin gideceği yakınların token listesi
        'data': { # Arka planda Android'in yakalayacağı veri paketi
            'id': str(sender_id),
            'title': title,
            'body': body,
            'click_action': 'FLUTTER_NOTIFICATION_CLICK' # Android arka plan uyanışı için standart kilit
        },
        'priority': 'high' # Acil durum olduğu için beklemeden, anında iletilmesini dikte eder
    }
    
    response = requests.post('https://fcm.googleapis.com/fcm/send', headers=headers, json=payload)
    return response.status_code

@api_view(['POST'])
def get_durum_guncellemeleri_api(request, pk):
    """ Kullanıcı butona bastığı an tetiklenen ana endpoint """
    try:
        # 1. Butona basan (yardım isteyen) kullanıcıyı bul ve durumunu güncelle
        user = Kullanici.objects.get(kullaniciID=pk)
        new_status = request.data.get("status")
        
        if not new_status:
            return Response({"error": "status gerekli"}, status=400)

        user.kullaniciDurum = new_status
        user.save(update_fields=['kullaniciDurum'])

        # 2. Metinleri hazırla
        is_danger = (new_status == "DANGER")
        unvan = "TEHLİKEDE!" if is_danger else "GÜVENDE"
        bildirim_baslik = "⚠️ ACİL DURUM UYARISI" if is_danger else "✅ GÜVENDE BİLDİRİMİ"
        bildirim_icerik = f"{user.Ad} {user.Soyad} şu an {unvan} olduğunu bildirdi!"

        # 3. TERS SORGU: Bu kullanıcıyı yakınlar listesine (yakinID) eklemiş olan DİĞER kullanıcıları bul
        beni_ekleyenler = Kullanici.objects.filter(yakinID__contains=[int(pk)]).exclude(kullaniciID=pk)
        
        # 4. Bu yakınların cihaz token'larını topla (Sadece token'ı boş olmayanlar)
        hedef_tokenlar = [kisi.fcmToken for kisi in beni_ekleyenler if kisi.fcmToken]

        # 5. Eğer bizi ekleyen birileri varsa Firebase üzerinden onlara anlık push sinyali gönder
        if hedef_tokenlar:
            send_fcm_notification(
                registration_ids=hedef_tokenlar,
                title=bildirim_baslik,
                body=bildirim_icerik,
                sender_id=user.kullaniciID
            )

        return Response({
            "message": "Durum güncellendi ve yakınlara anlık bildirim tetiklendi.",
            "new_status": new_status
        })

    except Kullanici.DoesNotExist:
        return Response({"error": "Kullanıcı bulunamadı"}, status=404)

@api_view(['GET'])
def acil_durum_bildirimlerini_cek(request, pk):
    """
    Android tarafındaki durum kontrol mekanizması için:
    Aktif kullanıcının (alici) henüz görmediği acil durum bildirimlerini listeler.
    """
    try:
        aktif_kullanici_id = int(pk)
        
        # Yeni tabloda alıcısı bu kullanıcı olan ve henüz gösterilmemiş kayıtları bul
        aktif_bildirimler = KullaniciDurumBildirim.objects.filter(
            alici_id=aktif_kullanici_id, 
            gosterildi_mi=False
        ).select_related('gonderen')
        
        response_data = []
        for b in aktif_bildirimler:
            response_data.append({
                "id": str(b.gonderen.kullaniciID),
                "ad": b.gonderen.Ad or "",
                "soyad": b.gonderen.Soyad or "",
                "durum": "Tehlikede" if b.durum == "DANGER" else "Güvende",
                "mesaj": b.mesaj
            })
            
            # Sunumda tekrar tekrar test edebilmek için istersen bu iki satırı yorum satırı yapabilirsin.
            # b.gosterildi_mi = True
            # b.save()
            
        return Response(response_data, status=200)
        
    except Exception as e:
        print("ACİL DURUM BİLDİRİM ÇEKME HATASI:", str(e))
        return Response([], status=500)



from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Depo, DepoUrunler # Model isimlerini kontrol et

class DepoStokAPIView(APIView):
    def get(self, request, kullanici_id): # Parametre olarak artik kullanici_id alıyoruz
        try:
            # 1. Önce bu kullanıcıya zimmetli olan depoyu bul
            depo = Depo.objects.filter(kullaniciID=kullanici_id).first()

            if not depo:
                return Response({
                    "status": "error",
                    "message": "Bu okullanıcıya ait bir depo bulunamadı."
                }, status=status.HTTP_404_NOT_FOUND)
            aktif_sevkiyat_sayisi = Ihtiyac.objects.filter(
                alanID__depoID=depo.depoID,
                ihtiyacdurum__in=['sevkiyatta', 'SEVKIYATTA', 'Yolda']
            ).count()
            # 2. Bu depoya ait stokları getir (select_related ile urun bilgilerini de tek sorguda çekiyoruz)
            stoklar = DepoUrunler.objects.filter(depoID=depo.depoID).select_related('urunID')
            
            urun_listesi = []
            kritik_stok_sayisi = 0
            
            for stok in stoklar:
                # Kritik stok eşiği (İsteğe bağlı olarak bu değeri urun modelinden de çekebilirsin)
                is_critical = (stok.urunMiktar or 0) < 100 
                if is_critical:
                    kritik_stok_sayisi += 1
                
                urun_listesi.append({
                    "urunAd": stok.urunID.urunAd if stok.urunID else "Bilinmeyen Ürün",
                    "miktar": stok.urunMiktar or 0,
                    "birim": "adet", 
                    "kritik": is_critical
                })

            # 3. Yanıtı dön
            return Response({
                "status": "success",
                "depoBilgi": {
                    "depoID": depo.depoID,
                    "depoAd": depo.Ad,
                    
                },
                "ozet": {
                    "toplamKalem": stoklar.count(),
                    "kritikStok": kritik_stok_sayisi,
                    "aktifSevkiyat": aktif_sevkiyat_sayisi
                },
                "urunler": urun_listesi
            }, status=status.HTTP_200_OK)

        except Exception as e:
            print(f"HATA (DepoStok): {str(e)}") # Terminale hata detayını basar
            return Response({
                "status": "error",
                "message": "Sunucu tarafında bir hata oluştu."
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
from .models import AlanIhtiyacListesi # Modellerinde view ismin neyse onu import et
from .models import AlanIhtiyacListesi, Depo, ToplanmaAlanlari # Modellerinizi buraya ekleyin
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Ihtiyac, Depo, ToplanmaAlanlari # Model isimlerini kontrol et

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils.timezone import is_aware

class AlanIhtiyacListView(APIView):
    def get(self, request, kullanici_id):
        try:
            # 1. ADIM: Kullanıcıya bağlı depoyu kontrol et
            depo = Depo.objects.filter(kullaniciID=kullanici_id).only('depoID').first()
            
            if not depo:
                return Response({
                    "status": "error",
                    "message": "Bu kullanıcıya tanımlı bir depo bulunamadı."
                }, status=status.HTTP_404_NOT_FOUND)

            # 2. ADIM: .values() kullanarak sadece gerekli sütunları tek SQL JOIN ile sözlük (dict) olarak çekiyoruz.
            # Bu yöntem RAM şişmesini kesin olarak engeller ve N+1 sorgularını tamamen bitirir.
            ihtiyaclar = Ihtiyac.objects.filter(
                alanID__depoID=depo.depoID,
                ihtiyacdurum='Bekliyor'  # __iexact yerine düz eşleştirme (İndeks dostu)
            ).values(
                'ihtiyacID',
                'alanID__alanID',
                'urunID__urunAd',
                'alanID__ilceAd',
                'alanID__mahalleAdı',
                'ihtiyacmiktar',
                'ihtiyacdurum',
                'talepZamanı',
                'onaylanmaZamanı',
                'tamamlanmaZamanı'
            )[:]  # ⚠️ ÖNERİ: Hala çok büyükse mutlaka bir mantıksal limit (örn. ilk 200) koyun veya Pagination ekleyin.

            # 3. ADIM: Verileri JSON formatına dönüştür
            output = []
            for item in ihtiyaclar:
                output.append({
                    "ihtiyacID": item['ihtiyacID'],
                    "alanID": item['alanID__alanID'],
                    "urunAd": item['urunID__urunAd'],
                    "toplanmaAlani": f"{item['alanID__ilceAd'] or ''} - {item['alanID__mahalleAdı'] or ''}",
                    "miktar": item['ihtiyacmiktar'],
                    "durum": item['ihtiyacdurum'],
                    # values() içinde gelen datetime nesnelerini ISO formatına güvenli şekilde çeviriyoruz
                    "talepZamani": item['talepZamanı'].isoformat() if item['talepZamanı'] else None,
                    "onaylanmaZamani": item['onaylanmaZamanı'].isoformat() if item['onaylanmaZamanı'] else None,
                    "tamamlanmaZamani": item['tamamlanmaZamanı'].isoformat() if item['tamamlanmaZamanı'] else None,
                })

            return Response(output, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                "status": "error",
                "message": f"Sunucu hatası: {str(e)}"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Ihtiyac
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Ihtiyac

from django.views.decorators.csrf import csrf_exempt


from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
import pytz
import math # En üste eklemeyi unutma
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db import transaction
import pytz
from .models import Ihtiyac, Arac, YukKaydi, YardimUlasim, DepoUrunler, Depo

# 📍 İki koordinat arası kuş uçuşu mesafeyi hesaplayan yardımcı fonksiyon
def mesafe_hesapla(lat1, lon1, lat2, lon2):
    # Basit Pisagor (Öklid) uzaklığı - Türkiye içi bölgesel işlemler için yeterli ve çok hızlıdır
    return math.hypot(lat1 - lat2, lon1 - lon2)

@csrf_exempt
def ihtiyac_onayla(request, id):
    if request.method == "POST":
        try:
            with transaction.atomic():
                # 1. İhtiyacı ve Depoyu Bul
                ihtiyac = Ihtiyac.objects.select_related('alanID').get(ihtiyacID=id)
                depo_id = ihtiyac.alanID.depoID_id
                depo = Depo.objects.get(depoID=depo_id)

                # Stok Kontrolü
                stok = DepoUrunler.objects.filter(depoID_id=depo_id, urunID=ihtiyac.urunID).first()
                if not stok or stok.urunMiktar < ihtiyac.ihtiyacmiktar:
                    return JsonResponse({"status": "error", "message": "Depoda bu işlem için yeterli stok bulunmuyor."})

                # 🚀 2. DEPOYA EN YAKIN BOŞ ARACI BULMA ALGORİTMASI
                bekleyen_araclar = Arac.objects.filter(durum__iexact='Beklemede')
                
                if not bekleyen_araclar.exists():
                    return JsonResponse({"status": "error", "message": "Sistemde bekleyen boş araç yok."})

                en_yakin_arac = None
                min_mesafe = float('inf') # Sonsuzdan başlatıyoruz

                for a in bekleyen_araclar:
                    if a.enlem is not None and a.boylam is not None:
                        # Depo ile araç arasındaki mesafeyi ölç
                        mesafe = mesafe_hesapla(depo.enlem, depo.boylam, a.enlem, a.boylam)
                        if mesafe < min_mesafe:
                            min_mesafe = mesafe
                            en_yakin_arac = a

                if not en_yakin_arac:
                    return JsonResponse({"status": "error", "message": "Boş araçların konum bilgisi olmadığı için eşleştirme yapılamadı."})

                # Seçilen aracı değişkene ata
                arac = en_yakin_arac

                # 3. İhtiyacı "Onaylandı" yap ve zamanı kaydet
                tr_tz = pytz.timezone("Europe/Istanbul")
                tr_time = timezone.now().astimezone(tr_tz)
                
                ihtiyac.ihtiyacdurum = "Onaylandı"
                ihtiyac.onaylanmaZamanı = tr_time
                ihtiyac.save()

                # Stoktan düş
                stok.urunMiktar -= ihtiyac.ihtiyacmiktar
                stok.save()

                # 4. Yük Kaydını Oluştur
                yuk = YukKaydi.objects.create(
                    urunID=ihtiyac.urunID,
                    yukMiktar=ihtiyac.ihtiyacmiktar
                )

                # 5. Ulaşım (Transfer) Kaydını Oluştur
                YardimUlasim.objects.create(
                    depoID_id=depo_id,
                    alanID=ihtiyac.alanID,
                    aracID=arac, # 🔥 En yakın aracı atadık!
                    yukID=yuk,
                    durum="sevkiyatta",
                    urunID=ihtiyac.urunID,
                    ihtiyacID=ihtiyac
                )

                # 6. KAPASİTE VE OTOMATİK SEVKİYAT KONTROLÜ
                aktif_ulasimlar = YardimUlasim.objects.filter(aracID=arac, durum="sevkiyatta").select_related('yukID')
                toplam_yuk = sum(u.yukID.yukMiktar for u in aktif_ulasimlar)
                
                mesaj = f"İhtiyaç onaylandı ve depoya en yakın araç olan {arac.plaka}'ya atandı. (Doluluk: {toplam_yuk}/{arac.kapasite})"

                if toplam_yuk >= arac.kapasite:
                    arac.durum = "SEVKIYATTA"
                    arac.depoID_id = depo.depoID # Aracı operasyon süresince bu depoya bağla
                    arac.save()

                    for u in aktif_ulasimlar:
                        u.durum = "SEVKIYATTA"
                        u.save()

                        ilgili_ihtiyac = u.ihtiyacID
                        ilgili_ihtiyac.ihtiyacdurum = "SEVKIYATTA"
                        ilgili_ihtiyac.sevkiyatZamanı = tr_time
                        ilgili_ihtiyac.save()
                    
                    mesaj = f"İhtiyaç onaylandı. En yakın araç ({arac.plaka}) kapasitesini doldurduğu için SEVKİYAT BAŞLATILDI!"

            return JsonResponse({
                "status": "success",
                "message": mesaj,
                "onay_zamani": tr_time.isoformat()
            })

        except Ihtiyac.DoesNotExist:
            return JsonResponse({"status": "error", "message": "Belirtilen ihtiyaç bulunamadı."})
        except Exception as e:
            print(f"ONAYLAMA HATASI: {str(e)}")
            return JsonResponse({"status": "error", "message": f"Sistem Hatası: {str(e)}"})

    return JsonResponse({"status": "error", "message": "Sadece POST işlemi kabul edilir."})
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# Modelinin olduğu dosyadan import ettiğinden emin ol
from .models import SurucuSevkiyatView 

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Depo, SurucuSevkiyatView, Ihtiyac # Gerekli modeller

from rest_framework.views import APIView
from rest_framework.response import Response
# En üste YardimUlasim modelini de import ettiğinden emin ol
from .models import Depo, SurucuSevkiyatView, Ihtiyac, YardimUlasim 

class DepoSevkiyatListView(APIView):
    def get(self, request, kullanici_id):
        try:
            # 1. Kullanıcıya ait depoyu bul
            depo = Depo.objects.filter(kullaniciID=kullanici_id).first()
            if not depo:
                return Response({"status": "error", "message": "Depo bulunamadı"}, status=404)

            # 2. Mevcut SQL View'dan sevkiyatları getir
            sevkiyatlar = SurucuSevkiyatView.objects.filter(depoID=depo.depoID)
            
            output = []
            for item in sevkiyatlar:
                # 🔥 KESİN EŞLEŞTİRME: alanID ile körleme aramak yerine,
                # ulasimID üzerinden doğrudan araca yüklenen spesifik YardimUlasim ve Ihtiyac kaydını buluyoruz.
                yardim = YardimUlasim.objects.filter(ulasimID=item.ulasimid).select_related('ihtiyacID').first()
                
                ihtiyac_verisi = yardim.ihtiyacID if yardim else None

                output.append({
                    "ulasimID": item.ulasimid,
                    "surucuAd": item.surucu_ad,
                    "surucuSoyad": item.surucu_soyad,
                    "telefon": item.surucu_telefon,
                    "plaka": item.plaka,
                    "aracTip": item.aractip,
                    "alanAd": item.alan_adi, 
                    "depoAd": item.depo_adi, 
                    "durum": item.sevkiyat_durumu,
                    
                    # 🔥 İhtiyaç tablosundan anlık çekilen veriler:
                    "miktar": ihtiyac_verisi.ihtiyacmiktar if ihtiyac_verisi else 0,
                    "onaylanmaZamani": ihtiyac_verisi.onaylanmaZamanı.strftime('%d.%m.%Y %H:%M') if ihtiyac_verisi and ihtiyac_verisi.onaylanmaZamanı else "Belirtilmedi",
                    "sevkiyatZamani": ihtiyac_verisi.sevkiyatZamanı.strftime('%d.%m.%Y %H:%M') if ihtiyac_verisi and ihtiyac_verisi.sevkiyatZamanı else "Belirtilmedi"
                })

            return Response(output, status=200)

        except Exception as e:
            # Terminale hatayı bas ki çökerse nedenini bilelim
            print(f"DEPO LİSTE HATASI: {str(e)}")
            return Response({"status": "error", "message": str(e)}, status=500)
        
# views.py
from django.utils import timezone
import pytz

class TamamlananYardimListView(APIView):
    def get(self, request, kullanici_id):
        try:
            depo = Depo.objects.filter(kullaniciID=kullanici_id).first()
            if not depo:
                return Response({"status": "error", "message": "Depo bulunamadı"}, status=404)

            # Tamamlanan ihtiyaçları getir
            ihtiyaclar = Ihtiyac.objects.filter(
                alanID__depoID=depo.depoID,
                ihtiyacdurum="Tamamlandı"
            ).select_related('alanID', 'urunID')

            output = []
            for item in ihtiyaclar:
                # Trigger miktar alanını 0 yaptığı için YukKaydi tablosuna bakıyoruz
                # Eğer YardimUlasim üzerinden YukKaydi'ye bağlıysan o yolu izlemek daha kesin olur
                yuk_detay = YukKaydi.objects.filter(
                    urunID=item.urunID
                ).order_by('-yukID').first() # O ürüne ait en son yük kaydı

                # Eğer yük detayı varsa oradaki miktarı al, yoksa mecburen 0 olan ihtiyacı al
                gosterilecek_miktar = yuk_detay.yukMiktar if yuk_detay else item.ihtiyacmiktar

                output.append({
                    "ihtiyacID": item.ihtiyacID,
                    "alanAd": f"{item.alanID.ilceAd} - {item.alanID.mahalleAdı}",
                    "urunAd": item.urunID.urunAd if item.urunID else "Bilinmiyor",
                    "miktar": gosterilecek_miktar, # Sıfırlanmamış gerçek miktar
                    "durum": item.ihtiyacdurum,
                    "tamamlanmaZamani": item.tamamlanmaZamanı.strftime('%Y-%m-%d %H:%M:%S') if item.tamamlanmaZamanı else None,
                })

            return Response(output, status=200)

        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)
        
@csrf_exempt
def depo_urun_ekle(request):
    if request.method == "POST":
        k_id = request.POST.get('kullaniciID')
        u_id = request.POST.get('urunID')
        miktar = request.POST.get('miktar')

        # Depoyu kullanıcı üzerinden bul
        depo = Depo.objects.filter(kullaniciID=k_id).first()
        
        # Ürün var mı kontrol et, varsa miktarı artır yoksa oluştur
        obj, created = DepoUrunler.objects.get_or_create(
            depoID=depo,
            urunID_id=u_id, # ForeignKey kullanımı için _id takısı
            defaults={'urunMiktar': miktar}
        )
        
        if not created:
            obj.urunMiktar += int(miktar)
            obj.save()
            
        return JsonResponse({"status": "success", "message": "Stok güncellendi"})

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import connection
from .models import Arac, YardimUlasimDetay, SevkiyattaYukler, Depo, ToplanmaAlanlari

class SurucuPanelAPIView(APIView):
    def get(self, request, kullanici_id):
        try:
            # 1. Sürücüye zimmetli aracı bul
            arac = Arac.objects.get(kullaniciID=kullanici_id)
            
            # 2. Aktif Sevkiyat Detaylarını Getir (VIEW kullanıyoruz)
            # Web'deki YardimUlasimDetay modelini filtreliyoruz
            sevkiyat = YardimUlasimDetay.objects.filter(aracID=arac.aracID).first()
            
            if not sevkiyat:
                return Response({
                    "status": "empty",
                    "message": "Üzerinize tanımlı aktif bir sevkiyat bulunamadı."
                }, status=200)

            # 3. Yük Detayları (SevkiyattaYukler VIEW kullanıyoruz)
            yukler_sorgu = SevkiyattaYukler.objects.filter(aracID=arac.aracID)
            yuk_listesi = [{"urunAd": y.urunAd, "miktar": y.yukMiktar} for y in yukler_sorgu]

            # 4. Koordinatları Çek (Harita Navigasyonu İçin)
            depo = Depo.objects.filter(depoID=sevkiyat.depoID).first()
            alan = ToplanmaAlanlari.objects.filter(alanID=sevkiyat.alanID).first()

            # 5. Alan Yetkilileri (SQL ile View'den çekiyoruz)
            alan_yetkilileri = []
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT ad, soyad, telefon, email 
                    FROM view_alan_yetkilileri 
                    WHERE TRIM("Ad") ILIKE TRIM(%s)
                """, [sevkiyat.alanAd])
                columns = [col[0] for col in cursor.description]
                alan_yetkilileri = [dict(zip(columns, row)) for row in cursor.fetchall()]
            depo_yetkilileri = []
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT ad, soyad, telefon, email 
                    FROM depo_yetkilileri 
                    WHERE TRIM("Ad") ILIKE TRIM(%s)
                """, [sevkiyat.depoAd])
                columns = [col[0] for col in cursor.description]
                depo_yetkilileri = [dict(zip(columns, row)) for row in cursor.fetchall()]

            # Tüm veriyi tek bir pakette birleştir
            return Response({
                "status": "success",
                "aracBilgi": {
                    "plaka": arac.plaka,
                    "durum": arac.durum
                },
                "rota": {
                    "kalkis": sevkiyat.depoAd,
                    "varis": sevkiyat.alanAd,
                    "start_lat": depo.enlem if depo else None,
                    "start_lng": depo.boylam if depo else None,
                    "end_lat": alan.enlem if alan else None,
                    "end_lng": alan.boylam if alan else None,
                },
                "yukler": yuk_listesi,
                "yetkililer": alan_yetkilileri,
                "depo_yetkilileri": depo_yetkilileri
            }, status=status.HTTP_200_OK)

        except Arac.DoesNotExist:
            return Response({"status": "error", "message": "Araç kaydı bulunamadı."}, status=404)
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)
from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone
from django.db import transaction
import pytz
from .models import Arac, YardimUlasim, Ihtiyac

from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone
from django.db import transaction
import pytz
from .models import Arac, YardimUlasim

class SevkiyatBaslatAPIView(APIView):
    def post(self, request, kullanici_id):
        try:
            with transaction.atomic():
                # 1. Kullanıcıya ait aracı bul
                arac = Arac.objects.get(kullaniciID=kullanici_id)

                # 🔥 OPTİMİZASYON: select_related ekledik, veritabanını yormadan tüm İhtiyaçları tek seferde hafızaya aldık
                aktif_yardimlar = YardimUlasim.objects.filter(aracID=arac).exclude(durum="Tamamlandı").select_related('ihtiyacID')

                if not aktif_yardimlar.exists():
                    return Response({"error": "Bu araca ait aktif bir sevkiyat bulunamadı."}, status=404)

                tr_tz = pytz.timezone("Europe/Istanbul")
                su_an = timezone.now().astimezone(tr_tz)
                
                guncellenen_ihtiyac_sayisi = 0

                # 3. Araçtaki tüm yükleri döngüye sok
                for yardim in aktif_yardimlar:
                    
                    # 🔥 1. ADIM: Önce İhtiyaç kaydına zamanı basıyoruz (Trigger'ın bizi atlatmasına izin vermiyoruz)
                    ihtiyac = yardim.ihtiyacID
                    if ihtiyac:
                        ihtiyac.ihtiyacdurum = "sevkiyatta"
                        ihtiyac.sevkiyatZamanı = su_an # Şartsız şurtsuz her kayda zamanı vuruyoruz
                        ihtiyac.save()
                        guncellenen_ihtiyac_sayisi += 1

                    # 🔥 2. ADIM: Sonra Ulaşım kaydını güncelliyoruz
                    yardim.durum = "sevkiyatta"
                    yardim.save()

                # 4. Aracın kendi durumunu güncelle
                if arac.durum != "sevkiyatta":
                    arac.durum = "sevkiyatta"
                    arac.save()

                return Response({
                    "message": f"Sevkiyat başarıyla başlatıldı. {guncellenen_ihtiyac_sayisi} adet ihtiyaç yola çıktı.",
                    "durum": "sevkiyatta",
                    "sevkiyatZamanı": su_an.strftime("%Y-%m-%d %H:%M:%S")
                }, status=200)

        except Arac.DoesNotExist:
            return Response({"error": "Bu kullanıcıya tanımlı araç bulunamadı"}, status=404)
        except Exception as e:
            print(f"--- SEVKIYAT BAŞLATMA HATASI: {str(e)} ---") 
            return Response({"error": f"Sunucu hatası: {str(e)}"}, status=500)

from django.db import transaction
import traceback
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.views.decorators.csrf import csrf_exempt
from .models import Arac, YardimUlasim

@csrf_exempt
@api_view(['POST'])
def sevkiyat_tamamla(request, kullanici_id):
    try:
        # transaction.atomic() ile yarıda kesilme riskini önlüyoruz
        with transaction.atomic():
            # 1. Aracı bul
            arac = Arac.objects.filter(kullaniciID=kullanici_id).first()
            if not arac:
                return Response({"status": "error", "message": "Araç bulunamadı."}, status=404)

            # 2. YardimUlasimi tablosundaki TÜM kayıtları bul (.first() YERİNE filter)
            sevkiyatlar = YardimUlasim.objects.filter(
                aracID=arac.aracID, 
                durum__in=["sevkiyatta", "SEVKIYATTA"] # Büyük/küçük harf toleransı
            )

            if not sevkiyatlar.exists():
                return Response({"status": "error", "message": "Bu araca ait aktif sevkiyat bulunamadı."}, status=404)

            su_an = timezone.now()
            tamamlanan_sayisi = 0

            # 3. Araçtaki TÜM yükleri döngüye sok
            for sevkiyat in sevkiyatlar:
                
                # Ulaşım Durumunu Güncelle (Senin Trigger burada uyanıp miktarı düşecek!)
                sevkiyat.durum = "Tamamlandı"
                sevkiyat.save()

                # İhtiyaç Tablosunu Güncelle (Özellikle zamanı basmak için)
                ihtiyac = sevkiyat.ihtiyacID 
                if ihtiyac:
                    ihtiyac.ihtiyacdurum = "Tamamlandı"
                    ihtiyac.tamamlanmaZamanı = su_an
                    ihtiyac.save()
                
                tamamlanan_sayisi += 1

            # 4. Aracı Boşa Çıkar 
            # (DİKKAT: Yeni yük alabilmesi için otomatik atama kurgumuzdaki "BEKLEMEDE" durumuna çektik)
            arac.durum = "Beklemede"
            
            # Eğer depo ile geçici bir bağı varsa (operasyon bittiği için) koparabiliriz
            # arac.depoID = None 
            arac.save()

            return Response({
                "status": "success",
                "message": f"Sevkiyat başarıyla tamamlandı. {tamamlanan_sayisi} adet ihtiyaç teslim edildi.",
                "tamamlanma_zamani": su_an.strftime('%Y-%m-%d %H:%M:%S')
            })

    except Exception as e:
        print("--- DJANGO HATA LOGU ---")
        traceback.print_exc() 
        return Response({
            "status": "error",
            "message": f"Sunucu Hatası: {str(e)}"
        }, status=500)

class TamamlananYardimListSürücüView(APIView):

    def get(self, request, kullanici_id):

        try:

            # Kullanıcının aracı
            arac = Arac.objects.filter(
                kullaniciID=kullanici_id
            ).first()

            if not arac:

                return Response({
                    "status": "error",
                    "message": "Araç bulunamadı"
                }, status=status.HTTP_404_NOT_FOUND)

            # Araca ait tamamlanan sevkiyatlar
            tamamlananlar = VwTamamlananYardimUlasimlari.objects.filter(
                aracID=arac.aracID
            )

            serializer = TamamlananYardimSerializer(
                tamamlananlar,
                many=True
            )

            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        except Exception as e:

            return Response({
                "status": "error",
                "message": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

def tum_urunler(request):
    # Sistemdeki tüm ürünlerin ID ve isimlerini getirir
    urunler = Urunler.objects.all().values('urunID', 'urunAd')
    return JsonResponse(list(urunler), safe=False)