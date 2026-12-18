# ResearchRadar

A research-paper discovery API featuring **TF-IDF-based paper similarity scoring using cosine similarity**.

ResearchRadar uses [OpenAlex](https://openalex.org/) to discover academic papers, stores paper metadata in PostgreSQL, builds citation graph data, and compares research-paper abstracts to identify textually similar works.

## The Core Feature: Paper Similarity Scoring

ResearchRadar's main differentiator is its content-based similarity pipeline. Rather than only retrieving paper metadata, it uses the text of research abstracts to calculate how similar a candidate paper is to a selected source paper.

### How it works

1. **Fetch the source paper:** Retrieve the selected work and its `referenced_works` from OpenAlex.
2. **Collect candidate abstracts:** Fetch metadata and abstract inverted indexes for the referenced works.
3. **Reconstruct the abstracts:** Convert OpenAlex's inverted-index representation back into readable text by placing words at their recorded positions.
4. **Vectorize the text:** Use scikit-learn's `TfidfVectorizer` to represent the source abstract and candidate abstracts as TF-IDF vectors.
5. **Calculate similarity:** Apply cosine similarity between the source paper's vector and each candidate vector.
6. **Return scores:** Include a similarity score with each candidate paper in the API response.

### What the score means

Cosine similarity estimates how close two abstract representations are in the TF-IDF vector space. A higher score indicates greater textual similarity under this method.

**This is a text-similarity score, not a measure of research quality, factual correctness, or guaranteed relevance.** The current implementation compares a paper with a limited set of its referenced works; it is not a corpus-wide search engine or a semantic-embedding model.

### Similarity response example

The following is an illustrative response shape. Actual paper metadata and scores depend on the OpenAlex response.

```json
{
  "metadata": [
    {
      "id": "https://openalex.org/W123456789",
      "title": "Example research paper",
      "abstract": "Reconstructed abstract text...",
      "similarity_from_orignal": 0.7421
    }
  ]
}
```

The current implementation names the score field `similarity_from_orignal`. Consider correcting that spelling to `similarity_from_original` in the implementation before treating the response format as stable.

## Other Features

- **Paper discovery:** Search OpenAlex for academic works and retrieve titles, authors, publication years, and citation counts.
- **Paper persistence:** Store paper metadata in PostgreSQL while avoiding duplicate records using the OpenAlex work ID.
- **Saved papers:** Retrieve locally stored papers with title filtering and pagination.
- **Citation graphs:** Represent a paper and its referenced works as nodes connected by directed citation edges.

## Tech Stack

- Python
- Flask
- Flask-RESTful
- Flask-SQLAlchemy / SQLAlchemy
- PostgreSQL
- OpenAlex API
- scikit-learn

## API Reference

All endpoints use the `/api/v1` prefix.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/papers?search={query}` | Search OpenAlex and save returned paper metadata. |
| `GET` | `/saved?search={query}&page=1&per_page=10` | Retrieve saved papers, optionally filtered by title, with pagination. |
| `GET` | `/papers/{openalex_id}/graph` | Retrieve a paper's references and citation graph data. |
| `GET` | `/papers/{openalex_id}/similar` | Retrieve referenced-paper metadata with TF-IDF cosine-similarity scores. |

### Example Requests

```http
GET http://127.0.0.1:5000/api/v1/papers?search=machine%20learning
GET http://127.0.0.1:5000/api/v1/saved?page=1&per_page=10
GET http://127.0.0.1:5000/api/v1/papers/W2741809807/graph
GET http://127.0.0.1:5000/api/v1/papers/W2741809807/similar
```

The OpenAlex ID above is an example. Replace it with a valid work ID.

## Project Structure

```text
project/
├── app.py                 # Flask app, database model, and API routes
├── citation_graph.py      # Citation graph endpoint
├── similar_papers.py      # TF-IDF and cosine-similarity endpoint
└── requirements.txt       # Python dependencies (if maintained)
```

## Getting Started

### Prerequisites

- Python 3.10+ (use a version supported by your installed dependencies)
- PostgreSQL
- Internet connection for OpenAlex API requests

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repository>.git
cd <your-repository>
```

Replace the repository URL with your actual GitHub repository URL.

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

If the repository contains a `requirements.txt` file:

```bash
pip install -r requirements.txt
```

Otherwise, install the dependencies used by the current application:

```bash
pip install Flask Flask-RESTful Flask-SQLAlchemy requests scikit-learn psycopg2-binary
```

### 4. Configure PostgreSQL

Create a PostgreSQL database, then set the `DATABASE_URL` environment variable to a SQLAlchemy-compatible connection string.

**Windows PowerShell**

```powershell
$env:DATABASE_URL="postgresql://username:password@localhost:5432/researchradar"
```

**Linux / macOS**

```bash
export DATABASE_URL="postgresql://username:password@localhost:5432/researchradar"
```

Replace the username, password, host, port, and database name with your PostgreSQL configuration.

The application raises an error at startup if `DATABASE_URL` is not set.

### 5. Run the application

```bash
python app.py
```

The Flask development server should be available at:

```text
http://127.0.0.1:5000
```

The current application calls `db.create_all()` during startup. For production, use a database migration workflow and a production WSGI server rather than Flask's development server.

## Database Model

The current `PaperModel` stores:

| Field | Description |
|---|---|
| `id` | Local database primary key. |
| `openalex_id` | Unique OpenAlex work identifier. |
| `title` | Paper title. |
| `authors` | Author display names stored as JSON. |
| `year` | Publication year; nullable. |
| `cited_by_count` | Citation count reported by OpenAlex. |

## Current Limitations

- Similarity is calculated against a limited set of referenced works, not every paper in OpenAlex.
- Some papers may not have abstracts available, which can reduce the usefulness of similarity results.
- Citation graph generation currently makes separate requests for referenced works and may be slow for papers with many references.
- The API does not currently include authentication, rate limiting, or caching.
- Automated tests and recommendation-quality evaluation need further expansion.
- Production deployment and operational hardening remain future work.

## Roadmap

- [ ] Expand tests for successful responses, invalid IDs, missing abstracts, upstream API failures, and database behavior.
- [ ] Improve request validation and standardize error responses.
- [ ] Sort similarity results by descending similarity score.
- [ ] Evaluate recommendation relevance with representative papers.
- [ ] Optimize citation graph retrieval with batch requests where possible.
- [ ] Add database migrations, structured logging, and production configuration.
- [ ] Deploy using a production WSGI server and reverse proxy.

## Acknowledgements

- Research metadata: [OpenAlex](https://openalex.org/)
- Machine-learning utilities: [scikit-learn](https://scikit-learn.org/)

---

**Project status:** First backend MVP feature set implemented. Testing, hardening, and deployment remain ongoing work.
