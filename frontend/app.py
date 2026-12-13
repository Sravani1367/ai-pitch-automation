
import os
import streamlit as st
import requests


# ==========================================
# API CONFIGURATION
# ==========================================

try:
    API_URL = st.secrets["API_URL"]
except Exception:
    API_URL = os.getenv(
        "API_URL",
        "http://127.0.0.1:8000"
    )

API_URL = API_URL.rstrip("/")


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Pitch Automation",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Pitch Automation")

st.caption(
    "Customer Enquiry | Pitch Generation | Human Approval"
)

st.caption(f"Connected Backend: {API_URL}")


# ==========================================
# SESSION STATE
# ==========================================

if "enquiry_id" not in st.session_state:
    st.session_state.enquiry_id = None

if "pitch" not in st.session_state:
    st.session_state.pitch = None

if "approval_status" not in st.session_state:
    st.session_state.approval_status = "Not Generated"


# ==========================================
# API HELPER FUNCTIONS
# ==========================================

def get_enquiries():

    response = requests.get(
        f"{API_URL}/enquiries",
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if isinstance(result, list):
        enquiries = result

    elif isinstance(result, dict):

        enquiries = result.get("enquiries")

        if enquiries is None:
            raise ValueError(
                "Backend response does not contain "
                "'enquiries'. Received: "
                + str(result)[:1000]
            )

    else:
        raise ValueError(
            "Unexpected backend response format: "
            + str(result)[:1000]
        )

    if not isinstance(enquiries, list):
        raise ValueError(
            "The enquiries field is not a list."
        )

    return enquiries


def show_api_error(response):

    try:
        error_data = response.json()

        st.error(
            error_data.get(
                "detail",
                str(error_data)
            )
        )

    except ValueError:
        st.error(
            f"HTTP {response.status_code}: "
            f"{response.text[:1000]}"
        )


# ==========================================
# 1. CUSTOMER ENQUIRY
# ==========================================

st.header("1. Customer Enquiry")

with st.form("customer_enquiry_form"):

    name = st.text_input("Full Name")

    company = st.text_input("Company Name")

    email = st.text_input("Email Address")

    requirement = st.text_area(
        "Your Requirement"
    )

    opted_in = st.checkbox(
        "I consent to receive a business pitch."
    )

    submitted = st.form_submit_button(
        "Submit Enquiry"
    )


if submitted:

    if not all([
        name.strip(),
        company.strip(),
        email.strip(),
        requirement.strip()
    ]):
        st.warning("Please fill in all fields.")

    elif not opted_in:
        st.warning(
            "Consent is required to submit an enquiry."
        )

    else:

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
                timeout=20
            )

            if response.status_code == 200:

                result = response.json()

                st.session_state.enquiry_id = (
                    result["enquiry_id"]
                )

                st.session_state.pitch = None

                st.session_state.approval_status = (
                    "Not Generated"
                )

                st.success(
                    "Enquiry submitted successfully!"
                )

                st.info(
                    f"Your Enquiry ID: "
                    f"{result['enquiry_id']}"
                )

                st.rerun()

            else:
                show_api_error(response)

        except requests.exceptions.RequestException as error:

            st.error(
                f"Backend connection error: {error}"
            )

        except ValueError as error:

            st.error(str(error))


# ==========================================
# LOAD EXISTING ENQUIRIES
# ==========================================

try:

    all_enquiries = get_enquiries()

except requests.exceptions.RequestException as error:

    all_enquiries = []

    st.error(
        f"Unable to load enquiries: {error}"
    )

except (ValueError, TypeError) as error:

    all_enquiries = []

    st.error(
        f"Invalid enquiry response: {error}"
    )


# ==========================================
# 2. PITCH GENERATION
# ==========================================

st.divider()

st.header("2. Generate Business Pitch")


