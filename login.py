import hashlib
import hmac
import re
import secrets
from datetime import datetime, timezone

import streamlit as st
from pymongo.errors import DuplicateKeyError, PyMongoError

from database_panel import get_users_collection

PASSWORD_HASH_ITERATIONS = 600_000


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
    )
    return f"pbkdf2_sha256${PASSWORD_HASH_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    if len(password) > 128:
        return False
    try:
        algorithm, iterations_text, salt_text, digest_text = stored_hash.split("$")
        iterations = int(iterations_text)
        if algorithm != "pbkdf2_sha256" or not 1 <= iterations <= 1_000_000:
            return False
        salt = bytes.fromhex(salt_text)
        expected_digest = bytes.fromhex(digest_text)
    except (AttributeError, ValueError):
        return False

    actual_digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )
    return hmac.compare_digest(actual_digest, expected_digest)


def valid_email(email: str) -> bool:
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None


def render_login_page() -> None:
    _, auth_column, _ = st.columns([1, 1.4, 1])
    with auth_column:
        st.markdown(
            '<div class="brand"><span class="brand-mark">K</span> KA</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="auth-heading"><span class="eyebrow">YOUR IDEAS, IN ONE PLACE</span>'
            "<h1>Good ideas start here.</h1>"
            "<p>Sign in to pick up where you left off, or create an account to get started.</p></div>",
            unsafe_allow_html=True,
        )

        sign_in_tab, create_account_tab = st.tabs(["Sign in", "Create account"])
        with sign_in_tab:
            with st.form("sign_in_form"):
                login_email = st.text_input("Email", key="login_email").strip().lower()
                login_password = st.text_input(
                    "Password", type="password", key="login_password"
                )
                sign_in = st.form_submit_button("Sign in", use_container_width=True)
            if sign_in:
                try:
                    users = get_users_collection()
                    account = users.find_one(
                        {"email": login_email},
                        {"_id": 1, "password_hash": 1},
                    )
                except RuntimeError as error:
                    st.error(str(error))
                except PyMongoError:
                    st.error("Could not check your account. Please try again.")
                else:
                    if account and verify_password(
                        login_password, account.get("password_hash", "")
                    ):
                        st.session_state.authenticated_user = {
                            "id": str(account["_id"]),
                            "email": login_email,
                        }
                        st.rerun()
                    else:
                        st.error("Email or password is incorrect.")
        with create_account_tab:
            with st.form("create_account_form"):
                signup_email = st.text_input("Email", key="signup_email").strip().lower()
                signup_password = st.text_input(
                    "Password", type="password", key="signup_password"
                )
                confirm_password = st.text_input(
                    "Confirm password", type="password", key="confirm_password"
                )
                create_account = st.form_submit_button(
                    "Create account", use_container_width=True
                )

            if create_account:
                if not valid_email(signup_email):
                    st.error("Enter a valid email address.")
                elif len(signup_password) < 8:
                    st.error("Use a password with at least 8 characters.")
                elif len(signup_password) > 128:
                    st.error("Password must be 128 characters or fewer.")
                elif signup_password != confirm_password:
                    st.error("The passwords do not match.")
                else:
                    try:
                        users = get_users_collection()
                        users.insert_one(
                            {
                                "email": signup_email,
                                "password_hash": hash_password(signup_password),
                                "created_at": datetime.now(timezone.utc),
                            }
                        )
                    except RuntimeError as error:
                        st.error(str(error))
                    except DuplicateKeyError:
                        st.error("An account with this email already exists.")
                    except PyMongoError:
                        st.error("Could not create your account. Please try again.")
                    else:
                        st.success("Account created. You can now sign in.")