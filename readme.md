# ResearchRadar 🔎

A research paper discovery, citation graph, and similarity exploration API built with Flask, PostgreSQL, and OpenAlex.

ResearchRadar is an ongoing backend development project designed to make academic research easier to discover, map, and organize. It integrates with the OpenAlex API to retrieve academic papers, maps citation relationships, reconstructs abstracts for similarity analysis, and stores paper metadata in a PostgreSQL database for persistent access.

---

## Current Features

- **Academic paper search:** Retrieve papers from OpenAlex using a search query.
- **Paper metadata extraction:** Extract paper titles, OpenAlex IDs, authors, publication years, and citation counts.
- **PostgreSQL persistence:** Automatically store retrieved paper metadata for later access.
- **Duplicate prevention:** Use PostgreSQL `ON CONFLICT DO NOTHING` handling to avoid inserting duplicate papers with the same OpenAlex ID.
- **Saved-paper retrieval & pagination:** Retrieve persisted papers from PostgreSQL with case-insensitive title filtering and pagination (`page`, `per_page`).
- **Citation graph generation:** Build a directed graph (`nodes` and `edges`) of a paper's referenced works using OpenAlex metadata.
- **Referenced paper metadata & abstract reconstruction:** Fetch referenced works in batch and reconstruct plain-text abstracts from OpenAlex's `abstract_inverted_index` format (foundation for TF-IDF + cosine similarity ranking).
- **Error handling:** Handle external API connection failures (`503`), missing resources (`404`), upstream API/JSON parsing errors (`502`), and invalid pagination bounds (`400`).

---

## Project Structure

```text
ResearchRadar/
├── app.py              # Flask app setup, SQLAlchemy model, /papers and /saved endpoints
├── citation_graph.py   # CitationGraph resource (/api/v1/papers/<openalex_id>/graph)
├── similar_papers.py   # Similar resource (/api/v1/papers/<openalex_id>/similar)
├── requirements.txt    # Python dependencies
└── readme.md           # Project documentation
```

---

## Tech Stack

| Technology | Purpose |
| :--- | :--- |
| **Python** | Core programming language |
| **Flask** | Web application framework |
| **Flask-RESTful** | REST API resource and endpoint management |
| **Flask-SQLAlchemy** | Database integration and ORM |
| **SQLAlchemy** | Database models, queries, and PostgreSQL `INSERT ... ON CONFLICT` |
| **PostgreSQL** | Persistent relational database |
| **Requests** | HTTP communication with the OpenAlex API |
| **scikit-learn** | TF-IDF vectorization and cosine similarity (in progress for `/similar`) |
| **OpenAlex API** | Academic paper discovery, citation links, and metadata source |

---

## API Endpoints

### 1. Search Academic Papers

```http
GET /api/v1/papers
```

Queries OpenAlex and returns matching papers. Retrieved paper metadata is automatically persisted to PostgreSQL.

#### Query Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `search` | String | `research` | Search term for academic papers |

#### Example Request

```http
GET /api/v1/papers?search=machine%20learning
```

#### Response (`200 OK`)

Returns a `results` array containing `title`, `openalex_id`, `cited_by_count`, `year`, and `authors`.

---

### 2. Retrieve Saved Papers

```http
GET /api/v1/saved
```

Retrieves papers previously saved in PostgreSQL.

#### Query Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `search` | String | `""` | Filter saved papers by case-insensitive substring match in title |
| `page` | Integer | `1` | Page number to retrieve |
| `per_page` | Integer | `10` | Number of papers per page (must be between `1` and `100`) |

#### Example Requests

* **Retrieve saved papers (Default page 1, 10 items):**
  ```http
  GET /api/v1/saved
  ```

* **Search saved papers by title:**
  ```http
  GET /api/v1/saved?search=neural%20networks
  ```

* **Retrieve page 2 with 20 papers per page:**
  ```http
  GET /api/v1/saved?page=2&per_page=20
  ```

#### Response (`200 OK`)

Returns `page`, `per_page`, and a `result` array containing matching saved papers. Returns `400 Bad Request` if `per_page` is outside `1–100`.

---

### 3. Get Citation Graph

```http
GET /api/v1/papers/<openalex_id>/graph
```

Fetches a paper by its OpenAlex work ID (e.g., `W2741809807`) and resolves its `referenced_works` into graph `nodes` and directed `cites` `edges`.

