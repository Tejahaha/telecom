# Telecom Intelligence Hub — Project Summary

## What Is This Project?

This is a **full-stack AI-powered Telecom Complaint Management System**. It allows telecom customers to submit complaints in natural language, and the system automatically:

- **Classifies** the complaint into one or more categories (Network, Billing, SIM, Data Speed, Call Drop)
- **Detects duplicate** complaints using semantic similarity
- **Assigns priority** (High / Medium / Low)
- **Routes** the complaint to the correct department
- **Analyzes sentiment** (Angry, Frustrated, Neutral, Positive)
- **Suggests resolutions** from previously resolved similar tickets

It uses a **React frontend** for the dashboard and a **FastAPI backend** with a **Machine Learning pipeline** powered by Sentence Transformers.

---

## Tech Stack

| Layer     | Technology                                                    |
| --------- | ------------------------------------------------------------- |
| Frontend  | React 19, Vite, Axios, CSS (Neobrutalist design)             |
| Backend   | Python, FastAPI, Uvicorn                                      |
| Database  | MySQL (via SQLAlchemy ORM + PyMySQL)                          |
| ML/NLP    | Sentence Transformers (`all-MiniLM-L6-v2`), Scikit-learn      |
| Sentiment | TextBlob                                                      |
| Others    | Pydantic (validation), Joblib (model serialization), Pandas   |

---

## Step-by-Step: What Has Been Implemented

### Step 1 — Database Setup (`database.py`)
- Connected to a **MySQL database** using SQLAlchemy.
- Credentials are loaded from a `.env` file using `python-dotenv`.
- Created a session factory (`SessionLocal`) and a declarative base for ORM models.

### Step 2 — Data Model (`models.py`)
- Defined a `Complaint` table with the following columns:
  - `id` — Auto-incrementing primary key
  - `customer_id` — Identifier for the customer
  - `complaint_text` — The raw complaint text
  - `category` — AI-predicted category (can be multi-label, comma-separated)
  - `priority` — Assigned priority (HIGH / MEDIUM / LOW)
  - `department` — Department the complaint is routed to
  - `status` — Current status (OPEN, IN_PROGRESS, RESOLVED, ESCALATED, MERGED)
  - `embedding` — Stored sentence embedding (for duplicate detection)
  - `merged_into` — Foreign reference if this ticket was merged into another
  - `sentiment_score` — Polarity score from TextBlob
  - `sentiment_label` — ANGRY / FRUSTRATED / NEUTRAL / POSITIVE
  - `resolution_notes` — Notes added when a complaint is resolved
  - `created_at` — Timestamp

### Step 3 — Request/Response Schemas (`schemas.py`)
- `ComplaintCreate` — Pydantic model for incoming complaints (customer_id + complaint_text).
- `ComplaintResponse` — Pydantic model for API responses.

### Step 4 — Text Preprocessor (`services/preprocessor.py`)
- Lowercases and strips input text.
- **Expands abbreviations** (e.g., "nt" → "not", "pls" → "please", "wrking" → "working").
- **Expands synonyms** (e.g., "overcharged" → "extra amount charged", "buffering" → "slow internet speed", "no bars" → "no signal network").
- Removes excessive punctuation and collapses whitespace.
- Used during both **training** and **inference** for consistency.

### Step 5 — Training Data Generation (`ml/generate_data.py`)
- Created **2,000 synthetic training samples** across 5 categories.
- Each category has **~30 diverse templates** covering formal, informal, slang, and abbreviated phrasing.
- Supports **multi-label complaints** (e.g., a single complaint about both Billing and SIM issues).
- Applies random transformations: mixed casing, filler phrases ("please help", "this is urgent"), and simulated typos/abbreviations.
- Outputs a `complaints_dataset.csv` file.

### Step 6 — Model Training (`ml/train_multilable.py`)
- Loads the generated dataset.
- Preprocesses all text using the shared preprocessor.
- Generates **384-dimensional semantic embeddings** using the `all-MiniLM-L6-v2` sentence transformer.
- Trains a **multi-label classifier** using `OneVsRestClassifier` with `LogisticRegression` on the embeddings.
- Evaluates on a 20% test split with a full classification report.
- Saves the trained model (`multilabel_classifier.pkl`) and label binarizer (`label_binarizer.pkl`).
- Includes a **sanity check** with real-world paraphrased complaints.

