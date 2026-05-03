# 🎓 HELB Management API

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-336791?style=flat-square&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

A robust, enterprise-grade backend for the **Higher Education Loans Board (HELB)** Management System. This API handles the lifecycle of loan applications, user authentication, and role-based access control to streamline the student financing process.

---

## 🚀 Key Features

-   **🔐 Secure Authentication**: Multi-layered security using JWT (JSON Web Tokens) and Argon2 password hashing.
-   **👥 Role-Based Access Control (RBAC)**: Distinct permissions for `Admin`, `Officer`, and `Student` roles.
-   **📝 Application Lifecycle**: Full CRUD operations for loan applications with state transitions (Pending, Approved, Rejected).
-   **🔍 Advanced Filtering**: Query applications by status, student ID, or institution.
-   **🛡️ Robust Error Handling**: Standardized JSON error responses and request validation.
-   **📖 Auto-generated Documentation**: Interactive API docs via Swagger UI and ReDoc.
-   **🧪 Integrated Testing**: Comprehensive test suite using Pytest for continuous reliability.

---

## 🛠 Tech Stack

-   **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
-   **Database**: [PostgreSQL](https://www.postgresql.org/)
-   **ORM**: [SQLAlchemy](https://www.sqlalchemy.org/)
-   **Migrations**: [Alembic](https://alembic.sqlalchemy.org/)
-   **Auth**: [python-jose](https://python-jose.readthedocs.io/) (JWT), [Argon2-cffi](https://argon2-cffi.readthedocs.io/)
-   **Validation**: [Pydantic v2](https://docs.pydantic.dev/)

---

## 🏗 Project Structure

```text
helb-backend/
├── alembic/              # Database migration environment
├── routers/              # API Route definitions
│   ├── auth_router.py    # Login, Registration, Token management
│   └── applications_router.py # Application lifecycle routes
├── services/             # Business logic layer
├── tests/                # Automated test suite
├── models.py             # SQLAlchemy Database models
├── schemas.py            # Pydantic data validation models
├── database.py           # Engine and Session configuration
├── auth.py               # Security & JWT logic
└── main.py               # Application entry point
```

---

## 🚦 Getting Started

### Prerequisites

-   Python 3.9+
-   PostgreSQL
-   pip or poetry

### Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/your-username/helb-backend.git
    cd helb-backend
    ```

2.  **Create a virtual environment**:
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install fastapi uvicorn sqlalchemy psycopg2-binary alembic python-jose[cryptography] argon2-cffi python-dotenv pytest httpx
    ```

4.  **Configure Environment Variables**:
    Create a `.env` file in the root directory:
    ```env
    DATABASE_URL=postgresql://user:password@localhost:5432/helb_db
    SECRET_KEY=your_generated_hex_key
    ```

5.  **Run Migrations**:
    ```bash
    alembic upgrade head
    ```

6.  **Start the Server**:
    ```bash
    uvicorn main:app --reload
    ```

---

## 📖 API Documentation

Once the server is running, access the documentation at:

-   **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
-   **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 🧪 Testing

The project uses `pytest` for integration and unit testing.

```bash
# Run all tests
pytest

# Run tests with coverage
pytest --cov=.
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:
1. Fork the project.
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`).
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the Branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---

Developed with ❤️ for the Kenyan Education Ecosystem.
