# CodeForge-AI

**AI-Powered Code Review & Developer Analytics Platform**

CodeForge-AI is a full-stack web application that uses AI to analyze Python source code and generate intelligent code reviews. It helps developers identify bugs, security vulnerabilities, performance issues, and code quality improvements.

## Features

- User registration and login
- GitHub repository integration
- Automatic Python file analysis
- AI-powered code reviews
- Bug and security issue identification
- Performance and code quality suggestions
- Corrected code recommendations
- Review scores and review history
- Developer dashboard and analytics

## Tech Stack

### Frontend
- React.js
- Vite
- Tailwind CSS
- Framer Motion
- Recharts
- Axios

### Backend
- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- JWT Authentication
- Groq AI API
- GitHub API

## Project Structure

```text
CodeForge-AI/
├── backend/
│   ├── app/
│   ├── services/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   └── package.json
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Mashvi/CodeForge-AI.git
cd CodeForge-AI
```

### 2. Backend Setup

```bash
cd backend
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` and configure your PostgreSQL database, Groq API key, and JWT secret.

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend API: http://127.0.0.1:8000

API Documentation: http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

## Security

- Keep API keys and database credentials private.
- Never commit `.env` files.
- Use `.env.example` for configuration templates.
- Do not expose authentication tokens in screenshots or logs.

## Future Improvements

- More robust AI rate-limit handling
- Expanded automated testing
- Enhanced developer analytics
- Production deployment
- Additional language support

## Author

**Mashvitha Sri R.**

GitHub: [Mashvi](https://github.com/Mashvi)

---

*Built to make code reviews smarter, faster, and more accessible.*