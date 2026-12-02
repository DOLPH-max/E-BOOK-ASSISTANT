# E-BOOK-ASSISTANT

An AI-powered textbook assistant built for the EDIO Labs AI & Research Internship Challenge. It answers electronics questions using two Fiore textbooks, provides textbook page references, and performs engineering calculations.

## Features

- **Book Chat:** Ask electronics questions and receive answers grounded in textbook content.
- **Source Citations:** Answers include textbook references and PDF page numbers.
- **Hybrid Search:** Combines FAISS vector search and BM25 keyword search.
- **Reranking:** Uses a CrossEncoder to rerank retrieved passages.
- **Engineering Calculator:** Supports seven electronics and electrical engineering calculations.
- **Reliable Fallback:** If the textbooks do not contain the answer, the assistant says so instead of guessing.

## System Architecture

```mermaid
flowchart TD
    A[User Question] --> B[Streamlit App]
    B --> C[Vector Search - FAISS]
    B --> D[BM25 Keyword Search]
    C --> E[Reciprocal Rank Fusion]
    D --> E
    E --> F[CrossEncoder Reranking]
    F --> G[Top 5 Passages]
    G --> H[Groq LLM]
    H --> I[Answer with Textbook Citations]
    I --> B
```

## Retrieval Methods

### Baseline: Vector-only Retrieval

The baseline system uses FAISS vector search to retrieve the five most relevant textbook passages based on semantic similarity.

### Improved: Hybrid Retrieval with Reranking

The improved pipeline:
1. Retrieves candidates using FAISS vector search.
2. Retrieves keyword matches using BM25.
3. Combines both rankings using Reciprocal Rank Fusion (RRF).
4. Reranks the top 15 candidates using a CrossEncoder.
5. Sends the best five passages to the language model.

## Evaluation: Baseline vs Improved

Both retrieval systems were tested using the same 12-question evaluation dataset and the same expected textbook pages.

| Metric | Baseline | Improved |
|---|---:|---:|
| Retrieval method | Vector-only | Hybrid + Reranker |
| Questions tested | 12 | 12 |
| Top-5 hits | 9 | 9 |
| Top-5 hit rate | 75% | 75% |

### Results and Analysis

The baseline vector-only retrieval achieved a top-5 hit rate of 75% (9 out of 12 questions).

The improved hybrid retrieval and reranking pipeline also achieved 75% (9 out of 12 questions).

Although the improved pipeline combines semantic search, keyword search, Reciprocal Rank Fusion, and CrossEncoder reranking, it did not increase the measured top-5 hit rate on this evaluation dataset.

Three questions missed their expected pages in both evaluation results: Q5, Q6, and Q11.

This evaluation demonstrates the implementation of the improved retrieval architecture while identifying opportunities for further optimization.

## Engineering Calculator

The calculator supports seven operations:

1. Ohm's Law
2. Electrical Power
3. Series Resistance
4. Parallel Resistance
5. RC Time Constant
6. JFET Drain Current
7. JFET Common-Source Voltage Gain

Calculations use SymPy and display the corresponding textbook formula references.

## Project Setup

### 1. Clone the repository

```bash
git clone https://github.com/DOLPH-max/E-BOOK-ASSISTANT.git
cd E-BOOK-ASSISTANT
```

### 2. Create and activate a virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Create a `.env` file in the project folder:

```env
GROQ_API_KEY=YOUR_GROQ_API_KEY
```

Never upload `.env` to GitHub.

For Streamlit Community Cloud, configure the key under the app's Secrets settings instead.

### 5. Add the textbooks

Place the two required Fiore PDF textbooks inside the `BOOK` folder. The original PDFs are not included in this repository.

### 6. Build the search index

```bash
python ingest.py
```

### 7. Launch the application

```bash
streamlit run app.py
```

## Evaluation

Run:

```bash
python eval.py
```

The results are saved in `evaluation_results.csv`.

## Main Project Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit user interface |
| `answer.py` | Textbook question-answering pipeline |
| `calculator.py` | Engineering calculations |
| `ingest.py` | PDF ingestion and chunk generation |
| `vector_search.py` | FAISS vector retrieval |
| `hybrid_search.py` | Hybrid retrieval and reranking |
| `eval.py` | Retrieval evaluation |
| `evaluation_results.csv` | Evaluation results |
| `chunks.jsonl` | Extracted textbook chunks |
| `chunks.faiss` | Vector search index |
| `requirements.txt` | Python dependencies |

## Security

- API keys are stored in local `.env` files or Streamlit Cloud Secrets.
- `.env` must never be committed to GitHub.
- Original textbook PDFs are excluded from the repository.
- Ensure that any extracted textbook content shared publicly complies with applicable permissions.

## Future Improvements

- Improve retrieval for questions that missed their expected pages.
- Expand the evaluation dataset.
- Tune hybrid retrieval and reranking parameters.
- Improve citation accuracy and answer quality.

## Author

EDIO Labs AI & Research Internship Challenge Project.
