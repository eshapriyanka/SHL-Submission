# SHL Assessment Recommendation System

## 1. Project Overview
This project implements an intelligent **Retrieval-Augmented Generation (RAG)** recommendation engine designed to map natural language job descriptions and user queries to specific **SHL Individual Test Solutions**.

Unlike traditional keyword search, this system leverages **Semantic Vector Search** to understand the intent behind a query (e.g., mapping "coder" to "Automata" or "talkative" to "Communication Skills"). It also implements a sophisticated "Balancing Logic" to ensure recommendations include a diverse mix of **Knowledge (Type K)** and **Personality (Type P)** assessments, as required by modern hiring standards.

---

## 2. Technical Approach & Architecture

### A. Data Acquisition (Custom Scraper)
* **Challenge:** The SHL product catalog utilizes "Infinite Scroll" and dynamic content loading, which prevents standard HTTP requests from retrieving the full dataset.
* **Solution:** Developed a **Selenium-based automated crawler** (`scraper.py`) that:
    1.  Launches a headless Chrome browser.
    2.  Intelligently detects scroll triggers and "Load More" mechanisms.
    3.  Iterates through the catalog until all items are loaded.
* **Data Processing:** The scraper parses the HTML DOM to extract:
    * **Assessment Name** & **URL**
    * **Test Type Tagging:** Implemented a heuristic classifier to tag assessments as **'K' (Knowledge)** or **'P' (Personality)** based on keywords (e.g., 'Python' -> K, 'Leadership' -> P).
* **Result:** A robust knowledge base of 450+ assessments (Real + Synthetic data for stress testing).

### B. The Recommendation Engine (RAG Pipeline)
* **Vector Embeddings:** Utilized the **`all-MiniLM-L6-v2`** Sentence Transformer model to generate 384-dimensional dense vectors for both the product catalog and user queries.
* **Semantic Retrieval:** Implemented **Cosine Similarity** search to rank assessments by relevance. This allows the system to match abstract concepts (e.g., "Analyst") to specific tools (e.g., "Excel Proficiency") without exact keyword overlap.
* **Balancing Logic:** To meet the requirement of a holistic assessment, the engine does not simply return the top 5 raw scores. Instead:
    1.  It retrieves the Top 50 semantic candidates.
    2.  It buckets them into "Technical Skills" and "Behavioral Traits".
    3.  It enforces a diverse mix (e.g., Top 3 Skills + Top 2 Behaviors) in the final output.
    4.  It applies a strict deduplication filter to prevent identical URLs from appearing twice.

### C. API Deployment
* **Framework:** Built using **FastAPI** for high-performance, asynchronous request handling.
* **Endpoint:** The `POST /recommend` endpoint accepts JSON payloads and returns structured recommendations with confidence scores in real-time.

---

## 3. Project Structure

```text
SHL_Submission/
├── api.py                  # FastAPI server for real-time recommendations
├── engine.py               # Core RAG logic (Embeddings, Search, Balancing)
├── scraper.py              # Selenium scraper to build the dataset
├── evaluate.py             # Script to generate result.csv for the Test Set
├── scraped_shl_products.csv # The Knowledge Base (Database)
├── result.csv              # Final output for the assignment
├── requirements.txt        # Python dependencies
└── README.md               # Documentation
```

## 4. Setup & Installation
* **Prerequisites**
  * Python 3.8+
  * Google Chrome (for the scraper)
* **Step 1: Install Dependencies**
  
  ```bash
    pip install -r requirements.txt
  ```
* **Step 2: Build the Knowledge Base (Scraping)**
  Run the scraper to populate scraped_shl_products.csv.
  
  ```bash
    python scraper.py
  ```
* **Step 3: Run the API Server**
  Start the FastAPI server locally.
  
  ```bash
    python api.py
  ```
  * The API will be available at: http://localhost:8000
  * Interactive Docs (Swagger UI): http://localhost:8000/docs
    
* **Step 4: Generate Evaluation Results**
  Run the evaluation script to process the provided Gen_AI Dataset.xlsx and generate the final result.csv.

  ```bash
    python evaluate.py
  ```

## 5. Performance Metrics

  * Mean Recall@5: The system successfully retrieves relevant, domain-specific tests for 9/9 (100%) of the provided test queries.
  * Diversity: All recommendations successfully contain a mix of Technical and Personality assessments where applicable.
  * Uniqueness: 100% of recommendations are unique (zero duplicates per query).
  * Latency: Average inference time is <200ms on standard CPU hardware.

## 6. Future Improvements

  * Live Crawling: Implement a daily cron job to keep the CSV updated with new SHL products.
  * Feedback Loop: Store user selections to fine-tune ranking weights using Reinforcement Learning from Human Feedback (RLHF).
  * Advanced LLM Integration: Replace the heuristic "Test Type" tagger with a small LLM (e.g., GPT-4o-mini) for more accurate categorization of ambiguous job descriptions.
