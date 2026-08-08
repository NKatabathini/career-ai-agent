# Career AI Agent — Local MVP

A local-first personal job-search assistant for evaluating jobs against your career profile.

## What V1 does

- Stores your career profile in PostgreSQL
- Lets you paste a job description or job URL
- Uses the OpenAI Responses API with structured Pydantic output
- Scores the job from 0–100
- Shows matched and missing skills
- Recommends APPLY / REVIEW / MAYBE / REJECT
- Stores analyzed jobs in PostgreSQL
- Provides a simple browser dashboard
- Runs locally with Docker Compose

## Important boundary

This project does NOT:
- log into LinkedIn
- scrape LinkedIn
- automatically send LinkedIn messages
- automatically submit LinkedIn applications

Use it to prepare and prioritize applications, with human approval.

## Requirements

- Windows 10/11
- Docker Desktop
- Git
- An OpenAI API key

## Start

1. Copy `.env.example` to `.env`
2. Put your OpenAI API key in `.env`
3. Run:

```bash
docker compose up --build
```

4. Open:

http://localhost:8000

API docs:

http://localhost:8000/docs

## Stop

```bash
docker compose down
```

To also delete the local PostgreSQL data:

```bash
docker compose down -v
```

## API examples

Health:

```bash
curl http://localhost:8000/api/health
```

Candidate:

```bash
curl http://localhost:8000/api/candidate
```

Analyze a job:

```bash
curl -X POST http://localhost:8000/api/jobs/analyze ^
  -H "Content-Type: application/json" ^
  -d "{\"company\":\"Example\",\"title\":\"Staff Data Engineer\",\"location\":\"Hyderabad\",\"url\":\"https://example.com/job\",\"description\":\"We need a Staff Data Engineer with 10+ years, Python, Spark, AWS, Snowflake and data architecture experience.\"}"
```

## Project structure

```text
career-ai-agent/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── api/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── static/
│   │   ├── config.py
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── data/
│   ├── resumes/
│   └── job_descriptions/
├── .env.example
├── .gitignore
└── docker-compose.yml
```
