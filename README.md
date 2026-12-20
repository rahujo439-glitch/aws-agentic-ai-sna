# AWS Agentic AI FastAPI Deployment

## Overview
A FastAPI-based Agentic AI application deployed on AWS EC2 (Amazon Linux 2023) with PostgreSQL logging and Nginx reverse proxy.

## Tools Included
- **Calculator Tool (`calculator`)**: Evaluates arithmetic expressions from user prompts.
- **System Status Tool (`system_status`)**: Returns server OS, architecture, and UTC timestamp.

## Setup Instructions
1. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure the environment variable (do not commit credentials):
   ```bash
   export DATABASE_URL="postgresql://<DB_USER>:<DB_PASSWORD>@127.0.0.1:5432/<DB_NAME>"
   ```
4. Run the application:
   ```bash
   uvicorn app:app --host 127.0.0.1 --port 8000
   ```

## Security Note
No passwords, database credentials, or API keys are hardcoded in this repository. All secrets are supplied via environment variables.