if all_enquiries:

    enquiry_options = {
        (
            f"ID: {item['enquiry_id']} | "
            f"{item['name']} | {item['company']}"
        ): item
        for item in all_enquiries
    }

    option_labels = list(enquiry_options.keys())

    # Select the current enquiry if available.

    default_index = 0

    if st.session_state.enquiry_id is not None:

        for index, item in enumerate(all_enquiries):

            if (
                item["enquiry_id"]
                == st.session_state.enquiry_id
            ):
                default_index = index
                break

    selected_label = st.selectbox(
        "Select an existing customer enquiry",
        option_labels,
        index=default_index,
        key="selected_enquiry"
    )

    selected_enquiry = enquiry_options[
        selected_label
    ]

    enquiry_id = selected_enquiry["enquiry_id"]

    st.session_state.enquiry_id = enquiry_id

    st.write(
        f"**Customer:** {selected_enquiry['name']}"
    )

    st.write(
        f"**Company:** {selected_enquiry['company']}"
    )

    st.write(
        f"**Requirement:** "
        f"{selected_enquiry['requirement']}"
    )

    # Restore previously generated pitch.

    saved_pitch = selected_enquiry.get("pitch")

    if saved_pitch:

        st.session_state.pitch = saved_pitch

        st.session_state.approval_status = (
            selected_enquiry.get(
                "approval_status",
                "Pending"
            )
        )

    else:

        st.session_state.pitch = None

        st.session_state.approval_status = (
            "Not Generated"
        )

    if st.button(
        "Generate Pitch",
        key="generate_pitch_button"
    ):

        try:

            response = requests.post(
                f"{API_URL}/enquiries/"
                f"{enquiry_id}/generate-pitch",
                timeout=60
            )

            if response.status_code == 200:

                result = response.json()

                st.session_state.pitch = (
                    result["pitch"]
                )

                st.session_state.approval_status = (
                    result["approval_status"]
                )

                st.success(
                    "Pitch generated successfully!"
                )

                st.rerun()

            else:
                show_api_error(response)

        except requests.exceptions.RequestException as error:

            st.error(
                f"Pitch generation error: {error}"
            )

    # Display saved or newly generated pitch.

    if st.session_state.pitch:

        st.text_area(
            "Generated Business Pitch",
            value=st.session_state.pitch,
            height=250,
            disabled=True,
            key=f"generated_pitch_{enquiry_id}"
        )

        st.write(
            "**Approval Status:** "
            f"{st.session_state.approval_status}"
        )

else:

    st.info(
        "No enquiries available. "
        "Submit an enquiry first."
    )


# ==========================================
# 3. HUMAN APPROVAL
# ==========================================

if (
    all_enquiries
    and st.session_state.pitch
):

    st.divider()

    st.header("3. Human Approval")

    st.info(
        "Review the generated pitch before "
        "approving or rejecting it."
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Approve Pitch",
            key="approve_button"
        ):

            try:

                response = requests.post(
                    f"{API_URL}/pitches/"
                    f"{st.session_state.enquiry_id}/approve",
                    timeout=20
                )

                if response.status_code == 200:

                    result = response.json()

                    st.session_state.approval_status = (
                        result.get(
                            "approval_status",
                            "Approved"
                        )
                    )

                    st.success(
                        "Pitch approved successfully!"
                    )

                    st.rerun()

                else:
                    show_api_error(response)

            except requests.exceptions.RequestException as error:

                st.error(
                    f"Approval error: {error}"
                )

    with col2:

        if st.button(
            "Reject Pitch",
            key="reject_button"
        ):

            try:

                response = requests.post(
                    f"{API_URL}/pitches/"
                    f"{st.session_state.enquiry_id}/reject",
                    timeout=20
                )

                if response.status_code == 200:

                    result = response.json()

                    st.session_state.approval_status = (
                        result.get(
                            "approval_status",
                            "Rejected"
                        )
                    )

                    st.warning(
                        "Pitch rejected successfully!"
                    )

                    st.rerun()

                else:
                    show_api_error(response)

            except requests.exceptions.RequestException as error:

                st.error(
                    f"Rejection error: {error}"
                )


# ==========================================
# 4. ENQUIRY HISTORY
# ==========================================

st.divider()

st.header("4. Enquiry History")


if st.button(
    "Refresh Enquiry History",
    key="history_button"
):

    try:

        enquiries = get_enquiries()

        st.success(
            f"Total Enquiries: {len(enquiries)}"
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
                enquiry_ids,
                key="history_enquiry_select"
            )

            selected_item = next(
                item
                for item in enquiries
                if item["enquiry_id"] == selected_id
            )

            st.write(
                f"**Customer:** {selected_item['name']}"
            )

            st.write(
                f"**Company:** {selected_item['company']}"
            )

            st.write(
                "**Approval Status:** "
                f"{selected_item.get('approval_status', 'Not Generated')}"
            )

            if selected_item.get("pitch"):

                st.text_area(
                    "Saved Business Pitch",
                    value=selected_item["pitch"],
                    height=200,
                    disabled=True,
                    key=f"history_pitch_{selected_id}"
                )

            else:

                st.info(
                    "Pitch has not been generated yet."
                )

        else:

            st.info("No enquiries found.")

    except requests.exceptions.RequestException as error:

        st.error(
            f"History retrieval failed: {error}"
        )

    except (ValueError, TypeError, KeyError) as error:

        st.error(
            f"Unable to process enquiry history: {error}"
        )
