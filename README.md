# 🕵️ Fake Job Post Detector

A simple, easy-to-understand project that:

1. Extracts text from an uploaded job-post image using **OCR**.
2. Predicts whether the job is **FAKE or REAL** using our **own trained
   supervised ML model** (TF-IDF + Logistic Regression) that has learned
   common fake-job / fake-training-institute patterns (urgent hiring,
   "limited seats", registration fee, no experience needed, etc.).
3. If the post looks **REAL**, it sends the text to **Groq's LLM
   (`groq/compound`)**, which has a built-in real-time web search tool.
   It checks the company name, job role and location online and gives
   you a clear **JOIN / DO NOT JOIN / VERIFY FURTHER** recommendation.
4. Everything runs through a simple **Streamlit** web app.

---

## 📁 Project Structure

```
fake_job_detector/
│
├── app.py                     # Streamlit frontend (main entry point)
├── ocr_utils.py                # Extracts text from uploaded images
├── groq_utils.py                # Calls Groq LLM with real-time web search
├── requirements.txt             # Python dependencies
│
└── ml_model/
    ├── generate_dataset.py      # Creates our own dataset (dataset.csv)
    ├── dataset.csv               # Generated training dataset (500 rows)
    ├── train_model.py            # Trains TF-IDF + Logistic Regression model
    ├── predict.py                 # Loads model & makes predictions
    ├── model.pkl                  # Trained model (already included)
    └── vectorizer.pkl             # Trained TF-IDF vectorizer (already included)
```

The model is **already trained** and included as `.pkl` files, so you can
run the app immediately. If you want to regenerate the dataset or retrain
the model yourself, steps are given below.

---

## ⚙️ Step 1: Install Python requirements

Make sure you have **Python 3.9+** installed. Then, inside the
`fake_job_detector` folder, run:

```bash
pip install -r requirements.txt
```

---

## 🖼️ Step 2: Install Tesseract OCR (required for image text extraction)

`pytesseract` is just a Python wrapper — it needs the actual Tesseract OCR
engine installed on your system.

**Windows**
1. Download the installer from:
   https://github.com/UB-Mannheim/tesseract/wiki
2. Run it and install (default path is `C:\Program Files\Tesseract-OCR\tesseract.exe`).
3. Open `ocr_utils.py` and **uncomment** this line near the top (it's
   already there, just commented out):
   ```python
   pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
   ```
   This is required on Windows — pip installing `pytesseract` only
   installs the Python wrapper, not the actual OCR engine, so without
   this step (or the engine on PATH) you'll get `TesseractNotFoundError`.

**macOS**
```bash
brew install tesseract
```

**Linux (Ubuntu/Debian)**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

---

## 🔑 Step 3: Get a free Groq API key

1. Go to https://console.groq.com/keys
2. Sign up (free) and create an API key.
3. You will paste this key into the app's sidebar when you run it (no need
   to hard-code it anywhere).

---

## ▶️ Step 4: Run the app

From inside the `fake_job_detector` folder:

```bash
streamlit run app.py
```

This will open the app in your browser (usually at `http://localhost:8501`).

**How to use it:**
1. Choose **"Upload Image"** or **"Paste Text"**.
2. If uploading an image, wait for OCR to extract the text (you can edit
   it if OCR made a mistake).
3. Click **"🔍 Check this Job Post"**.
4. The ML model will show whether it looks **FAKE** or **REAL**.
5. If it's REAL and you've entered your Groq API key in the sidebar, the
   app will automatically verify the company/role/location in real time
   and give you a join / do-not-join recommendation.

---

## 🔁 (Optional) Regenerate dataset & retrain the model

If you want to build the dataset and model yourself from scratch:

```bash
cd ml_model
python generate_dataset.py    # creates dataset.csv
python train_model.py          # trains model, creates model.pkl & vectorizer.pkl
```

You can also edit `generate_dataset.py` to add more fake/real text
patterns and re-train for better accuracy.

---

## 🧠 How the ML model works (simple explanation)

1. **Dataset**: We built our own dataset of ~500 short job-post texts,
   half labeled FAKE (scam / training-institute style) and half labeled
   REAL, using common patterns identified from research on job scams.
2. **TF-IDF Vectorizer**: Converts text into numbers by measuring how
   important each word/phrase is in a post (e.g., "urgent hiring",
   "registration fee" score high for fake posts).
3. **Logistic Regression**: A basic supervised classification algorithm
   that learns the boundary between FAKE and REAL posts based on those
   TF-IDF features.
4. **Prediction**: New job text is converted the same way and passed
   through the trained model to get a FAKE/REAL label with a confidence
   score.

---

## ⚠️ Disclaimer

This tool provides an automated, best-effort opinion only. It is not a
substitute for your own judgement. Never pay money to any recruiter or
"training institute" to secure a job — legitimate employers do not charge
candidates.
