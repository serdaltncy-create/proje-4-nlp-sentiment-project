# AI Destekli Müşteri Yorum Analizi

Müşteri yorumlarını Türkçe üzerinde fine-tune edilmiş DistilBERT modeliyle
analiz eden bir FastAPI servisi ve Streamlit arayüzü. Model pozitif ve
negatif sınıflarına ayrı skorlar döndürür. Kullanılan model:
[azizbarank/distilbert-base-turkish-cased-sentiment](https://huggingface.co/azizbarank/distilbert-base-turkish-cased-sentiment).
Model kartında Turkish_sentiment veri setindeki değerlendirme için %85,5
doğruluk ve %87,97 F1 bildirilmiştir; kendi müşteri yorumlarınızda ayrıca
doğrulayın.

## GitHub

Kaynak kodu: [serdaltncy-create/proje-4-nlp-sentiment-project](https://github.com/serdaltncy-create/proje-4-nlp-sentiment-project).

## Proje yapısı

```text
backend/          FastAPI ve DistilBERT çıkarımı
frontend/         Streamlit arayüzü
streamlit_app.py  Streamlit Cloud giriş noktası
Dockerfile        API'yi konteyner olarak çalıştırma
```

## Yerelde çalıştırma (Windows)

Python 3.11 veya üzeri ve iki terminal gerekir.

1. Ortam dosyasını oluşturun ve `.env` içindeki örnek API anahtarını değiştirin:

   ```powershell
   Copy-Item .env.example .env
   ```

   Güçlü bir anahtar üretmek için:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

   Üretilen değeri `.env` içindeki `API_KEY` alanına koyun. `.env` Git'e
   eklenmez.

2. Bağımlılıkları ve API'yi başlatın (ilk çalıştırmada model indirilir):

   ```powershell
   python -m pip install -r backend/requirements.txt
   python -m uvicorn backend.app:app --reload
   ```

   API belgeleri: <http://localhost:8000/docs>

3. İkinci terminalde arayüzü başlatın:

   ```powershell
   python -m pip install -r requirements.txt
   python -m streamlit run streamlit_app.py
   ```

Testleri çalıştırmak için:

```powershell
python -m unittest discover -s tests
```

## Streamlit Community Cloud

FastAPI backend'ini `Dockerfile` ile destekleyen bir servise dağıtıp herkese
açık HTTPS adresi alın. Model ilk istekte Hugging Face'ten indirilir; servis
belleği ve başlangıç süresi için barındırma planının yeterli olduğundan emin
olun. Backend servisine `API_KEY` ortam değişkenini verin.

Ardından Streamlit Community Cloud'da **Create app** ile bu GitHub
reposunu, `main` branch'ini ve `streamlit_app.py` giriş dosyasını seçin.
Uygulamanın **Settings → Secrets** bölümüne aşağıdaki TOML değerlerini ekleyin.
`BACKEND_URL`, dağıttığınız backend'in HTTPS adresi olmalıdır.

   ```toml
   BACKEND_URL = "https://api-ornek-adresiniz"
   API_KEY = "backend-ile-paylasilan-ayni-gizli-anahtar"
   ```

`API_KEY` değerini GitHub'a, kaynak koda veya herkese açık issue'lara
eklemeyin. Arayüz ve API'deki anahtarlar eşleşmelidir.

Streamlit Community Cloud yalnızca arayüz sürecini çalıştırır; FastAPI
backend'ini ayrıca barındırmanız gerekir.

## Güvenlik ve sınırlar

- Analiz endpoint'i `X-API-Key` başlığı ister; anahtar karşılaştırması sabit
  zamanlı yapılır.
- İstek metni 1–4000 karakterle sınırlıdır; model girdisi 512 token ile kesilir.
- `/health` endpoint'i model durumunu veya gizli ayarları açıklamaz.
- Modelin sınıf etiketleri veri setindeki `0 = negatif`, `1 = pozitif`
  eşlemesine göre yorumlanır. Güven skoru doğruluk garantisi değildir.
# AI Destekli Müşteri Yorum Analizi

Müşteri yorumlarını Türkçe üzerinde fine-tune edilmiş DistilBERT modeliyle
analiz eden bir FastAPI servisi ve Streamlit arayüzü. Model pozitif ve
negatif sınıflarına ayrı skorlar döndürür. Kullanılan model:
[azizbarank/distilbert-base-turkish-cased-sentiment](https://huggingface.co/azizbarank/distilbert-base-turkish-cased-sentiment).
Model kartında Turkish_sentiment veri setindeki değerlendirme için %85,5
doğruluk ve %87,97 F1 bildirilmiştir; kendi müşteri yorumlarınızda ayrıca
doğrulayın.

## Proje yapısı

```text
backend/          FastAPI ve DistilBERT çıkarımı
frontend/         Streamlit arayüzü
streamlit_app.py  Streamlit Cloud giriş noktası
Dockerfile        API'yi konteyner olarak çalıştırma
```

## Yerelde çalıştırma (Windows)

Python 3.11 veya üzeri ve iki terminal gerekir.

1. Ortam dosyasını oluşturun ve `.env` içindeki örnek API anahtarını değiştirin:

   ```powershell
   Copy-Item .env.example .env
   ```

   Güçlü bir anahtar üretmek için:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

   Üretilen değeri `.env` içindeki `API_KEY` alanına koyun. `.env` Git'e
   eklenmez.

2. Bağımlılıkları ve API'yi başlatın (ilk çalıştırmada model indirilir):

   ```powershell
   python -m pip install -r backend/requirements.txt
   python -m uvicorn backend.app:app --reload
   ```

   API belgeleri: <http://localhost:8000/docs>

3. İkinci terminalde arayüzü başlatın:

   ```powershell
   python -m pip install -r requirements.txt
   python -m streamlit run streamlit_app.py
   ```

Testleri çalıştırmak için:

```powershell
python -m unittest discover -s tests
```

## Streamlit Community Cloud

1. Repoyu GitHub'a gönderin ve Streamlit Community Cloud'da **Create app**
   ile repo, branch ve `streamlit_app.py` giriş dosyasını seçin.
2. Uygulamanın **Settings → Secrets** bölümüne aşağıdaki TOML değerlerini
   ekleyin. `BACKEND_URL`, herkese açık HTTPS API adresiniz olmalıdır.

   ```toml
   BACKEND_URL = "https://api-ornek-adresiniz"
   API_KEY = "backend-ile-paylasilan-ayni-gizli-anahtar"
   ```

3. API'yi ayrı bir Python/Docker barındırma servisine dağıtın. Konteyner
   başlatılırken `API_KEY` ortam değişkenini tanımlayın. Bu proje `Dockerfile`
   ile API konteyneri oluşturmaya hazırdır; model ilk istekte Hugging Face'ten
   indirilir ve servis belleği/başlangıç süresi barındırma planına bağlıdır.
4. `API_KEY` değerini GitHub'a, kaynak koda veya herkese açık issue'lara
   eklemeyin. Arayüz ve API'deki anahtarlar eşleşmelidir.

Streamlit Community Cloud yalnızca arayüz sürecini çalıştırır; FastAPI
backend'ini ayrıca barındırmanız gerekir. Bu ortamda Git/GitHub kimlik
doğrulaması ve bulut hesabı bulunmadığından repo oluşturma ve canlı dağıtım
adımları kullanıcı hesabıyla tamamlanmalıdır.

## Güvenlik ve sınırlar

- Analiz endpoint'i `X-API-Key` başlığı ister; anahtar karşılaştırması sabit
  zamanlı yapılır.
- İstek metni 1–4000 karakterle sınırlıdır; model girdisi 512 token ile kesilir.
- `/health` endpoint'i model durumunu veya gizli ayarları açıklamaz.
- Modelin sınıf etiketleri veri setindeki `0 = negatif`, `1 = pozitif`
  eşlemesine göre yorumlanır. Güven skoru doğruluk garantisi değildir.
