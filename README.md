# AI Pitch Automation

An automated pitch-drafting workflow built using **FastAPI and Streamlit**. It collects customer enquiries, validates the submitted information, generates personalized pitch drafts, and allows human approval before finalizing them.

## Project Overview

Businesses often spend time manually preparing responses to customer enquiries. This project simplifies that process by automating pitch drafting while keeping humans in control of the final approval.

## Features

- **Customer Enquiry Form:** Collects customer name, company, email, and requirements.
- **Input Validation:** Validates enquiry details using Pydantic.
- **Consent Verification:** Processes only enquiries with customer consent.
- **Automated Pitch Generation:** Creates personalized pitch drafts using Python templates.
- **Human-in-the-Loop Approval:** Allows users to approve or reject generated pitches.
- **Enquiry History:** Displays previously submitted enquiries and their status.
- **Logging:** Records important workflow events.
- **Automated Testing:** Includes tests for normal workflows, invalid inputs, recovery, and repeated events.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| FastAPI | Backend REST API |
| Streamlit | Frontend interface |
| Pydantic | Input validation |
| Requests | API communication |
| JSON | Data storage |
| Pytest | Automated testing |
| Logging | Workflow monitoring |

## Project Structure

```text
AI_Automation/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── pitch_generator.py
│   ├── approval.py
│   └── logger.py
│
├── frontend/
│   └── app.py
│
├── data/
├── logs/
│
├── tests/
│   ├── test_api.py
│   ├── test_recovery.py
│   └── test_repeated_events.py
│
├── requirements.txt
├── IMPLEMENTATION_NOTES.md
├── AI_Automations_Pitch_Draft_Workflow.pptx
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Sravani1367/ai-pitch-automation.git
cd ai-pitch-automation
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

### Start the FastAPI backend

```bash
python -m uvicorn app.main:app --reload
```

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### Start the Streamlit frontend

Open another terminal, activate the virtual environment, and run:

```bash
python -m streamlit run frontend/app.py
```

Frontend URL: http://localhost:8501

## Workflow

1. Customer submits an enquiry through the Streamlit interface.
2. FastAPI receives and validates the enquiry.
3. The system checks customer consent.
4. A personalized pitch draft is generated.
5. A human reviews the generated pitch.
6. The human approves or rejects the pitch.
7. Enquiry details and workflow events are recorded.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome and status |
| GET | `/health` | Health check |
| POST | `/enquiries` | Submit an enquiry |
| GET | `/enquiries` | Retrieve enquiry history |
| POST | `/enquiries/{id}/generate-pitch` | Generate a pitch |
| POST | `/pitches/{id}/approve` | Approve a pitch |
| POST | `/pitches/{id}/reject` | Reject a pitch |

## Testing

Run the automated test suite:

```bash
python -m pytest tests/ -v
```

**Latest recorded test result:** 14 tests passed.

Tests cover:
- Valid and invalid enquiries
- Email validation
- Consent verification
- Pitch generation
- Human approval and rejection
- Missing pitch and enquiry scenarios
- Recovery after invalid input
- Repeated enquiry events

## Current Implementation and Future Enhancements

The current pitch generator uses dynamic Python templates rather than an external LLM.

Future enhancements:
- Integrate an LLM for more advanced personalized pitch generation.
- Add email integration for sending approved pitches.
- Introduce persistent database storage.
- Implement duplicate enquiry detection.
- Add retry mechanisms for external integrations.
- Deploy the application to cloud platforms.

## Project Deliverables

- Source code
- Implementation notes
- PowerPoint presentation
- Automated test suite

## Author

**Sravani P.**

GitHub: [Sravani1367](https://github.com/Sravani1367)

---

*Built as an AI automation workflow project demonstrating API development, input validation, automated content generation, human approval, logging, and testing.*
