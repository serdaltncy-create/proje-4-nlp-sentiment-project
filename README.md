# AI destekli müşteri yorum analizi

Streamlit arayüzü, Türkçe üzerinde fine-tune edilmiş DistilBERT modelini
uygulamanın çalıştığı makinede yükleyip çalıştırır. Yorumlar bir FastAPI servisine veya başka bir
uzak analiz API'sine gönderilmez; API anahtarı gerekmez.

Kullanılan model:
[azizbarank/distilbert-base-turkish-cased-sentiment](https://huggingface.co/azizbarank/distilbert-base-turkish-cased-sentiment).
Model ağırlıkları ilk çalıştırmada Hugging Face'ten indirilir. Sonraki
çalıştırmalarda yerel önbellek kullanılır.

## GitHub

Kaynak kodu: [serdaltncy-create/proje-4-nlp-sentiment-project](https://github.com/serdaltncy-create/proje-4-nlp-sentiment-project).

## Proje yapısı

```text
frontend/          Yerel Streamlit arayüzü
sentiment_model.py Model yükleme ve yerel çıkarım
streamlit_app.py   Uygulama giriş noktası
```

`backend/` içindeki FastAPI servisi Streamlit uygulaması tarafından
kullanılmaz.

## Windows'ta çalıştırma

Python 3.11 veya üzeri gerekir. Proje klasöründe PowerShell açıp:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

İlk analizde model dosyaları indirilir ve uygulamanın çalıştığı makinenin
belleğine yüklenir. İndirme tamamlandıktan sonra yorum analizi yerel modelle
yapılır; çalışan bir API sunucusu veya API anahtarı gerekmez.

## Streamlit Community Cloud

GitHub deposundaki `main` dalını ve `streamlit_app.py` giriş dosyasını
seçerek uygulamayı Streamlit Community Cloud'da paylaşabilirsiniz. API
sunucusu veya Secrets içindeki `API_KEY` gerekmez. Bulutta çalıştırıldığında
model Streamlit sunucusunda, yerel çalıştırıldığında kendi bilgisayarınızda
çalışır. İlk analizde model ağırlıkları indirilir; kullanılabilir bellek
barındırma ortamına bağlıdır.

Testleri çalıştırmak için:

```powershell
python -m unittest discover -s tests -p "test_streamlit_app.py"
```

## Güvenlik ve sınırlar

- İstek metni 1–4000 karakterle sınırlıdır; model girdisi 512 token ile kesilir.
- Yorum metinleri uygulama tarafından uzak bir analiz API'sine gönderilmez.
- Modelin sınıf etiketleri veri setindeki `0 = negatif`, `1 = pozitif`
  eşlemesine göre yorumlanır. Güven skoru doğruluk garantisi değildir.
