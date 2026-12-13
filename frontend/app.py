import os

import requests
import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError

load_dotenv()

SENTIMENT_LABELS = {
    "positive": "Pozitif",
    "negative": "Negatif",
}


def get_setting(name: str, default: str = "") -> str:
    try:
        value = st.secrets.get(name)
    except (FileNotFoundError, StreamlitSecretNotFoundError):
        value = None
    return str(value or os.getenv(name, default))


def main() -> None:
    st.set_page_config(
        page_title="Müşteri yorum analizi",
        layout="centered",
    )
    st.title("AI destekli müşteri yorum analizi")
    st.write(
        "Bir müşteri yorumunu girin; yapay zekâ yorumun duygu durumunu "
        "ve model güven skorlarını analiz etsin."
    )

    with st.form("sentiment_form"):
        review = st.text_area(
            "Müşteri yorumu",
            placeholder="Örn. Ürün beklediğimden hızlı geldi, çok memnun kaldım.",
            max_chars=4000,
            height=150,
        )
        submitted = st.form_submit_button(
            "Yorumu analiz et",
            type="primary",
        )

    if submitted:
        if not review.strip():
            st.warning("Lütfen analiz edilecek bir müşteri yorumu girin.")
            st.stop()

        api_url = get_setting("BACKEND_URL", "http://localhost:8000").rstrip("/")
        api_key = get_setting("API_KEY")
        if not api_key:
            st.error(
                "API anahtarı ayarlı değil. Yerelde .env dosyasına, "
                "Streamlit Cloud'da uygulama Secrets bölümüne API_KEY ekleyin."
            )
            st.stop()

        try:
            response = requests.post(
                f"{api_url}/analyze",
                json={"text": review.strip()},
                headers={"X-API-Key": api_key},
                timeout=(5, 180),
            )
        except requests.RequestException:
            st.error(
                "Analiz servisine ulaşılamadı. Backend adresini ve servis "
                "durumunu kontrol edin."
            )
            st.stop()

        if response.status_code == 401:
            st.error("API anahtarı geçersiz. Backend ve arayüz ayarlarını kontrol edin.")
            st.stop()
        if response.status_code == 503:
            st.error("Backend API anahtarı yapılandırılmamış.")
            st.stop()
        if not response.ok:
            st.error(f"Analiz isteği başarısız oldu (HTTP {response.status_code}).")
            st.stop()

        result = response.json()
        sentiment = result["sentiment"]
        label = SENTIMENT_LABELS.get(sentiment, sentiment.title())
        if sentiment == "positive":
            st.success(f"Sonuç: {label}")
        else:
            st.error(f"Sonuç: {label}")

        st.metric("Model güven skoru", f"{result['confidence']:.1%}")
        st.subheader("Duygu skorları")
        scores = {
            SENTIMENT_LABELS.get(name, name.title()): score
            for name, score in result["scores"].items()
        }
        st.bar_chart(
            {"Duygu": list(scores), "Skor": list(scores.values())},
            x="Duygu",
            y="Skor",
            y_label="Skor",
            alt=f"{label} en yüksek duygu skoruna sahip.",
        )

    st.caption(
        "Yorumlar bu uygulamada saklanmaz. Model çıktıları otomatik tahmindir; "
        "kritik kararlar için insan değerlendirmesi gerekir."
    )


if __name__ == "__main__":
    main()
