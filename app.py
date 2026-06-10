import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from pypdf import PdfReader
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import tempfile
import os

# =========================
# Load Environment Variables
# =========================
load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

# =========================
# PDF Generator
# =========================
def create_resume_pdf(content):

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    )

    doc = SimpleDocTemplate(temp_file.name)

    styles = getSampleStyleSheet()

    story = []

    for line in content.split("\n"):

        if line.strip():

            story.append(
                Paragraph(line, styles["BodyText"])
            )

            story.append(
                Spacer(1, 6)
            )

    doc.build(story)

    return temp_file.name


# =========================
# Page Config
# =========================
st.set_page_config(
    page_title="AI Resume Analyzer & Career Mentor",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 AI Resume Analyzer & Career Mentor")

# =========================
# Sidebar
# =========================
with st.sidebar:

    st.header("Tools")

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# =========================
# Resume Upload
# =========================
st.subheader("📄 Resume Analyzer")

uploaded_file = st.file_uploader(
    "Upload Resume (PDF)",
    type=["pdf"]
)

resume_text = ""

if uploaded_file:

    try:

        pdf = PdfReader(uploaded_file)

        for page in pdf.pages:

            text = page.extract_text()

            if text:
                resume_text += text

        st.success("✅ Resume uploaded successfully!")

        col1, col2 = st.columns(2)

        # ==================================
        # Resume Analysis
        # ==================================
        with col1:

            if st.button("🔍 Analyze Resume"):

                with st.spinner("Analyzing Resume..."):

                    analysis_prompt = f"""
                    You are an ATS Resume Expert.

                    Analyze this resume and provide:

                    1. ATS Score (0-100)
                    2. Strengths
                    3. Weaknesses
                    4. Missing Skills
                    5. Missing Keywords
                    6. Resume Improvement Suggestions
                    7. AI Engineer Career Advice

                    Resume:

                    {resume_text}
                    """

                    try:

                        response = client.chat.completions.create(
                            model="qwen/qwen3-30b-a3b",
                            messages=[
                                {
                                    "role": "user",
                                    "content": analysis_prompt
                                }
                            ]
                        )

                        analysis = response.choices[0].message.content

                        st.markdown("## 📊 Resume Analysis")
                        st.markdown(analysis)

                    except Exception as e:
                        st.error(f"Error: {e}")

        # ==================================
        # ATS Resume Generator
        # ==================================
        with col2:

            if st.button("✨ Generate ATS Resume"):

                with st.spinner("Generating ATS Resume..."):

                    ats_prompt = f"""
                    You are an expert AI Resume Writer.

                    Rewrite the resume into a professional ATS-friendly AI Engineer resume.

                    Requirements:

                    - One page only
                    - ATS optimized
                    - Modern resume format
                    - Professional Summary
                    - Technical Skills
                    - Projects
                    - Experience
                    - Education
                    - Strong action verbs
                    - Quantified achievements

                    Return ONLY the final resume.

                    Resume:

                    {resume_text}
                    """

                    try:

                        response = client.chat.completions.create(
                            model="qwen/qwen3-30b-a3b",
                            messages=[
                                {
                                    "role": "user",
                                    "content": ats_prompt
                                }
                            ]
                        )

                        ats_resume = response.choices[0].message.content

                        st.markdown("## 📄 ATS Optimized Resume")
                        st.markdown(ats_resume)

                        pdf_path = create_resume_pdf(
                            ats_resume
                        )

                        with open(pdf_path, "rb") as pdf_file:

                            st.download_button(
                                label="📥 Download ATS Resume PDF",
                                data=pdf_file,
                                file_name="ATS_Resume.pdf",
                                mime="application/pdf"
                            )

                    except Exception as e:
                        st.error(f"Error: {e}")

    except Exception as e:

        st.error(f"Could not read PDF: {e}")

# =========================
# Career Mentor Chatbot
# =========================
st.divider()

st.subheader("🤖 AI Career Mentor")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input(
    "Ask anything about AI Engineering, careers, projects, interviews..."
)

if prompt:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        try:

            response = client.chat.completions.create(
                model="qwen/qwen3-30b-a3b",
                messages=[
                    {
                        "role": "system",
                        "content": """
                        You are an expert AI Career Mentor.

                        Help users:
                        - Become AI Engineers
                        - Learn Python
                        - Learn Machine Learning
                        - Learn Generative AI
                        - Build Portfolio Projects
                        - Prepare for Interviews
                        - Improve Resumes
                        - Get Internships

                        Always provide:
                        - Step-by-step guidance
                        - Actionable advice
                        - Industry insights
                        - Practical project ideas
                        """
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            answer = response.choices[0].message.content

        except Exception as e:

            answer = f"Error: {e}"

        st.markdown(answer)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )