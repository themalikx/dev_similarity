# Developer Identity Similarity Matching

This project identifies potential duplicate developer identities by analyzing names and email addresses. It uses a combination of string similarity, heuristics, and Latent Semantic Analysis (LSA) to compute similarity scores between developers.

Unit tests ensure the correctness of name and email processing, tokenization, and similarity computation.

---

## 📂 Project Structure

```
SDMO Project 2/
│ dev_similarity.py        # Main script
│ pytest.ini               # pytest configuration
│ README.md
│ requirements.txt         # Dependencies
│ tests/
│   ├── test_processing.py
│   ├── test_tokenization.py
│   └── test_similarity.py
```

---

## ⚡ Features

* Preprocess developer names and emails (normalize, remove punctuation/accents)
* Compute similarity scores using:

  * Full name similarity
  * First/last name similarity
  * Email prefix similarity
  * LSA-based semantic similarity
* Save potential duplicate developer pairs to CSV
* Unit tests for core functionality

---

## 🛠️ Setup

1. Clone the repository:

```bash
git clone https://github.com/themalikx/dev_similarity.git
cd "dev_similarity"
```

2. Install Python dependencies:

```bash
pip install -r requirements.txt
```

2. Update Constants

```bash
Update REPOSITORY_URL, DIRECTORY_NAME, t (threshold) and uncomment the developer downloader code.
```

---

## 🚀 Running the Script

The main script reads developer data from `devs/devs.csv` and outputs similarity results:

```bash
python dev_similarity.py
```

Generated CSV files:

* `malik_muhammad_qasim/devs_similarity.csv` – All similarity scores
* `malik_muhammad_qasim/devs_similarity_t=0.7.csv` – Only pairs above similarity threshold

---

## ✅ Running Tests

Tests are located in the `tests/` folder and use `pytest`.


**Step:** Run all tests:

```bash
pytest -v
```

Run a specific test file:

```bash
pytest tests/test_processing.py -v
```

---

## ⚠️ Troubleshooting

* If you get `ModuleNotFoundError: No module named 'dev_similarity'`, ensure you are running tests from the project root.
* Adding a `pytest.ini` file in the root helps pytest locate modules:

```
[pytest]
pythonpath = .
```

---
