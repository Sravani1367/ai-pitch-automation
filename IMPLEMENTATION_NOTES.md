# AI Automations – Pitch Draft Workflow

## 1. Project Overview

This project implements a pitch draft automation workflow for a fictional business environment.

It accepts customer enquiries, validates the submitted information, generates a personalized pitch, and requires human approval before the pitch is considered approved.

The application uses FastAPI as the backend and Streamlit as the frontend. Customer enquiry records are stored in a local JSON file.

No real company integrations or external actions are performed.

## 2. Technology Stack

- Python 3.11
- FastAPI – Backend REST API
- Streamlit – User interface
- Pydantic – Input validation
- Requests – Frontend and backend communication
- JSON – Local data storage
- Python Logging – Workflow activity tracking
- Pytest – Automated testing

## 3. Workflow Architecture

The workflow follows these stages:

1. Customer submits an enquiry through the Streamlit interface.
2. FastAPI receives the enquiry.
3. Pydantic validates the input fields.
4. The system checks customer consent.
5. Valid enquiries are stored in enquiries.json.
6. The pitch generator creates a personalized draft.
7. The generated pitch is presented for human review.
8. A human approves or rejects the pitch.
9. The updated status is saved.
10. Workflow activities are recorded in the log file.

## 4. Trigger and Input Validation

The workflow starts when a customer submits an enquiry.

The enquiry contains:

- Customer name
- Company name
- Email address
- Business requirement
- Consent status

Pydantic validates required fields, minimum text lengths, and email format.

The backend also checks whether the customer has opted in.

Invalid email addresses are rejected with HTTP 422.

Enquiries without consent are rejected with HTTP 400.

## 5. Pitch Generation

The pitch generation module uses a Python-based dynamic template.

It extracts the customer's name, company, and requirement and inserts them into a personalized business proposal.

The generated pitch includes:

- Subject
- Customer greeting
- Requirement summary
- Proposed discussion
- Closing message

The pitch is stored with a Pending approval status.

Note: The current implementation uses template-based generation. LLM integration is a possible future enhancement.

## 6. Human-in-the-Loop Approval

Human approval is mandatory before a generated pitch can reach the Approved state.

Two actions are supported:

- Approve: Updates the approval status to Approved.
- Reject: Updates the approval status to Rejected.

The backend prevents approval or rejection if a pitch has not been generated.

It also prevents an already approved pitch from being approved again.

This ensures that the final decision remains under human control.

## 7. Error Handling and Recovery

The application handles different error scenarios:

- Invalid customer input
- Invalid email addresses
- Missing customer consent
- Nonexistent enquiry IDs
- Approval without pitch generation
- Repeated approval attempts

Invalid requests return appropriate HTTP error responses.

Recovery was tested by submitting an invalid enquiry followed by a valid enquiry. The invalid request was rejected, and the valid request was successfully processed.

## 8. Repeated Event Handling

Repeated enquiry submissions are currently treated as separate events.

For example, submitting the same enquiry twice creates two separate enquiry records.

This behavior was verified through an automated test.

The current implementation does not perform duplicate detection or deduplication.

## 9. Logging and Monitoring

Python's logging module records important workflow events.

Examples include:

- Enquiry received successfully
- Pitch generated
- Pitch approved
- Pitch rejected

Logs are stored in:

logs/workflow.log

Logging helps track workflow execution and troubleshoot errors.

The application uses a local mock environment and does not perform external business actions.

## 10. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Application status |
| GET | /health | Health check |
| POST | /enquiries | Submit enquiry |
| GET | /enquiries | Retrieve enquiry history |
| POST | /enquiries/{id}/generate-pitch | Generate pitch |
| POST | /pitches/{id}/approve | Approve pitch |
| POST | /pitches/{id}/reject | Reject pitch |

Interactive API documentation is available at:

http://127.0.0.1:8000/docs

## 11. Testing and Results

Automated tests were implemented using Pytest and FastAPI TestClient.

The test suite covers:

- Home endpoint
- Enquiry creation
- Consent validation
- Invalid email handling
- Pitch generation
- Pitch approval
- Pitch rejection
- Enquiry history
- Nonexistent enquiry handling
- Approval without pitch generation
- Rejection without pitch generation
- Repeated approval prevention
- Invalid event recovery
- Repeated enquiry submissions

Test execution command:

python -m pytest tests/ -v

Latest test result:

14 tests passed
0 tests failed

A dependency deprecation warning was observed during testing. It did not affect the test results.

## 12. Project Structure

AI_Automation/
|
|-- app/
|   |-- __init__.py
|   |-- main.py
|   |-- models.py
|   |-- pitch_generator.py
|   |-- approval.py
|   |-- logger.py
|
|-- frontend/
|   |-- app.py
|
|-- data/
|   |-- enquiries.json
|
|-- logs/
|   |-- workflow.log
|
|-- tests/
|   |-- test_api.py
|   |-- test_recovery.py
|   |-- test_repeated_events.py
|
|-- requirements.txt
|-- README.md
|-- IMPLEMENTATION_NOTES.md
|-- .gitignore

## 13. Setup and Execution

Install dependencies:

pip install -r requirements.txt

Start the backend:

python -m uvicorn app.main:app --reload

Start the frontend in another terminal:

python -m streamlit run frontend/app.py

Open the frontend:

http://localhost:8501

## 14. Future Enhancements

- LLM-based intelligent pitch generation.
- Database integration.
- Duplicate enquiry detection.
- Authentication and role-based access.
- Email integration with human approval.
- Cloud deployment.
- Improved monitoring and retry handling for future external integrations.

## 15. Conclusion

The project demonstrates an end-to-end pitch draft automation workflow with input validation, dynamic pitch generation, human approval, persistent local storage, activity logging, and automated testing.

The design keeps human decision-making in the approval stage and uses a simulated environment without real external business actions.
