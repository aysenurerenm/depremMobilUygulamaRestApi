from rest_framework import viewsets
from .models import *
from .serializers import *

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
    serializer_class = AlanSerializer

class UrunViewSet(viewsets.ModelViewSet):
    queryset = Urunler.objects.all()
    serializer_class = UrunSerializer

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

@csrf_exempt
def login_control(request):
    if request.method == 'POST':
        try:
            # Gelen veriyi oku
            data = json.loads(request.body)
            
            # Debug: Gelen veriyi Django terminalinde görmek için (Hata çözmede yardımcı olur)
            print(f"--- Gelen Giriş İsteği: {data} ---")
            
            gelen_tc = data.get('tc')
            gelen_sifre = data.get('sifre')

            # Boş veri kontrolü
            if not gelen_tc or not gelen_sifre:
                return JsonResponse({'status': 'error', 'message': 'TC veya Şifre eksik'}, status=400)

            # Veritabanı sorgusu
            user = Kullanici.objects.get(TC=gelen_tc)
            
            if user.Sifre == gelen_sifre:
                return JsonResponse({
                    'status': 'success', 
                    'message': 'Giriş Başarılı',
                    'ad': user.Ad, # İsteğe bağlı: Kullanıcı adını gönderin
                    'soyad': user.Soyad
                })
            else:
                return JsonResponse({'status': 'error', 'message': 'Şifre Hatalı'}, status=401)
        
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Geçersiz JSON formatı'}, status=400)
        except Kullanici.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Kullanıcı Bulunamadı'}, status=404)
        except Exception as e:
            print(f"Sunucu Hatası: {str(e)}")
            return JsonResponse({'status': 'error', 'message': 'Sunucu hatası oluştu'}, status=500)
            
    return JsonResponse({'status': 'error', 'message': 'Sadece POST isteği kabul edilir'}, status=405)