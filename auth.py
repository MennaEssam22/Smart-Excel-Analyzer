import streamlit as st
import requests
import firebase_admin

from firebase_admin import credentials, firestore
from pathlib import Path
from types import SimpleNamespace
from datetime import datetime, timezone


# =====================================
# Firebase Configuration
# =====================================

API_KEY = st.secrets["FIREBASE_API_KEY"]

BASE_URL = "https://identitytoolkit.googleapis.com/v1"

PROJECT_ROOT = Path(__file__).resolve().parent
SERVICE_ACCOUNT_DIR = PROJECT_ROOT / "secrets"


# =====================================
# Initialize Firebase Admin
# =====================================

@st.cache_resource
def initialize_firebase():

    if not firebase_admin._apps:

        # Cloud deployment: use Streamlit Secrets
        if "firebase_service_account" in st.secrets:

            service_account_info = dict(
                st.secrets["firebase_service_account"]
            )

            # Fix private key formatting
            private_key = service_account_info.get(
                "private_key", ""
            )

            private_key = (
                private_key
                .replace("\\n", "\n")
                .replace("\r\n", "\n")
                .strip()
            )

            if not private_key:
                raise ValueError(
                    "Firebase private key is missing from Secrets."
                )

            if (
                not private_key.startswith(
                    "-----BEGIN PRIVATE KEY-----"
                )
                or not private_key.endswith(
                    "-----END PRIVATE KEY-----"
                )
            ):
                raise ValueError(
                    "Firebase private key has an invalid PEM format. "
                    "Check the private_key value in Streamlit Secrets."
                )

            service_account_info["private_key"] = (
                private_key + "\n"
            )

            cred = credentials.Certificate(
                service_account_info
            )

        # Local development: use JSON file
        else:

            json_files = list(
                SERVICE_ACCOUNT_DIR.glob("*.json")
            )

            if not json_files:
                raise FileNotFoundError(
                    "Firebase Service Account JSON "
                    "was not found in the secrets folder."
                )

            if len(json_files) > 1:
                raise RuntimeError(
                    "More than one Firebase JSON file found."
                )

            cred = credentials.Certificate(
                str(json_files[0])
            )

        firebase_admin.initialize_app(cred)

    return firestore.client()


db = initialize_firebase()


# =====================================
# Firestore Connection Test
# =====================================

def test_firestore():

    try:

        st.info("Testing Firestore connection...")

        db.collection("connection_test").document(
            "test"
        ).set(
            {
                "status": "connected",
                "tested_at": datetime.now(timezone.utc)
            },
            timeout=15
        )

        st.success("Firestore connection successful!")

        return True

    except Exception as e:

        st.error(
            f"Firestore connection failed: "
            f"{type(e).__name__}: {e}"
        )

        return False


# =====================================
# Register
# =====================================

def register(username, email, password):

    try:

        response = requests.post(
            f"{BASE_URL}/accounts:signUp",
            params={"key": API_KEY},
            json={
                "email": email.strip(),
                "password": password,
                "returnSecureToken": True
            },
            timeout=20
        )

        data = response.json()

        if response.status_code != 200:

            st.error(
                data.get("error", {}).get(
                    "message",
                    "Registration failed."
                )
            )

            return None

        uid = data["localId"]
        id_token = data["idToken"]

        # Send Verification Email

        st.info("Sending verification email...")

        verification_response = requests.post(
            f"{BASE_URL}/accounts:sendOobCode",
            params={"key": API_KEY},
            json={
                "requestType": "VERIFY_EMAIL",
                "idToken": id_token
            },
            timeout=20
        )

        if verification_response.status_code != 200:

            st.warning(
                "Account created, but verification email "
                "could not be sent."
            )

        else:

            st.success(
                "Verification email sent successfully."
            )

        # Save User Profile in Firestore

        st.info("Saving user profile in Firestore...")

        try:

            user_ref = db.collection(
                "users"
            ).document(uid)

            user_ref.set(
                {
                    "username": username,
                    "email": email.strip(),
                    "plan": "free",
                    "payment_status": "unpaid",
                    "is_active": True
                },
                merge=True
            )

            st.success(
                "User profile saved in Firestore."
            )

        except Exception as e:

            st.warning(
                f"Firestore Error: {type(e).__name__}: {e}"
            )

        user = SimpleNamespace(
            uid=uid,
            email=email.strip(),
            display_name=username
        )

        return SimpleNamespace(user=user)

    except requests.exceptions.Timeout:

        st.error(
            "Registration connection timeout."
        )

        return None

    except Exception as e:

        st.error(
            f"Registration failed: {type(e).__name__}: {e}"
        )

        return None


