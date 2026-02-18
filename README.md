# Task Management API 📝

A complete FastAPI-based Task Management API with JWT authentication, built with **Claude Code** + **NVIDIA NIM** (free tier).

## ✨ Features

- 🔐 **JWT Authentication** - Secure user registration/login
- 📝 **CRUD Operations** - Create, read, update, delete tasks
- 🔍 **Filtering** - Filter by status, priority, category, due dates
- 🏷️ **Categories & Tags** - Organize tasks
- ✅ **Complete/Incomplete** - Quick status toggle
- 📊 **SQLite Database** - Simple file-based storage
- 🧪 **Full Test Suite** - pytest coverage
- 🐳 **Docker Support** - Easy containerization

## 🚀 Quick Start

### Without Docker

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the API
python main.py

# 3. Access:
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
```

### With Docker

```bash
docker-compose up --build
```

## 📚 API Endpoints

### Authentication
```
POST /auth/register          # Register new user
POST /auth/login           # Login and get JWT token
GET