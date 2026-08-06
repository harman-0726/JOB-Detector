"""
app.py
------
Streamlit frontend for the Fake Job Post Detector project.

Flow:
    1. User uploads a job-post image OR pastes job text directly.
    2. If image -> extract text using OCR (ocr_utils.py).
    3. Extracted/typed text is passed to our own trained ML model
       (ml_model/predict.py) which predicts FAKE or REAL.
    4. If the model says FAKE      -> show warning, stop here.
       If the model says REAL     -> send the text to Groq's compound
                                      model, which searches the web in
                                      real time to double-check the
                                      company/role/location and gives
                                      a join / do-not-join recommendation.

Run:
    streamlit run app.py
"""

import streamlit as st

from ocr_utils import extract_text_from_image
from ML_MODEL.predict import predict_job
from groq_utils import verify_job_with_groq


st.set_page_config(page_title="Fake Job Post Detector", page_icon="🕵️", layout="centered")

st.title("🕵️ Fake Job Post Detector")
st.write(
    "Upload a screenshot of a job post OR paste the job description text. "
    "We first run it through our own ML model trained to catch common fake "
    "job / fake training-institute patterns (urgent hiring, registration "
    "fees, no interview, etc). If the post looks genuine, we then verify "
    "the company, role and location in real time using an LLM with web search."
)

# ---------------------------------------------------------------------
# Sidebar - Groq API key input
# ---------------------------------------------------------------------
st.sidebar.header("Settings")
groq_api_key = st.sidebar.text_input(
    "Groq API Key",
    type="password",
    help="Get a free key from https://console.groq.com/keys . "
         "Needed only for the second-stage real-time verification of "
         "posts that pass the fake-job check.",
)
st.sidebar.markdown(
    "[Get a free Groq API key](https://console.groq.com/keys)"
)

# ---------------------------------------------------------------------
# Step 1: choose input mode
# ---------------------------------------------------------------------
input_mode = st.radio("Choose input method:", ["Upload Image", "Paste Text"], horizontal=True)

job_text = ""

if input_mode == "Upload Image":
    uploaded_file = st.file_uploader(
        "Upload a job post screenshot / image", type=["png", "jpg", "jpeg"]
    )
    if uploaded_file is not None:
        st.image(uploaded_file, caption="Uploaded image", use_column_width=True)
        with st.spinner("Extracting text from image (OCR)..."):
            job_text = extract_text_from_image(uploaded_file)
        st.subheader("Extracted Text")
        job_text = st.text_area("You can edit the extracted text if OCR made a mistake:", value=job_text, height=200)

else:
    job_text = st.text_area("Paste the job post text here:", height=200)


# ---------------------------------------------------------------------
# Step 2: Run detection
# ---------------------------------------------------------------------
if st.button("🔍 Check this Job Post", type="primary"):
    if not job_text or not job_text.strip():
        st.warning("Please upload an image or paste some job text first.")
    else:
        with st.spinner("Running ML model..."):
            label, confidence = predict_job(job_text)

        st.subheader("Step 1: ML Model Result")

        # If the model's confidence is close to 50/50, it doesn't have a
        # strong enough signal to trust either way -> tell the user to be
        # extra careful instead of showing a falsely confident label.
        UNCERTAIN_THRESHOLD = 0.65  # below this, treat the call as unreliable

        if confidence < UNCERTAIN_THRESHOLD:
            st.warning(
                f"⚠️ **UNCERTAIN** — the model is only {confidence * 100:.1f}% "
                f"confident (leaning {label}). This job post doesn't clearly "
                "match known fake or real patterns. Please read it carefully "
                "yourself and treat it with caution — do not rely on this "
                "result alone."
            )
            st.write(
                "Tip: be extra suspicious of vague posts with no company "
                "name, role details, or hiring process mentioned, even if "
                "they don't use obvious scam language."
            )
        elif label == "FAKE":
            st.error(f"🚫 This job post looks **FAKE** (confidence: {confidence * 100:.1f}%)")
            st.write(
                "Our model detected common fake-job / fake-training-institute "
                "patterns such as urgency language ('urgent hiring', 'limited "
                "seats'), requests for a registration/security fee, or "
                "'no experience needed, huge salary' style claims."
            )
        else:
            st.success(f"✅ This job post looks **REAL** (confidence: {confidence * 100:.1f}%)")

            st.subheader("Step 2: Real-Time Verification (Groq LLM + Web Search)")
            if not groq_api_key:
                st.info(
                    "This post passed the fake-job ML check. Enter your Groq "
                    "API key in the sidebar to run a real-time check on the "
                    "company, role and location before you decide to apply."
                )
            else:
                with st.spinner("Verifying company/role/location in real time..."):
                    try:
                        result = verify_job_with_groq(job_text, groq_api_key)
                        st.markdown(result)
                    except Exception as e:
                        st.error(f"Could not complete real-time verification: {e}")

st.divider()
st.caption(
    "⚠️ This tool gives an automated opinion only. Always use your own "
    "judgement and never pay money to a recruiter or 'training institute' "
    "to get a job."
)