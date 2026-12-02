# E-Book Assistant

An AI-powered textbook question-answering application for electrical and electronic engineering. It retrieves relevant information from two Fiore textbooks, generates answers with textbook page citations, and provides engineering calculators.

## Features

- **Book Chat:** Ask questions about the two Fiore textbooks.
- **Source citations:** Answers include textbook titles and PDF page numbers.
- **Hybrid retrieval:** Combines FAISS vector search and BM25 keyword search.
- **Reranking:** Uses a CrossEncoder reranker to improve the ordering of retrieved passages.
- **Engineering calculator:** Provides seven calculation options using SymPy.
- **Streamlit interface:** Interactive Book Chat and Calculator tabs.
- **Fallback response:** Indicates when the textbooks do not contain sufficient information.

## Architecture

```mermaid
flowchart TD
    A[Two Fiore Textbooks] --> B[PDF Ingestion]
    B --> C[Text Extraction and Chunking]
    C --> D[Chunks JSONL]
    D --> E[FAISS Vector Index]
    D --> F[BM25 Keyword Index]

    G[User Question] --> H[Hybrid Retrieval]
    E --> H
    F --> H
    H --> I[Reciprocal Rank Fusion]
    I --> J[Top 15 Candidates]
    J --> K[CrossEncoder Reranking]
    K --> L[Best 5 Passages]
    L --> M[Gemini LLM]
    M --> N[Answer with Page Citations]

    O[Streamlit UI] --> G
    N --> O

    O --> P[Engineering Calculator]
    P --> Q[SymPy Calculations]
```

## Technology Stack

- Python
- Streamlit
- FAISS
- BM25
- Sentence Transformers
- BAAI/bge-reranker-base
- Google Gemini API
- SymPy

## Retrieval Pipeline

1. Extract text from both PDF textbooks.
2. Split extracted text into searchable chunks.
3. Generate vector embeddings and build a FAISS index.
4. Retrieve candidates using vector search and BM25.
5. Combine rankings using Reciprocal Rank Fusion.
6. Select the top 15 candidates.
7. Rerank candidates using a CrossEncoder.
8. Send the best 5 passages to Gemini.
9. Generate an answer with textbook citations.

## Calculator

The application includes seven calculation options:

1. Ohm's Law
2. Electrical Power
3. Series Resistance
4. Parallel Resistance
5. RC Time Constant
6. JFET Drain Current
7. JFET Common-Source Voltage Gain

SymPy is used for symbolic and numerical calculations.

## Evaluation

The retrieval systems were evaluated using the same 12-question test set. A question counts as a Top-5 hit when its expected supporting PDF page appears among the five retrieved pages.

| Metric | Vector-only baseline | Hybrid + reranker |
|---|---:|---:|
| Test questions | 12 | 12 |
| Top-5 hits | 9 | 9 |
| Top-5 hit rate | 75% | 75% |

**Observation:** Both methods achieved a 75% Top-5 hit rate on this test set. The hybrid retrieval and reranking pipeline is implemented, but it did not increase the measured hit rate in this evaluation.

Questions not retrieved at the expected page in the Top 5:
- Electrical power
- Voltage divider
- JFET drain current

Detailed results are available in `evaluation_results.csv`.

## Project Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd E-BOOK-ASSISTANT
```

### 2. Create and activate a virtual environment

Windows:

```cmd
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```cmd
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file in the project folder:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

Do not upload this file to GitHub.

### 5. Add the textbooks

Place the two required Fiore PDF textbooks inside the `BOOK` folder. The PDF files are not included in this repository.

### 6. Build the search index

```cmd
python ingest.py
```

### 7. Launch the application

```cmd
streamlit run app.py
```

## Evaluation

Run the evaluation script:

```cmd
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

## Security

- API keys are stored in `.env`.
- `.env` must not be committed to GitHub.
- Original textbook PDFs are excluded from the repository.

## Future Improvements

- Improve retrieval for questions that missed their expected pages.
- Expand the evaluation dataset.
- Tune hybrid retrieval and reranking parameters.
- Improve citation accuracy and answer quality.

## Author

EDIO Labs AI & Research Internship Challenge Project.
# E-BOOK-ASSISTANT