import streamlit as st
import requests

from services.api import (
    register_user,
    login_user,
    upload_pdf,
    get_my_documents,
    ask_question
)


# --------------------------------
# 1. Page Configuration
# --------------------------------

st.set_page_config(
    page_title="Document QA System",
    page_icon="📄",
    layout="wide"
)


# --------------------------------
# 2. Session State Initialization
# --------------------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "username" not in st.session_state:
    st.session_state.username = None


# --------------------------------
# 3. Application Heading
# --------------------------------

st.title("AI Powered Document Question Answering System Using RAG")

st.write(
   "Upload your PDF documents and ask questions "
   "to get answers based on the document content."
)

st.info("AI-powered document question answering "
"with source-based evidence using RAG")


# --------------------------------
# 4. Dashboard Section
# --------------------------------

if st.session_state.logged_in:

    st.header("Dashboard")

    st.success(
        f"Welcome, {st.session_state.username}!"
    )

    st.write("You are successfully logged in.")

    # --------------------------------
    # 4.1 Upload Document
    # --------------------------------

    st.divider()
    st.subheader("Upload Document")

    MAX_FILE_SIZE = 10 * 1024 * 1024

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if st.button("Upload PDF"):

        if uploaded_file is None:
            st.warning("Please select a PDF file.")

        elif uploaded_file.size > MAX_FILE_SIZE:
            st.error("PDF file size must not exceed 10 MB.")

        else:
            try:
                response = upload_pdf(
                    st.session_state.access_token,
                    uploaded_file
                )

            except requests.exceptions.ReadTimeout:
                st.warning(
                    "Upload is taking longer than expected. "
                    "Please check My Documents before retrying."
                )

            except requests.exceptions.RequestException as e:
                st.error(f"Backend connection failed: {e}")

            else:
                if response.status_code == 200:

                    try:
                        result = response.json()

                        st.success("PDF uploaded successfully!")
                        st.json(result)

                    except ValueError:
                        st.warning(
                            "PDF upload completed, but "
                            "invalid response received."
                        )

                elif response.status_code == 409:
                    st.warning(
                        "You have already uploaded a file "
                        "with this name."
                    )

                else:
                    st.error(
                        f"Upload failed: {response.text}"
                    )

    # --------------------------------
    # 4.2 My Documents
    # --------------------------------

    st.divider()
    st.subheader("My Documents")

    documents = []

    try:
        response = get_my_documents(
            st.session_state.access_token
        )

        if response.status_code == 200:

            documents = response.json().get(
                "documents", []
            )

            if documents:

                for document in documents:
                    st.write(
                        f"📄 {document['filename']} "
                        f"(ID: {document['document_id']})"
                    )

            else:
                st.info("No documents uploaded yet.")

        else:
            st.error(
                f"Unable to fetch documents: "
                f"{response.status_code}"
            )

    except requests.exceptions.Timeout:
        st.error(
            "Document fetching timed out. Please try again."
        )

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection failed: {e}")

    except ValueError:
        st.error(
            "Invalid response received from backend."
        )

    # --------------------------------
    # 4.3 Ask Question
    # --------------------------------

    st.divider()
    st.subheader("Ask a Question")

    if documents:

        selected_filename = st.selectbox(
            "Select a PDF",
            [doc["filename"] for doc in documents]
        )

        question = st.text_area(
            "Enter your question",
            placeholder="Ask something about your document..."
        )

        if st.button("Ask Question"):

            if question.strip():

                try:
                    with st.spinner("Generating answer..."):

                        response = ask_question(
                            st.session_state.access_token,
                            selected_filename,
                            question
                        )

                    if response.status_code == 200:

                        result = response.json()

                        if not isinstance(result, dict):
                            st.error(
                                "Invalid response received from backend."
                            )

                        else:
                            answer = result.get("answer")
                            sources = result.get("sources", [])

                            if not answer:
                                st.error(
                                    "Answer is missing from backend response."
                                )

                            else:
                                st.success(
                                    "Answer generated successfully!"
                                )

                                st.write("**Answer:**")
                                st.write(answer)

                                st.subheader("Sources & Evidence")

                                for source in sources:

                                    with st.expander(
                                        f"{source['filename']} "
                                        f"- Page {source['page']}"
                                    ):

                                        st.write("**Evidence:**")
                                        st.info(source["evidence"])

                    else:
                        try:
                            error_message = response.json().get(
                                "detail", response.text
                            )

                        except ValueError:
                            error_message = response.text

                        st.error(
                            f"Request failed "
                            f"({response.status_code}): "
                            f"{error_message}"
                        )

                except requests.exceptions.Timeout:
                    st.error(
                        "Request timed out. Please try again."
                    )

                except requests.exceptions.RequestException as e:
                    st.error(
                        f"Backend connection failed: {e}"
                    )

                except (ValueError, KeyError, TypeError):
                    st.error(
                        "Invalid response format received from backend."
                    )

            else:
                st.warning("Please enter a question.")

    else:
        st.info("Upload a PDF document first.")

    # --------------------------------
    # 4.4 Logout
    # --------------------------------

    st.divider()

    if st.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.access_token = None
        st.session_state.username = None

        st.rerun()

    st.stop()


# --------------------------------
# 5. Login and Register Tabs
# --------------------------------

st.divider()

st.header("Welcome! Please Login or Register")

login_tab, register_tab = st.tabs(
    ["Login", "Register"]
)


# --------------------------------
# 6. Login Section
# --------------------------------

with login_tab:

    st.subheader("Login to Your Account")

    login_username = st.text_input(
        "Username",
        key="login_username"
    )

    login_password = st.text_input(
        "Password",
        type="password",
        key="login_password"
    )

    if st.button("Login"):

        if login_username.strip() and login_password:

            try:
                response = login_user(
                    login_username.strip(),
                    login_password
                )

                if response.status_code == 200:

                    token_data = response.json()

                    access_token = token_data.get(
                        "access_token"
                    )

                    if access_token:

                        st.session_state.logged_in = True
                        st.session_state.access_token = access_token
                        st.session_state.username = login_username.strip()

                        st.success("Login successful!")

                        st.rerun()

                    else:
                        st.error(
                            "Access token not received."
                        )

                else:
                    try:
                        error_message = response.json().get(
                            "detail", response.text
                        )

                    except ValueError:
                        error_message = response.text

                    st.error(
                        f"Login failed: {error_message}"
                    )

            except requests.exceptions.RequestException as e:
                st.error(
                    f"Backend connection failed: {e}"
                )

            except ValueError:
                st.error(
                    "Invalid response received from backend."
                )

        else:
            st.warning(
                "Please enter username and password."
            )


# --------------------------------
# 7. Register Section
# --------------------------------

with register_tab:

    st.subheader("Create a New Account")

    register_username = st.text_input(
        "Choose Username",
        key="register_username"
    )

    register_password = st.text_input(
        "Create Password",
        type="password",
        key="register_password"
    )

    if st.button("Register"):

        if register_username.strip() and register_password:

            try:
                response = register_user(
                    register_username.strip(),
                    register_password
                )

                if response.status_code in [200, 201]:

                    st.success(
                        "Registration successful!"
                    )

                else:
                    try:
                        error_message = response.json().get(
                            "detail", response.text
                        )

                    except ValueError:
                        error_message = response.text

                    st.error(
                        f"Registration failed: {error_message}"
                    )

            except requests.exceptions.RequestException as e:
                st.error(
                    f"Backend connection failed: {e}"
                )

        else:
            st.warning(
                "Please fill in all fields."
            )
