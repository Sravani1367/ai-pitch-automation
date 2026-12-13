
def generate_pitch(enquiry):

    name = enquiry["name"]
    company = enquiry["company"]
    requirement = enquiry["requirement"]

    pitch = f"""
Subject: Proposal for {company}

Hello {name},

Thank you for expressing interest in our services.

We understand that your requirement is:
{requirement}

We would be happy to discuss how our solutions
can help your organization achieve its goals.

Please let us know a convenient time for a discussion.

Best Regards,
AI Pitch Automation Team
"""

    return pitch.strip()
