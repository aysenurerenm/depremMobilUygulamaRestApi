# Deprem Mobil Uygulama REST API

Bu proje, deprem gibi afet durumlarında lojistik süreçlerin etkin bir şekilde yönetilmesini sağlamak amacıyla geliştirilmiş bir REST API servisidir.

## 🎯 Amaç
Afet anlarında:
- İhtiyaçların doğru tespiti
- Kaynakların verimli kullanımı
- Depolar arası koordinasyon
- Hızlı ve doğru dağıtım

sağlayarak kriz yönetimini optimize etmek.

## ⚙️ Özellikler
- 📦 Depo yönetimi (stok, kapasite)
- 📍 Toplanma alanı ve ihtiyaç noktası yönetimi
- 🔄 Dinamik ihtiyaç takibi
- 🚚 Dağıtım planlama ve optimizasyon
- 📊 Veri analizi ve raporlama altyapısı

## 🧠 Kullanılan Teknolojiler
- Python
- Django / Django REST Framework
- PostgreSQL
- Machine Learning (lojistik optimizasyon için)

## 🔌 API Kullanımı
API, mobil uygulamalar ile entegre çalışacak şekilde tasarlanmıştır.

Örnek endpointler:
- `GET /api/depolar/`
- `POST /api/ihtiyac/`
- `GET /api/toplanma-alanlari/`

## 🚀 Kurulum

```bash
git clone https://github.com/kullaniciadi/depremMobilUygulamaRestApi.git
cd depremMobilUygulamaRestApi
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
