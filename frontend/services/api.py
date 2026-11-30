import requests

BASE_URL = "http://127.0.0.1:8000"

def register_user(username, password):

    url = f"{BASE_URL}/register"

    data = {
        "username": username,
        "password": password
    }

    response = requests.post(
        url,
        json=data,
        timeout=10
    )

    return response


def login_user(username, password):

    url = f"{BASE_URL}/login"

    data = {
        "username": username,
        "password": password
    }

    response = requests.post(
        url,
        data=data,
        timeout=10
    )

    return response

# Get Current User
def get_current_user(access_token):

    url = f"{BASE_URL}/me"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=10
    )

    return response

# Upload PDF Function
def upload_pdf(access_token, uploaded_file):

    url = f"{BASE_URL}/upload"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            "application/pdf"
        )
    }

    response = requests.post(
        url,
        headers=headers,
        files=files,
        timeout=300
    )

    return response

# Get My Documents
def get_my_documents(access_token):

    url = f"{BASE_URL}/documents"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=10
    )

    return response

# Ask Question from Uploaded Document
def ask_question(access_token, filename, question):

    url = f"{BASE_URL}/ask-uploaded"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    params = {
        "filename": filename
    }

    data = {
        "question": question
    }

    response = requests.post(
        url,
        headers=headers,
        params=params,
        json=data,
        timeout=300
    )

    return response
