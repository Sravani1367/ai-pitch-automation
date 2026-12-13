
from fastapi import FastAPI, HTTPException
from pathlib import Path
import json

from app.models import Enquiry, EnquiryResponse
from app.pitch_generator import generate_pitch
from app.approval import approve_pitch, reject_pitch
from app.logger import log_event, log_error


app = FastAPI(
    title="AI Pitch Automation",
    description="Automated pitch generation with human approval",
    version="1.0.0"
)


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "enquiries.json"

DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

if not DATA_FILE.exists():
    DATA_FILE.write_text("[]", encoding="utf-8")


# READ ENQUIRIES
def read_enquiries():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# SAVE ENQUIRIES
def save_enquiries(enquiries):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(enquiries, file, indent=4)


# FIND ENQUIRY BY ID
def find_enquiry(enquiries, enquiry_id):
    return next(
        (
            item for item in enquiries
            if item["enquiry_id"] == enquiry_id
        ),
        None
    )


# HOME ENDPOINT
@app.get("/")
def home():
    return {
        "message": "Welcome to AI Pitch Automation API",
        "status": "Running"
    }


# HEALTH CHECK
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# CREATE NEW ENQUIRY
@app.post("/enquiries", response_model=EnquiryResponse)
def create_enquiry(enquiry: Enquiry):

    if enquiry.opted_in is not True:
        raise HTTPException(
            status_code=400,
            detail="User consent is required."
        )

    try:
        enquiries = read_enquiries()

        enquiry_id = max(
            (item["enquiry_id"] for item in enquiries),
            default=0
        ) + 1

        enquiry_data = enquiry.model_dump(mode="json")
        enquiry_data["enquiry_id"] = enquiry_id

        enquiries.append(enquiry_data)
        save_enquiries(enquiries)

        log_event(f"Enquiry {enquiry_id} received successfully")

        return EnquiryResponse(
            message="Enquiry received successfully",
            enquiry_id=enquiry_id,
            status="Received"
        )

    except Exception as error:
        log_error(f"Enquiry creation failed: {error}")
        raise HTTPException(
            status_code=500,
            detail="Failed to save enquiry."
        )


# GET ALL ENQUIRIES - ENQUIRY HISTORY
@app.get("/enquiries")
def get_all_enquiries():

    try:
        enquiries = read_enquiries()

        return {
            "total_enquiries": len(enquiries),
            "enquiries": enquiries
        }

    except Exception as error:
        log_error(f"Failed to retrieve enquiries: {error}")

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve enquiries."
        )


# GENERATE PITCH
@app.post("/enquiries/{enquiry_id}/generate-pitch")
def create_pitch(enquiry_id: int):

    try:
        enquiries = read_enquiries()
        enquiry = find_enquiry(enquiries, enquiry_id)

        if enquiry is None:
            raise HTTPException(
                status_code=404,
                detail="Enquiry not found"
            )

        if enquiry.get("opted_in") is not True:
            raise HTTPException(
                status_code=403,
                detail="Consent is required to generate a pitch."
            )

        pitch = generate_pitch(enquiry)

        enquiry["pitch"] = pitch
        enquiry["approval_status"] = "Pending"

        save_enquiries(enquiries)

        log_event(f"Pitch generated for enquiry {enquiry_id}")

        return {
            "enquiry_id": enquiry_id,
            "pitch": pitch,
            "approval_status": "Pending"
        }

    except HTTPException:
        raise

    except Exception as error:
        log_error(f"Pitch generation failed for enquiry {enquiry_id}: {error}")

        raise HTTPException(
            status_code=500,
            detail="Pitch generation failed."
        )


# APPROVE PITCH
@app.post("/pitches/{enquiry_id}/approve")
def approve_enquiry_pitch(enquiry_id: int):

    try:
        enquiries = read_enquiries()
        enquiry = find_enquiry(enquiries, enquiry_id)

        if enquiry is None:
            raise HTTPException(
                status_code=404,
                detail="Enquiry not found"
            )

        if not enquiry.get("pitch"):
            raise HTTPException(
                status_code=400,
                detail="Generate a pitch before approving."
            )

        if enquiry.get("approval_status") != "Pending":
            raise HTTPException(
                status_code=400,
                detail="Only pending pitches can be approved."
            )

        result = approve_pitch(enquiry)
        save_enquiries(enquiries)

        log_event(f"Pitch approved for enquiry {enquiry_id}")

        return {
            "enquiry_id": enquiry_id,
            **result
        }

    except HTTPException:
        raise

    except Exception as error:
        log_error(f"Pitch approval failed for enquiry {enquiry_id}: {error}")

        raise HTTPException(
            status_code=500,
            detail="Pitch approval failed."
        )


# REJECT PITCH
@app.post("/pitches/{enquiry_id}/reject")
def reject_enquiry_pitch(enquiry_id: int):

    try:
        enquiries = read_enquiries()
        enquiry = find_enquiry(enquiries, enquiry_id)

        if enquiry is None:
            raise HTTPException(
                status_code=404,
                detail="Enquiry not found"
            )

        if not enquiry.get("pitch"):
            raise HTTPException(
                status_code=400,
                detail="Generate a pitch before rejecting."
            )

        if enquiry.get("approval_status") != "Pending":
            raise HTTPException(
                status_code=400,
                detail="Only pending pitches can be rejected."
            )

        result = reject_pitch(enquiry)
        save_enquiries(enquiries)

        log_event(f"Pitch rejected for enquiry {enquiry_id}")

        return {
            "enquiry_id": enquiry_id,
            **result
        }

    except HTTPException:
        raise

    except Exception as error:
        log_error(f"Pitch rejection failed for enquiry {enquiry_id}: {error}")

        raise HTTPException(
            status_code=500,
            detail="Pitch rejection failed."
        )
