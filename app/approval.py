
def approve_pitch(enquiry):
    enquiry["approval_status"] = "Approved"

    return {
        "message": "Pitch approved by human",
        "approval_status": "Approved"
    }


def reject_pitch(enquiry):
    enquiry["approval_status"] = "Rejected"

    return {
        "message": "Pitch rejected by human",
        "approval_status": "Rejected"
    }