# =====================================
# Login
# =====================================

def login(email, password):

    try:

        # Step 1: Firebase Authentication

        st.info(
            "Connecting to Firebase Authentication..."
        )

        response = requests.post(
            f"{BASE_URL}/accounts:signInWithPassword",
            params={"key": API_KEY},
            json={
                "email": email.strip(),
                "password": password,
                "returnSecureToken": True
            },
            timeout=20
        )

        data = response.json()

        st.info(
            "Firebase authentication response received."
        )

        if response.status_code != 200:

            error_message = data.get(
                "error", {}
            ).get(
                "message",
                "Login failed."
            )

            st.error(
                f"Firebase Error: {error_message}"
            )

            return False

        id_token = data["idToken"]
        uid = data["localId"]

        # Step 2: Verify Email

        st.info("Checking email verification...")

        verification_check = requests.post(
            f"{BASE_URL}/accounts:lookup",
            params={"key": API_KEY},
            json={"idToken": id_token},
            timeout=20
        )

        verification_data = verification_check.json()

        if verification_check.status_code != 200:

            st.error(
                "Could not verify account information."
            )

            return False

        user_data = verification_data["users"][0]

        if not user_data.get("emailVerified", False):

            st.warning(
                "Please verify your email before logging in."
            )

            return False

        username = (
            user_data.get("displayName", "")
            or email.split("@")[0]
        )

        # Step 3: Create Login Session

        user = {
            "uid": uid,
            "email": email.strip(),
            "display_name": username
        }

        st.session_state["user"] = user
        st.session_state["id_token"] = id_token
        st.session_state["refresh_token"] = data[
            "refreshToken"
        ]

        # Step 4: Save User Profile in Firestore

        st.info(
            "Saving user profile in Firestore..."
        )

        try:

            db.collection("users").document(uid).set(
                {
                    "username": username,
                    "email": email.strip(),
                    "plan": "free",
                    "payment_status": "unpaid",
                    "is_active": True
                },
                merge=True
            )

            st.success(
                "User profile saved in Firestore."
            )

        except Exception as e:

            st.warning(
                "Login succeeded, but Firestore profile "
                f"saving failed: {type(e).__name__}: {e}"
            )

        st.success(
            "Login session created successfully!"
        )

        return True

    except requests.exceptions.Timeout:

        st.error(
            "Connection timeout. Please check your internet connection."
        )

        return False

    except requests.exceptions.RequestException as e:

        st.error(
            f"Network error: {type(e).__name__}: {e}"
        )

        return False

    except Exception as e:

        st.error(
            f"Login failed: {type(e).__name__}: {e}"
        )

        return False


# =====================================
# Logout
# =====================================

def logout():

    st.session_state.pop("user", None)
    st.session_state.pop("id_token", None)
    st.session_state.pop("refresh_token", None)


# =====================================
# Login Status
# =====================================

def is_logged_in():

    return st.session_state.get("user") is not None


# =====================================
# Get User
# =====================================

def get_user():

    return st.session_state.get("user")


# =====================================
# Free Trial
# =====================================

def claim_free_trial(device_id):

    try:

        trial_ref = db.collection(
            "free_trials"
        ).document(device_id)

        transaction = db.transaction()

        @firestore.transactional
        def create_trial(transaction):

            snapshot = trial_ref.get(
                transaction=transaction
            )

            if snapshot.exists:
                return False

            transaction.set(
                trial_ref,
                {
                    "device_id": device_id,
                    "used_at": datetime.now(timezone.utc)
                }
            )

            return True

        return create_trial(transaction)

    except Exception as e:

        st.error(
            f"Free trial error: {e}"
        )

        return False


# =====================================
# Check Free Trial
# =====================================

def has_used_free_trial(device_id):

    try:

        trial_ref = db.collection(
            "free_trials"
        ).document(device_id)

        return trial_ref.get().exists

    except Exception as e:

        st.error(
            f"Trial verification error: {e}"
        )

        return False