### Step 7 — Complaint Classifier Service (`services/classifier.py`)
- Loads the sentence transformer and the trained classifier at startup.
- `predict_category(text)` — Preprocesses the text, generates an embedding, runs the classifier, and returns all labels above a **confidence threshold (0.3)**. Falls back to the highest-scoring label or "General".
- `get_embedding(text)` — Returns the semantic embedding for a complaint (used for duplicate detection).
- `find_similar(new_embedding, stored_embeddings)` — Computes **cosine similarity** between the new complaint and all stored embeddings, handling dimension mismatches gracefully.

### Step 8 — Priority Assignment (`services/priority.py`)
- Scans complaint text for **high-priority keywords** (e.g., "emergency", "urgent", "outage", "broken", "asap") → returns HIGH.
- If a complaint spans **2+ categories**, it's automatically MEDIUM priority.
- Applies **category-based priority** (Network → MEDIUM, Billing/Call Drop/Data Speed → MEDIUM, others → LOW).

### Step 9 — Department Routing (`services/routing.py`)
- Maps categories to departments:
  - Network / Data Speed / Call Drop → **Network Ops**
  - Billing → **Finance**
  - SIM / General → **Customer Support**

### Step 10 — FastAPI Backend (`main.py`)
- **POST `/complaints`** — The core endpoint. When a complaint is submitted:
  1. Classifies the complaint (multi-label)
  2. Assigns priority based on keywords, categories, and sentiment
  3. Routes to the appropriate department
  4. Performs sentiment analysis (TextBlob) with auto-escalation for angry customers
  5. Generates a semantic embedding
  6. Compares against all stored embeddings to find **duplicate tickets** (threshold: 60% similarity)
  7. Saves to database and returns enriched response with similar ticket info
- **GET `/complaints`** — Returns all complaints with duplicate counts.
- **PATCH `/complaints/{id}/status`** — Updates status with **cascade resolution** (resolving a parent ticket resolves all merged tickets).
- **PATCH `/complaints/{id}/resolve`** — Marks as resolved with resolution notes + cascade.
- **POST `/complaints/{new_id}/merge/{target_id}`** — Merges a duplicate into an existing ticket.

### Step 11 — React Frontend (`App.jsx` + `App.css`)
- **Neobrutalist UI design** with dark/light theme toggle.
- **New Complaint Form** — Text area with auto-generated customer ID.
- **AI Insight Panel** — When a duplicate is detected, shows:
  - Similarity score percentage
  - The matching complaint text and its status
  - Category badges
  - Suggested resolution (if the similar ticket was resolved)
  - One-click **Merge** button
- **Intelligence Queue Dashboard** — Grid of ticket cards showing:
  - Ticket ID, Customer ID, Sentiment emoji indicator
  - Category badges (multi-label)
  - Complaint text
  - Department and Priority badges
  - Status dropdown (OPEN / IN_PROGRESS / RESOLVED / ESCALATED / MERGED)
  - Duplicate count and merge references

---

## How to Run

### Backend
```bash
cd telecom-backend
pip install -r requirement.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd telecom-frontend
npm install
npm run dev
```

---

## Project Architecture

```
telecom/
├── telecom-backend/
│   ├── main.py                    # FastAPI app + all API endpoints
│   ├── database.py                # MySQL connection via SQLAlchemy
│   ├── models.py                  # Complaint ORM model
│   ├── schemas.py                 # Pydantic request/response schemas
│   ├── services/
│   │   ├── classifier.py          # ML-based multi-label complaint classifier
│   │   ├── preprocessor.py        # Text cleaning, abbreviation & synonym expansion
│   │   ├── priority.py            # Keyword + category-based priority assignment
│   │   └── routing.py             # Category → Department mapping
│   └── ml/
│       ├── generate_data.py       # Synthetic training data generator (2000 samples)
│       ├── train_multilable.py    # Model training script (Sentence Transformer + LogReg)
│       ├── complaints_dataset.csv # Generated training dataset
│       ├── multilabel_classifier.pkl  # Trained classifier model
│       └── label_binarizer.pkl    # Label binarizer for multi-label decoding
│
└── telecom-frontend/
    └── src/
        ├── App.jsx                # Main React component (form + dashboard)
        ├── App.css                # Neobrutalist themed styles (dark/light mode)
        ├── main.jsx               # React entry point
        └── index.css              # Base styles
```
