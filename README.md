# AI Pitch Automation

An automated pitch-drafting workflow built using **FastAPI and Streamlit**. It collects customer enquiries, validates the submitted information, generates personalized pitch drafts, and allows human approval before finalizing them.

## Project Overview

Businesses often spend time manually preparing responses to customer enquiries. This project simplifies that process by automating pitch drafting while keeping humans in control of the final approval.

## Features

- **Customer Enquiry Form:** Collects customer name, company, email, and requirements.
- **Input Validation:** Validates enquiry details using Pydantic.
- **Consent Verification:** Processes only enquiries with customer consent.
- **Automated Pitch Generation:** Creates personalized pitch drafts using Python templates.
- **Human-in-the-Loop Approval:** Allows users to approve or reject generated pitches
