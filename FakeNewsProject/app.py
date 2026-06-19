import streamlit as st
import requests
import base64
import re
import yt_dlp
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

API_KEY = "a0197978e2e5449b9986d0d1fdfdf342"


model = SentenceTransformer("all-MiniLM-L6-v2")


def set_bg():
    try:
        with open("pg.png", "rb") as image_file:
            encoded = base64.b64encode(image_file.read()).decode()

        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image:url("data:image/png;base64,{encoded}");
                background-size:cover;
                background-position:center;
                background-repeat:no-repeat;
                background-attachment:fixed;
            }}

            .block-container {{
                background-color:rgba(0,0,0,0.65);
                padding:2rem;
                border-radius:15px;
            }}

            h1 {{
                color:white !important;
                text-align:center;
            }}

            p,label {{
                color:white !important;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )
    except:
        pass

set_bg()

st.title("📰 AI Fake News Detector")
st.write("Paste YouTube URL / Title / Full News / Topic / Headline")

claim = st.text_area("Enter Here", height=200)


if st.button("Verify News"):

    if not claim.strip():
        st.warning("Please enter input")
        st.stop()

    if "youtube.com" in claim or "youtu.be" in claim:

        try:
            with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                info = ydl.extract_info(claim, download=False)
                claim = info["title"]

            st.success(f"🎬 YouTube Title: {claim}")

        except Exception as e:
            st.error(f"Could not read YouTube title\n{e}")
            st.stop()

    text = re.sub(r"http\S+", "", claim)
    keywords = " ".join(text.split()[:10])

    
    url = (
        f"https://newsapi.org/v2/everything?"
        f"q={keywords}"
        f"&sortBy=relevancy"
        f"&apiKey={API_KEY}"
    )

    try:
        response = requests.get(url)
        data = response.json()
        articles = data.get("articles", [])
        st.write("Keywords:", keywords)
        st.write("Articles Found:", len(articles))

    except Exception as e:
        st.error(f"News API Error: {e}")
        st.stop()

    
    if articles:

        best_score = 0
        best_title = ""

        emb1 = model.encode(claim)

        for article in articles[:10]:

            news_title = article.get("title", "")

            if news_title:

                emb2 = model.encode(news_title)

                score = cosine_similarity(
                    [emb1],
                    [emb2]
                )[0][0]

                if score > best_score:
                    best_score = score
                    best_title = news_title

        st.subheader("📊 Analysis Result")

        st.info(best_title)

        st.success(
            f"Similarity Score: {round(best_score * 100, 2)}%"
        )
        st.write("Best Matched News:")
        st.write(best_title)

        st.progress(int(best_score * 100))

        if best_score > 0.80:
            st.success("🟢 REAL NEWS")

        elif best_score > 0.50:
            st.warning("🟡 NEEDS VERIFICATION")

        else:
            st.error("🔴 POSSIBLY FAKE NEWS")

       
        st.subheader("📰 Related News")

        for article in articles[:5]:

            st.write("###", article.get("title", "No Title"))

            st.write(
                "Source:",
                article.get("source", {}).get("name", "Unknown")
            )

            st.markdown(
                f"[Open News]({article.get('url', '#')})"
            )

            st.write("---")

    else:
        st.subheader("📊 Analysis Result")

        st.warning(
            "🟡 NEEDS MANUAL VERIFICATION"
    )

        st.info(
            "No matching news articles found in NewsAPI."
    )