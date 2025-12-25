import streamlit as st
from newsapi import NewsApiClient
from config import NEWS_API_KEY
from train_model import FakeNewsClassifier

st.set_page_config(page_title="Fake News Detector", page_icon="📰", layout="wide")

# Custom CSS
st.markdown("""
<style>
.main-header {
    font-size: 3rem;
    color: #1E3A8A;
    text-align: center;
    margin-bottom: 1rem;
}
.verdict-real {
    color: #059669;
    font-size: 2rem;
    font-weight: bold;
}
.verdict-fake {
    color: #DC2626;
    font-size: 2rem;
    font-weight: bold;
}
.verdict-uncertain {
    color: #F59E0B;
    font-size: 2rem;
    font-weight: bold;
}
.confidence-high {
    color: #059669;
}
.confidence-medium {
    color: #F59E0B;
}
.confidence-low {
    color: #DC2626;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">📰 Fake News Detector</h1>', unsafe_allow_html=True)
st.markdown("**AI-Powered Real-Time News Verification**")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("🔍 How It Works")
    st.write("""
    1. **ML Model** - Analyzes text patterns
    2. **News API** - Checks real sources
    3. **Hybrid Scoring** - Combines both
    """)
    
    st.header("📊 Confidence Guide")
    st.write("""
    - **High (>60%)**: Trust the verdict
    - **Medium (40-60%)**: Uncertain, verify
    - **Low (<40%)**: Likely opposite/unsure
    """)
    
    st.header("ℹ️ About")
    st.write("Created for college mini-project")
    st.write("Uses ML + News API for hybrid detection")

# Initialize
@st.cache_resource
def load_model():
    model = FakeNewsClassifier()
    model.load()
    return model

@st.cache_resource
def load_api():
    return NewsApiClient(api_key=NEWS_API_KEY)

try:
    classifier = load_model()
    api = load_api()
except Exception as e:
    st.error(f"❌ Error loading model or API: {e}")
    st.stop()

# Main tabs
tab1, tab2 = st.tabs(["🔍 Verify News", "📝 Examples"])

with tab1:
    article_text = st.text_area(
        "Paste news article text here:",
        height=200,
        placeholder="Enter or paste a news article to verify..."
    )
    
    if st.button("🔍 Check News", type="primary", use_container_width=True):
        if not article_text.strip():
            st.warning("⚠️ Please enter some text to analyze")
        else:
            with st.spinner("Analyzing article..."):
                # ML Model prediction
                ml_result = classifier.predict(article_text)
                ml_label = ml_result['label']
                ml_confidence = ml_result['confidence'] * 100
                
                # Extract keywords for API
                words = article_text.lower().split()
                keywords = ' '.join([w for w in words if len(w) > 4][:6])
                
                # News API check
                try:
                    response = api.get_everything(
                        q=keywords,
                        language='en',
                        page_size=10
                    )
                    articles = response.get('articles', [])
                    api_count = len(articles)
                except Exception as e:
                    api_count = 0
                    st.warning(f"⚠️ News API error: {e}")
                
                # Calculate API score
                if api_count > 5:
                    api_score = 0.7
                elif api_count > 0:
                    api_score = 0.4
                else:
                    api_score = 0.0
                
                # Hybrid verdict calculation
                ml_weight = 0.7
                api_weight = 0.3
                
                if ml_label == 'FAKE':
                    ml_score = -ml_confidence / 100
                else:
                    ml_score = ml_confidence / 100
                
                combined_score = ml_score * ml_weight + api_score * api_weight
                
                # Determine final verdict with confidence interpretation
                if combined_score > 0:
                    final_verdict = "REAL"
                    final_confidence = min(abs(combined_score) * 100, 100)
                else:
                    final_verdict = "FAKE"
                    final_confidence = min(abs(combined_score) * 100, 100)
                
                # IMPROVED: Interpret low confidence for opposite verdict
                # If model says FAKE with low confidence (<50%), it's likely REAL
                interpretation = ""
                if ml_label == 'FAKE' and ml_confidence < 50:
                    interpretation = "⚠️ **Low confidence in FAKE verdict suggests article is likely REAL or uncertain**"
                    display_verdict = "LIKELY REAL"
                    verdict_class = "verdict-uncertain"
                elif ml_label == 'REAL' and ml_confidence < 50:
                    interpretation = "⚠️ **Low confidence in REAL verdict suggests article needs verification**"
                    display_verdict = "UNCERTAIN"
                    verdict_class = "verdict-uncertain"
                elif final_confidence > 60:
                    interpretation = "✅ **High confidence - Trust this verdict**"
                    display_verdict = final_verdict
                    verdict_class = f"verdict-{final_verdict.lower()}"
                elif final_confidence > 40:
                    interpretation = "⚠️ **Medium confidence - Verify from multiple sources**"
                    display_verdict = f"{final_verdict} (UNCERTAIN)"
                    verdict_class = "verdict-uncertain"
                else:
                    interpretation = "⚠️ **Low confidence - Needs fact-checking**"
                    display_verdict = "UNCERTAIN"
                    verdict_class = "verdict-uncertain"
                
                # Display Results
                st.markdown("---")
                st.markdown("## 🎯 Analysis Results")
                
                # Final Verdict
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.markdown(f'<p class="{verdict_class}">📢 {display_verdict}</p>', unsafe_allow_html=True)
                    st.markdown(interpretation)
                
                with col2:
                    # Confidence gauge
                    confidence_color = "🟢" if final_confidence > 60 else "🟡" if final_confidence > 40 else "🔴"
                    st.metric("Confidence", f"{final_confidence:.1f}%", delta=confidence_color)
                
                # Detailed breakdown
                st.markdown("---")
                st.markdown("### 📊 Detailed Analysis")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown("#### 🤖 ML Model")
                    st.write(f"**Prediction:** {ml_label}")
                    st.write(f"**Confidence:** {ml_confidence:.1f}%")
                    if ml_confidence < 50:
                        st.caption("⚠️ Low ML confidence")
                
                with col2:
                    st.markdown("#### 📰 News API")
                    st.write(f"**Articles Found:** {api_count}")
                    st.write(f"**API Score:** {api_score:.2f}")
                    if api_count > 0:
                        st.caption(f"✅ {api_count} related articles")
                    else:
                        st.caption("⚠️ No matching articles")
                
                with col3:
                    st.markdown("#### 🎯 Hybrid Score")
                    st.write(f"**Combined:** {combined_score:.2f}")
                    st.write(f"**Final:** {final_confidence:.1f}%")
                    st.caption("ML (70%) + API (30%)")
                
                # Show sample articles if found
                if api_count > 0:
                    st.markdown("---")
                    st.markdown("### 📄 Related Articles Found")
                    for i, article in enumerate(articles[:3], 1):
                        with st.expander(f"{i}. {article['title'][:80]}..."):
                            st.write(f"**Source:** {article['source']['name']}")
                            st.write(f"**Published:** {article['publishedAt'][:10]}")
                            if article.get('description'):
                                st.write(f"**Description:** {article['description'][:200]}...")

with tab2:
    st.markdown("## 📝 Example Articles")
    
    st.markdown("### ✅ Real News Examples")
    real_examples = [
        "India's GDP growth rate reached 7.2% in Q3 2025 according to official government data. Economists attribute growth to increased consumer spending and industrial production.",
        "Indian stock markets reach new highs this week. Investor confidence remains strong across all sectors according to market analysts.",
        "RBI keeps repo rate unchanged at 6.5% in latest monetary policy meeting, showing optimistic inflation projections for 2025.",
        "India successfully launched its Gaganyaan mission, marking a significant leap in indigenous space technology development.",
        "The Election Commission announced voting would take place across seven phases for elections, with over 900 million voters eligible to participate."
    ]
    
    for i, example in enumerate(real_examples, 1):
        st.text_area(f"Real Example {i}", example, height=100, key=f"real_{i}")
    
    st.markdown("---")
    st.markdown("### ❌ Fake News Examples")
    fake_examples = [
        "BREAKING: Scientists discover aliens living underneath Antarctica! Government has been hiding this shocking truth for 50 years!",
        "Eat this ONE weird fruit every day to cure all diseases! New study claims miracle breakthrough. Doctors HATE this!",
        "Celebrity found alive on Mars! Viral image appears to show famous actor in NASA rover selfie. Experts are baffled!",
        "PM announces: All students promoted, no exams ever again! Universities to award degrees based on luck from now on.",
        "Astronauts find secret portals to other dimensions on the Moon, but NASA orders them to keep quiet about discovery."
    ]
    
    for i, example in enumerate(fake_examples, 1):
        st.text_area(f"Fake Example {i}", example, height=100, key=f"fake_{i}")

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6B7280; padding: 20px;'>
    <p>💡 <strong>Remember:</strong> Always verify news from multiple trusted sources!</p>
    <p>This tool provides guidance but should not be the only verification method.</p>
    <p><small>Confidence levels help you understand how reliable each prediction is.</small></p>
</div>
""", unsafe_allow_html=True)