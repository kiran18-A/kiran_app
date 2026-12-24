import hmac
import os

import streamlit as st
from dotenv import load_dotenv
from pymongo.errors import DuplicateKeyError, PyMongoError

from data.owner import add_owner_fact, get_owner_facts, update_owner_fact

load_dotenv()

st.set_page_config(
    page_title="Admin panel",
    page_icon="⚙️",
    layout="centered",
)

st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(ellipse at 50% -20%, rgba(123, 91, 190, 0.2), #0b0d12 55%);
    }
    [data-testid="stMainBlockContainer"] {
        max-width: 800px;
        padding-top: 3rem;
    }
    .admin-subtitle {
        color: #a6a8b7;
        line-height: 1.7;
        margin-bottom: 2rem;
    }
    [data-testid="stForm"] {
        padding: 1.25rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 18px;
        background: rgba(17, 19, 28, 0.7);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Admin panel")
st.markdown(
    '<p class="admin-subtitle">Add or edit the personal details that the chat uses. '
    "The main chat remains available without signing in.</p>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.caption("Admin access")
    st.divider()
    if st.session_state.get("admin_authenticated", False):
        if st.button("Lock admin panel", use_container_width=True):
            st.session_state.admin_authenticated = False
            st.rerun()

if not st.session_state.get("admin_authenticated", False):
    with st.form("admin_login_form"):
        username = st.text_input("Admin username", key="admin_username")
        password = st.text_input(
            "Admin password",
            type="password",
            key="admin_password",
        )
        login = st.form_submit_button("Unlock admin panel", use_container_width=True)

    if login:
        expected_username = os.getenv("ADMIN_USERNAME", "")
        expected_password = os.getenv("ADMIN_PASSWORD", "")
        if not expected_username or not expected_password:
            st.error("Set ADMIN_USERNAME and ADMIN_PASSWORD in your local .env file.")
        else:
            credentials_match = hmac.compare_digest(
                username.encode("utf-8"),
                expected_username.encode("utf-8"),
            ) & hmac.compare_digest(
                password.encode("utf-8"),
                expected_password.encode("utf-8"),
            )
            if credentials_match:
                st.session_state.admin_authenticated = True
                st.rerun()
            else:
                st.error("Admin username or password is incorrect.")
    st.stop()

try:
    profile_records = get_owner_facts()
except RuntimeError as error:
    st.error(str(error))
    st.stop()
except PyMongoError:
    st.error("Could not load profile details. Check the MongoDB connection.")
    st.stop()

notice = st.session_state.pop("profile_admin_notice", None)
if notice:
    st.success(notice)

st.subheader("Add information")
with st.form("add_profile_fact_form"):
    category = st.text_input("Category", key="new_profile_category")
    field = st.text_input("Information", key="new_profile_field")
    value = st.text_area("Details", key="new_profile_value")
    add_fact = st.form_submit_button("Add information", use_container_width=True)

if add_fact:
    try:
        add_owner_fact(category, field, value)
    except ValueError as error:
        st.error(str(error))
    except DuplicateKeyError:
        st.error("That information field already exists in this category.")
    except PyMongoError:
        st.error("Could not add this information. Please try again.")
    else:
        st.session_state.profile_admin_notice = "Profile information added."
        st.rerun()

if not profile_records:
    st.info("Add your first profile detail above.")
else:
    st.divider()
    st.subheader("Edit information")
    facts_by_id = {fact["id"]: fact for fact in profile_records}
    selected_id = st.selectbox(
        "Select information to edit",
        list(facts_by_id),
        format_func=lambda fact_id: (
            f"{facts_by_id[fact_id]['category']} — {facts_by_id[fact_id]['field']}"
        ),
    )
    selected_fact = facts_by_id[selected_id]
    with st.form(f"edit_profile_fact_{selected_id}"):
        edited_category = st.text_input(
            "Category",
            value=selected_fact["category"],
            key=f"edit_category_{selected_id}",
        )
        edited_field = st.text_input(
            "Information",
            value=selected_fact["field"],
            key=f"edit_field_{selected_id}",
        )
        edited_value = st.text_area(
            "Details",
            value=selected_fact["value"],
            key=f"edit_value_{selected_id}",
        )
        save_fact = st.form_submit_button("Save changes", use_container_width=True)

    if save_fact:
        try:
            update_owner_fact(
                selected_id,
                edited_category,
                edited_field,
                edited_value,
            )
        except ValueError as error:
            st.error(str(error))
        except RuntimeError as error:
            st.error(str(error))
        except DuplicateKeyError:
            st.error("That information field already exists in this category.")
        except PyMongoError:
            st.error("Could not update this information. Please try again.")
        else:
            st.session_state.profile_admin_notice = "Profile information updated."
            st.rerun()
