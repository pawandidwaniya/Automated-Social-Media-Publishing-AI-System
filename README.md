# Setup Guide: Automated Social Media Publishing AI System

This document provides step-by-step instructions to set up and run the AI Social Media Publishing system on your local machine.

## Prerequisites

Before you begin, ensure you have the following installed:
- **Python 3.9+**
- **Node.js 18+** & **npm**
- **PostgreSQL** (or Docker)
- **Redis** (or Docker)
- **Docker & Docker Compose** (Optional, for containerized setup)

---

## 1. Backend Setup (FastAPI)

The backend is located in the `backend/` directory.

### Step 1.1: Create a Virtual Environment
```bash
cd backend
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate
```

### Step 1.2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 1.3: Configure Environment Variables
Copy the example environment file and fill in your details:
```bash
cp .env.example .env
```
Open `.env` and provide the following:
- `DATABASE_URL`: Your PostgreSQL connection string.
- `REDIS_URL`: Your Redis connection string (e.g., `redis://localhost:6379/0`).
- `DEEPSEEK_API_KEY`: Your API key for DeepSeek/OpenAI.
- `TWITTER_API_KEY` & `SECRET`: Your Twitter Developer credentials.
- `SLACK_WEBHOOK_URL`: (Optional) For notifications.

### Step 1.4: Run Database Migrations
```bash
alembic upgrade head
```

### Step 1.5: Start the Application
You will need three terminal windows to run all components:

1. **FastAPI Server:**
   ```bash
   uvicorn app.main:app --reload
   ```
2. **Celery Worker:**
   ```bash
   celery -A app.core.celery_app worker --loglevel=info
   ```
3. **Celery Beat (for scheduled tasks):**
   ```bash
   celery -A app.core.celery_app beat --loglevel=info
   ```

---

## 2. Frontend Setup (React + Vite)

The frontend is located in the `automated_social_media_publising/` directory.

### Step 2.1: Install Dependencies
```bash
cd automated_social_media_publising
npm install
```

### Step 2.2: Run Development Server
```bash
npm run dev
```
The frontend should now be running at `http://localhost:5173`.

---

## 3. Docker Setup (Alternative)

If you prefer using Docker, you can spin up the entire stack with one command:

```bash
cd backend
docker-compose up --build
```

> [!NOTE]
> Make sure your `.env` file in the `backend/` directory is correctly configured before running Docker.

---

## Troubleshooting

- **Database Connection Issues:** Ensure PostgreSQL is running and the `DATABASE_URL` in `.env` is correct.
- **Redis Connection Issues:** Celery requires Redis to be running. Check `REDIS_URL`.
- **API Errors:** Ensure your `DEEPSEEK_API_KEY` and Twitter credentials are valid.
