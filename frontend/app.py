import streamlit as st

from sentiment_model import AnalysisResult, analyze_text, get_classifier

SENTIMENT_LABELS = {
    "positive": "Pozitif",
    "negative": "Negatif",
}


@st.cache_resource
def load_model():
    return get_classifier()


def main() -> None:
    st.set_page_config(
        page_title="Müşteri yorum analizi",
        layout="centered",
    )
    st.title("AI destekli müşteri yorum analizi")
    st.write(
        "Yorumunuzu, uygulamanın çalıştığı makinedeki DistilBERT modeliyle analiz edin."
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

        with st.spinner("Model yükleniyor ve yorum analiz ediliyor..."):
            result: AnalysisResult = analyze_text(
                review.strip(),
                classifier=load_model(),
            )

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
        "Model ilk kullanımda indirilir; analiz uygulamanın çalıştığı makinede yapılır. "
        "Yorumlar uzaktaki bir analiz API'sine gönderilmez veya burada saklanmaz. "
        "Kritik kararlar için insan değerlendirmesi gerekir."
    )


if __name__ == "__main__":
    main()
