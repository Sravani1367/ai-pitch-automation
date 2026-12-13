
import os
import streamlit as st
import requests

# Read deployed API URL from Streamlit secrets or environment variable.
try:
    API_URL = st.secrets["API_URL"]
except Exception:
    API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

API_URL = API_URL.rstrip("/")

# PAGE CONFIGURATION
st.set_page_config(
    page_title="AI Pitch Automation",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Pitch Automation")
st.caption("Customer Enquiry | Pitch Generation | Human Approval")

# SESSION STATE
if "enquiry_id" not in st.session_state:
    st.session_state.enquiry_id = None

if "pitch" not in st.session_state:
    st.session_state.pitch = None

if "approval_status" not in st.session_state:
    st.session_state.approval_status = "Not Generated"


# ==========================================
# 1. CUSTOMER ENQUIRY
# ==========================================

st.header("1. Customer Enquiry")

with st.form("customer_enquiry_form"):

    name = st.text_input("Full Name")
    company = st.text_input("Company Name")
    email = st.text_input("Email Address")
    requirement = st.text_area("Your Requirement")

    opted_in = st.checkbox(
        "I consent to receive a business pitch."
    )

    submitted = st.form_submit_button("Submit Enquiry")

if submitted:

    enquiry_data = {
        "name": name,
        "company": company,
        "email": email,
        "requirement": requirement,
        "opted_in": opted_in
    }

    try:
        response = requests.post(
            f"{API_URL}/enquiries",
            json=enquiry_data,
            timeout=10
        )

        if response.status_code == 200:

            result = response.json()

            st.session_state.enquiry_id = result["enquiry_id"]
            st.session_state.pitch = None
            st.session_state.approval_status = "Not Generated"

            st.success("Enquiry submitted successfully!")

            st.info(
                f"Your Enquiry ID: {result['enquiry_id']}"
            )

        else:
            st.error(
                response.json().get(
                    "detail",
                    "Enquiry submission failed."
                )
            )

    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to FastAPI. Check the backend URL.")

    except requests.exceptions.RequestException as error:
        st.error(f"Request failed: {error}")


# ==========================================
# 2. PITCH GENERATION
# ==========================================

st.divider()

st.header("2. Generate Business Pitch")

enquiry_id = st.session_state.enquiry_id

if enquiry_id is not None:

    st.write(f"Current Enquiry ID: **{enquiry_id}**")

    if st.button("Generate Pitch", key="generate_pitch_button"):

        try:
            response = requests.post(
                f"{API_URL}/enquiries/{enquiry_id}/generate-pitch",
                timeout=10
            )

            if response.status_code == 200:

                result = response.json()

                st.session_state.pitch = result["pitch"]
                st.session_state.approval_status = "Pending"

                st.success("Pitch generated successfully!")

            else:
                st.error(
                    response.json().get(
                        "detail",
                        "Pitch generation failed."
                    )
                )

        except requests.exceptions.RequestException as error:
            st.error(f"Request failed: {error}")

else:
    st.info("Submit an enquiry first to generate a pitch.")


# ==========================================
# 3. HUMAN APPROVAL
# ==========================================

if st.session_state.pitch:

    st.divider()

    st.header("3. Human Approval")

    st.text_area(
        "Generated Business Pitch",
        value=st.session_state.pitch,
        height=250,
        disabled=True
    )

    st.info("Review the pitch before approving or rejecting it.")

    col1, col2 = st.columns(2)

    with col1:

        if st.button("Approve Pitch", key="approve_button"):

            try:
                response = requests.post(
                    f"{API_URL}/pitches/{enquiry_id}/approve",
                    timeout=10
                )

                if response.status_code == 200:

                    st.session_state.approval_status = "Approved"

                    st.success("Pitch approved successfully!")

                else:
                    st.error(
                        response.json().get(
                            "detail",
                            "Approval failed."
                        )
                    )

            except requests.exceptions.RequestException as error:
                st.error(f"Request failed: {error}")

    with col2:

        if st.button("Reject Pitch", key="reject_button"):

            try:
                response = requests.post(
                    f"{API_URL}/pitches/{enquiry_id}/reject",
                    timeout=10
                )

                if response.status_code == 200:

                    st.session_state.approval_status = "Rejected"

                    st.warning("Pitch rejected successfully!")

                else:
                    st.error(
                        response.json().get(
                            "detail",
                            "Rejection failed."
                        )
                    )

            except requests.exceptions.RequestException as error:
                st.error(f"Request failed: {error}")

    st.write(
        f"**Approval Status:** {st.session_state.approval_status}"
    )


# ==========================================
# 4. ENQUIRY HISTORY
# ==========================================

st.divider()

st.header("4. Enquiry History")

if st.button("Refresh Enquiry History", key="history_button"):

    try:
        response = requests.get(
            f"{API_URL}/enquiries",
            timeout=10
        )

        if response.status_code == 200:

            result = response.json()
            enquiries = result["enquiries"]

            st.success(
                f"Total Enquiries: {result['total_enquiries']}"
            )

            if enquiries:

                history = []

                for item in enquiries:

                    history.append({
                        "Enquiry ID": item["enquiry_id"],
                        "Customer": item["name"],
                        "Company": item["company"],
                        "Email": item["email"],
                        "Pitch Status": (
                            "Generated"
                            if item.get("pitch")
                            else "Not Generated"
                        ),
                        "Approval Status": item.get(
                            "approval_status",
                            "Not Generated"
                        )
                    })

                st.dataframe(
                    history,
                    use_container_width=True,
                    hide_index=True
                )

                st.subheader("View Individual Pitch")

                enquiry_ids = [
                    item["enquiry_id"]
                    for item in enquiries
                ]

                selected_id = st.selectbox(
                    "Select Enquiry ID",
                    enquiry_ids
                )

                selected_enquiry = next(
                    item for item in enquiries
                    if item["enquiry_id"] == selected_id
                )

                st.write(
                    f"**Customer:** {selected_enquiry['name']}"
                )

                st.write(
                    f"**Company:** {selected_enquiry['company']}"
                )

                st.write(
                    f"**Approval Status:** "
                    f"{selected_enquiry.get('approval_status', 'Not Generated')}"
                )

                if selected_enquiry.get("pitch"):

                    st.text_area(
                        "Saved Business Pitch",
                        value=selected_enquiry["pitch"],
                        height=200,
                        disabled=True,
                        key="history_pitch_display"
                    )

                else:
                    st.info("Pitch has not been generated yet.")

            else:
                st.info("No enquiries found.")

        else:
            st.error("Failed to retrieve enquiry history.")

    except requests.exceptions.RequestException as error:
        st.error(f"Request failed: {error}")