#### Path Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `openalex_id` | String | OpenAlex work identifier (e.g., `W2741809807`) |

#### Example Request

```http
GET /api/v1/papers/W2741809807/graph
```

#### Response (`200 OK`)

Returns:
- `paper`: `{ "id", "title" }` for the root paper
- `refs`: `{ "reference_count", "referenced_works" }`
- `nodes`: List of `{ "id", "title" }` objects for the root paper and resolved references
- `edges`: List of `{ "source_id", "target_id", "relationship": "cites" }` objects

---

### 4. Get Related / Similar Papers *(In Progress)*

```http
GET /api/v1/papers/<openalex_id>/similar
```

Fetches a paper's referenced works in batch (`ids.openalex:...`), reconstructs their plain-text abstracts from OpenAlex's `abstract_inverted_index`, and prepares the text corpus for TF-IDF + cosine similarity ranking.

#### Path Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `openalex_id` | String | OpenAlex work identifier (e.g., `W2741809807`) |

#### Example Request

```http
GET /api/v1/papers/W2741809807/similar
```

#### Response (`200 OK`)

Currently returns:
- `related`: `{ "works", "count", "related_works_id" }`
- `metadata`: List of referenced work metadata (`id`, `title`, reconstructed `abstract`)

---

## Database Design

The `PaperModel` schema stores:

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | Integer | Internal database primary key |
| `openalex_id` | String(100) | Unique identifier for the paper in OpenAlex (`UNIQUE`, `NOT NULL`) |
| `title` | Text | Paper title (`NOT NULL`) |
| `authors` | JSON | Author display names stored as a JSON list (`NOT NULL`) |
| `year` | Integer | Publication year (nullable) |
| `cited_by_count` | Integer | Citation count reported by OpenAlex (default `0`) |

*Duplicate Prevention:* PostgreSQL `ON CONFLICT (openalex_id) DO NOTHING` logic prevents duplicate records when the same paper is retrieved multiple times.

---

## Setup & Installation

### Prerequisites

- **Python 3.10+**
- **PostgreSQL** installed and running
- **Git**

### Step-by-Step Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repository-url>
   cd ResearchRadar
   ```

2. **Create and activate a virtual environment:**
   * Linux/macOS:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
   * Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration:**
   Export `DATABASE_URL` in your environment (or load it via `.env`):
   ```env
   DATABASE_URL=postgresql://<username>:<password>@localhost:5432/research_radar
   ```
   *(Note: `app.py` raises a `RuntimeError` on startup if `DATABASE_URL` is not set.)*

5. **Run the Application:**
   ```bash
   python app.py
   ```
   The application runs locally on `http://127.0.0.1:5000`. Database tables automatically initialize on startup via `db.create_all()`.

---

## Current Limitations & Known WIP Items

- **Similarity scoring incomplete:** `/api/v1/papers/<openalex_id>/similar` reconstructs abstracts and builds the corpus, but TF-IDF vectorization and cosine similarity ranking are not yet wired into the final response.
- **Sequential reference fetches in `/graph`:** `CitationGraph` currently requests each referenced work one by one rather than batching IDs, which can be slow for papers with many references.
- **Saved-paper filtering & pagination metadata:** Search filtering on `/api/v1/saved` matches titles only, and pagination returns `page` and `per_page` without total record/page counts.
- **Schema management:** Tables are initialized at import time via `db.create_all()` rather than Flask-Migrate / Alembic migrations.

---

## Roadmap

- [x] Integrate OpenAlex API search (`/api/v1/papers`)
- [x] Extract and store paper metadata in PostgreSQL with duplicate prevention (`ON CONFLICT`)
- [x] Title search and pagination for saved papers (`/api/v1/saved`)
- [x] Implement citation-graph endpoint (`/api/v1/papers/<openalex_id>/graph`)
- [x] Batch-fetch referenced works and reconstruct abstracts from `abstract_inverted_index`
- [ ] Complete TF-IDF + cosine similarity scoring and ranking in `/api/v1/papers/<openalex_id>/similar`
- [ ] Batch OpenAlex requests in `CitationGraph` to eliminate N+1 HTTP calls
- [ ] Add `pytest` unit/integration test suite
- [ ] Add total records and total pages metadata to paginated responses
- [ ] Set up database migration workflow (Flask-Migrate)

---

## License

This project is currently unlicensed.