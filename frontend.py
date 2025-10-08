import streamlit as st
from test_graph import workflow  # backend with StateGraph logic
import time
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="UPSC Essay Evaluator", page_icon="📄", layout="wide")

# Custom CSS for styling with black text in feedback cards
st.markdown("""
    <style>
        .main-title {
            text-align: center;
            font-size: 2.5rem;
            color: #4A90E2;
            font-weight: bold;
        }
        .subtitle {
            text-align: center;
            font-size: 1.2rem;
            color: #555;
            margin-bottom: 30px;
        }
        .feedback-card {
            padding: 20px;
            background-color: #f8f9fa;
            color: black; /* Force text color to black */
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 20px;
            min-height: 200px;
        }
        .score {
            font-size: 1.5rem;
            color: #2E86AB;
            font-weight: bold;
        }
    </style>
""", unsafe_allow_html=True)

# Title & Description
st.markdown("<div class='main-title'>📄 UPSC Essay Evaluator – Multi-Agent Feedback</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Get AI-powered, detailed feedback on your UPSC essay in seconds.</div>", unsafe_allow_html=True)

# Essay input area
essay = st.text_area("✍️ Paste your essay here:", height=300, placeholder="Write or paste your UPSC essay...")

# Submit button
if st.button("🚀 Evaluate My Essay"):
    if essay.strip() == "":
        st.warning("Please enter your essay before submitting.")
    else:
        with st.spinner("🔍 Evaluating your essay with AI agents... Please wait."):
            time.sleep(1)  # Just for loading animation
            result = workflow.invoke({"essay": essay})

        st.success("✅ Evaluation complete!")

        # Three-column feedback layout
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(f"<div class='feedback-card'><h4>Language Quality</h4><p>{result['language']}</p><p class='score'>Score: {result['scores'][0]}</p></div>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"<div class='feedback-card'><h4>Clarity of Thought</h4><p>{result['clarity']}</p><p class='score'>Score: {result['scores'][1]}</p></div>", unsafe_allow_html=True)
        with col3:
            st.markdown(f"<div class='feedback-card'><h4>Depth of Analysis</h4><p>{result['depth']}</p><p class='score'>Score: {result['scores'][2]}</p></div>", unsafe_allow_html=True)

        # Summary section
        st.markdown("### 📌 Summary")
        st.info(result['summary'])

        # Average score progress bar
        st.markdown("### 📊 Overall Score")
        st.progress(int(result['avg_score'] * 10))  # converting to percentage

        # Download Report
        report_text = f"""UPSC Essay Evaluation Report

Language Quality:
{result['language']} (Score: {result['scores'][0]})

Clarity of Thought:
{result['clarity']} (Score: {result['scores'][1]})

Depth of Analysis:
{result['depth']} (Score: {result['scores'][2]})

Overall Summary:
{result['summary']}

Average Score: {result['avg_score']}
"""
        st.download_button("📥 Download Report", report_text, file_name="upsc_essay_report.txt")
