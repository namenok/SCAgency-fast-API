
## 📝 README.md: Spy Cat Agency API

### 🐈‍⬛ 1. Project Overview

This project is the backend solution for the **Spy Cat Agency (SCA)** management system, built to fulfill the technical assessment requirements. It implements a full CRUD (Create, Read, Update, Delete) interface for managing spy agents, missions, and targets.

  * **Framework:** FastAPI (Python)
  * **Database:** PostgreSQL (configured via SQLAlchemy ORM)
  * **Validation:** Integration with the external **TheCatAPI** for breed validation.
  * **Business Logic:** Includes complex logic for automatic mission completion and agent availability checks.

-----

### 🛠️ 2. Setup and Execution

#### 2.1. Prerequisites

1.  **Python 3.10+** installed.
2.  A running **PostgreSQL** server instance.
3.  An empty database (e.g., `spydb`) and a dedicated user with access rights must be created manually.

#### 2.2. Environment and Dependencies

1.  **Clone the repository.**
2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # For Linux/macOS
    # .venv\Scripts\activate   # For Windows
    ```
3.  **Install all required libraries:**
    ```bash
    pip install fastapi "uvicorn[standard]" sqlalchemy psycopg2-binary httpx python-dotenv
    ```

#### 2.3. Database Configuration (.env)

Create a file named **`.env`** in the project root to store your PostgreSQL credentials securely:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=spydb          # Your database name
DB_USER=myuser         # Your database user
DB_PASSWORD=mypassword # Your database password
```

#### 2.4. Running the Server

Execute the Uvicorn command. Upon the first run, the database **tables (`cats`, `missions`, `targets`) will be created automatically** by SQLAlchemy (`Base.metadata.create_all`).

```bash
uvicorn main:app --reload
```

The application will be accessible at: **`http://127.0.0.1:8000`**

-----

### 🌐 3. API Endpoints and Testing

#### A. Interactive Documentation (Swagger UI)

All endpoints are documented and can be tested interactively by opening the following link in your browser: **`http://127.0.0.1:8000/docs`**

#### B. Postman Collection

[**Paste the link to your exported Postman Collection here**]

#### Key Functionality Checklist:

| Functionality | Endpoint | Method | Key Logic Implemented |
| :--- | :--- | :--- | :--- |
| **Hire Cat** | `/cats` | `POST` | **Validates breed via TheCatAPI** (returns 400 if invalid). |
| **Assign Mission** | `/missions/{mid}/assign_cat/{cid}` | `PUT` | Checks for Cat/Mission existence (404) and enforces **"One Cat, One Mission"** rule (returns 400 if busy). |
| **Update Notes** | `/targets/{tid}/notes` | `PUT` | Notes can only be updated if **Target AND Mission are NOT complete**. |
| **Complete Target** | `/targets/{tid}/complete` | `PATCH` | Sets target status to `True`. **Automatically completes the parent mission** if this was the last remaining target. |
| **Delete Mission** | `/missions/{id}` | `DELETE` | **Prevents deletion** if the mission is currently assigned to any cat (returns 400). |