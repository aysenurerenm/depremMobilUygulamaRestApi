from rest_framework import serializers
from .models import *

# ======================
# 1. TEMEL TABLOLAR
# ======================

class RolSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rol
        fields = '__all__'

class UrunlerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Urunler
        fields = '__all__'

# ======================
# 2. İLİŞKİLİ (FOREIGN KEY) TABLOLAR
# ======================

class ToplanmaAlanlariSerializer(serializers.ModelSerializer):
    # Depo bilgisini okurken detaylı, yazarken ID bazlı işlem yapabilmek için
    class Meta:
        model = ToplanmaAlanlari
        fields = '__all__'

class KullaniciSerializer(serializers.ModelSerializer):
    # Yazma işlemlerinde hata almamak için slug veya primarykey field kullanılır
    # Okuma işlemlerinde detay görmek isterseniz depth = 1 ekleyebilirsiniz.
    
    class Meta:
        model = Kullanici
        fields = '__all__'
        extra_kwargs = {
            'Sifre': {'write_only': True}, # Şifre dışarı verilmemeli
            
        }

class DepoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Depo
        fields = '__all__'

class DepoUrunlerSerializer(serializers.ModelSerializer):
    class Meta:
        model = DepoUrunler
        fields = '__all__'

# ======================
# 3. LOJİSTİK VE OPERASYON
# ======================

class IhtiyacSerializer(serializers.ModelSerializer):
    # ForeignKey'lerin detaylarını GET isteğinde görmek için:
    # urun_detay = UrunlerSerializer(source='urunID', read_only=True)
    urun_adi = serializers.ReadOnlyField(source='urunID.urunAd')
    class Meta:
        model = Ihtiyac
        fields = ['ihtiyacID', 'ihtiyacmiktar', 'ihtiyacdurum', 'talepZamanı', 'urunID', 'urun_adi', 'alanID',"onaylanmaZamanı","tamamlanmaZamanı"]

class YukKaydiSerializer(serializers.ModelSerializer):
    class Meta:
        model = YukKaydi
        fields = '__all__'

class AracSerializer(serializers.ModelSerializer):
    class Meta:
        model = Arac
        fields = '__all__'

class YardimUlasimSerializer(serializers.ModelSerializer):
    class Meta:
        model = YardimUlasim
        fields = '__all__'

# ======================
# 4. VIEW (READ-ONLY) SERIALIZERS
# ======================
# Bu modeller "managed = False" olduğu için genellikle sadece listeleme (GET) amaçlıdır.

class ToplanmaAlaniIhtiyacVeYardimSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToplanmaAlaniIhtiyacVeYardim
        fields = '__all__'
        read_only_fields = fields # View olduğu için sadece okunabilir

class SurucuSevkiyatViewSerializer(serializers.ModelSerializer):
    class Meta:
        model = SurucuSevkiyatView
        fields = '__all__'

class YardimUlasimDetaySerializer(serializers.ModelSerializer):
    class Meta:
        model = YardimUlasimDetay
        fields = '__all__'

class VwTamamlananYardimUlasimlariSerializer(serializers.ModelSerializer):
    class Meta:
        model = VwTamamlananYardimUlasimlari
        fields = '__all__'

class KullaniciYakinViewSerializer(serializers.ModelSerializer):
    class Meta:
        model = KullaniciYakinView
        fields = '__all__'

class ViewAlanYetkilileriSerializer(serializers.ModelSerializer):
    class Meta:
        model = ViewAlanYetkilileri
        fields = '__all__'

class CitizenInfoSerializer(serializers.ModelSerializer):
    durumGuncellemeZamani = serializers.DateTimeField(format="%d/%m/%Y %H:%M", read_only=True)
    class Meta:
        model = Kullanici
        fields = ['kullaniciID', 'Ad', 'Soyad', 'email', 'telefon', 'TC', 'kullaniciDurum',"durumGuncellemeZamani"]
class KullaniciYakinSerializer(serializers.ModelSerializer):
    yakin_durum_guncelleme_zamani = serializers.DateTimeField(format="%d/%m/%Y %H:%M", read_only=True)
    class Meta:
        model = KullaniciYakinView
        fields = ["kullanici_id", "yakin_id", "yakin_ad", "yakin_soyad", "yakin_durum","yakin_telefon","yakin_aciklama","yakin_durum_guncelleme_zamani"]

# config/serializers.py

from rest_framework import serializers
from .models import ToplanmaAlanlari, ViewAlanYetkilileri

class ToplanmaAlaniSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToplanmaAlanlari
        fields = ["alanID", "enlem", "boylam"]

class AlanYetkilisiSerializer(serializers.ModelSerializer):
    class Meta:
        model = ViewAlanYetkilileri
        fields = ["kullaniciID", "ad", "soyad", "email", "telefon", "alanID"]


class KullaniciKayitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Kullanici
        # Sadece Android'den gelmesini beklediğimiz alanlar
        fields = ['Ad', 'Soyad', 'TC', 'email', 'telefon', 'yas', 'cinsiyet', 'Sifre', 'kullaniciDurum']
        extra_kwargs = {
            'Sifre': {'write_only': True}, # Güvenlik için şifre sadece yazılabilir
        }
# serializers.py
class SahaKullaniciKayitSerializer(serializers.ModelSerializer):
    # allow_null=True veritabanına NULL (None) gitmesini sağlar
    # required=False ise bu alanın JSON'da hiç yollanmasa da hata vermemesini sağlar
    aciklama = serializers.CharField(allow_null=True, required=False, allow_blank=True)
    TC = serializers.IntegerField(allow_null=True, required=False)

    class Meta:
        model = Kullanici
        fields = ['Ad', 'Soyad', 'TC', 'kullaniciDurum', 'aciklama']

    def validate(self, attrs):
        # Eğer veri gelmişse ama boş string ise None'a çekebilirsiniz
        for field in self.fields:
            if field in attrs and attrs[field] == "":
                attrs[field] = None
        return attrs
class YukDetaySerializer(serializers.Serializer):
    urunAd = serializers.CharField()
    miktar = serializers.IntegerField()
class YetkiliDetaySerializer(serializers.Serializer):
    ad = serializers.CharField()
    soyad = serializers.CharField()
    telefon = serializers.CharField()
    email = serializers.EmailField()

class TamamlananYardimSerializer(serializers.ModelSerializer):

    class Meta:

        model = VwTamamlananYardimUlasimlari

        fields = [
            'ulasimID',
            'depoAd',
            'alanAd',
            'aracID',
            'urunAd',
            'durum',
            'yukMiktar'
        ]

class SevkiyatBaslatResponseSerializer(serializers.ModelSerializer):
    alanEnlem = serializers.FloatField(source='alanID.enlem')
    alanBoylam = serializers.FloatField(source='alanID.boylam')

    class Meta:
        model = Ihtiyac
        fields = [
            'ihtiyacID',
            'durum',
            'sevkiyatZamani',
            'alanEnlem',
            'alanBoylam'
        ]

