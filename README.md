# AI-Powered Document Question Answering System Using RAG

## Project Overview

The AI-Powered Document Question Answering System is a web application that allows authenticated users to upload PDF documents and ask questions based on their content.

The application uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded documents and generate context-grounded answers with associated source references.

The system uses Streamlit for the frontend, FastAPI for the backend, and MySQL for storing user and document information.

PDF content is extracted using PyPDF, cleaned, and divided into overlapping chunks using LangChain Text Splitters. Sentence Transformers (`all-MiniLM-L6-v2`) generates 384-dimensional embeddings locally, and FAISS performs similarity-based retrieval.

Groq's `openai/gpt-oss-20b` model generates answers using the retrieved document context.

The application also includes JWT-based authentication, document ownership validation, source tracking, and fallback handling when the requested information is unavailable.

## Problem Statement

Organizations maintain large amounts of information in PDF documents, such as company policies, guidelines, reports, and technical manuals.

Finding specific information manually requires users to search through multiple pages, which can be time-consuming and inefficient. Traditional keyword-based searches may also fail to identify relevant information when users phrase their questions differently from the document content.

This project addresses these challenges by developing an AI-powered document question-answering application using Retrieval-Augmented Generation (RAG).

It retrieves relevant information from uploaded PDF documents and generates context-grounded answers, helping users find information more efficiently.

The application also provides retrieved source references so users can identify the document content used during the question-answering process.

## Project Objectives

The main objective of this project is to develop a secure, AI-powered document question-answering web application using Retrieval-Augmented Generation (RAG).

The specific objectives are:

- Implement user registration and login with password hashing and JWT-based authentication.
- Allow authenticated users to upload and manage PDF documents.
- Extract and process text from uploaded PDF documents.
- Divide extracted text into overlapping chunks for effective information retrieval.
- Generate semantic embeddings using Sentence Transformers.
- Retrieve relevant document content using FAISS similarity search.
- Generate context-grounded answers using a Large Language Model (LLM).
- Provide source references, page numbers, chunk IDs, and retrieved text.
- Restrict document access based on user ownership.
- Return a predefined fallback response when the requested information cannot be found in the retrieved context.

## Key Features

### 1. User Authentication

- User registration and login.
- Password hashing using bcrypt.
- JWT-based authentication.
- Protected API endpoints.

### 2. PDF Document Management

- Upload PDF documents through the web interface.
- Maximum file upload size of 10 MB.
- Validate PDF file extension and file signature.
- Generate individual FAISS index and metadata files for uploaded documents.
- View uploaded documents associated with the authenticated user.

### 3. Intelligent Document Question Answering

- Extract text from PDF documents using PyPDF.
- Split extracted text into overlapping chunks using LangChain Text Splitters.
- Generate local semantic embeddings using Sentence Transformers (`all-MiniLM-L6-v2`).
- Retrieve relevant document chunks using FAISS similarity search.
- Generate context-grounded answers using Groq (`openai/gpt-oss-20b`).

### 4. Source and Retrieval Tracking

- Display the retrieved source document filename.
- Provide relevant page numbers and chunk IDs.
- Display the text content of retrieved chunks.
- Retain retrieved source information when the LLM returns the fallback response, if chunks were retrieved.
- Return a predefined fallback response when the requested information is unavailable.

**Note:** Retrieved sources represent chunks selected by the similarity search process. They do not automatically guarantee that those chunks support the final answer.

### 5. User Data Isolation

- Associate uploaded documents with their respective owners.
- Restrict document access based on authenticated user identity.
- Prevent users from accessing documents belonging to other users.

## Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python 3.10 |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Authentication | JWT, Passlib, bcrypt |
| PDF Processing | PyPDF |
| Text Chunking | LangChain Text Splitters |
| Embedding Model | Sentence Transformers (`all-MiniLM-L6-v2`) |
| Vector Similarity Search | FAISS |
| LLM | Groq (`openai/gpt-oss-20b`) |
| API Testing | Python Requests |
| Environment Management | python-dotenv |
| Version Control | Git and GitHub |

## System Architecture

The application follows a client-server architecture with an integrated Retrieval-Augmented Generation (RAG) pipeline.

### Architecture Components

1. **Frontend – Streamlit**
   - Provides the user interface for registration, login, PDF uploads, and document-based questions.
   - Communicates with the backend through HTTP API requests.

2. **Backend – FastAPI**
   - Handles authentication, document uploads, and question-answering requests.
   - Validates user access and processes application logic.

3. **Database – MySQL**
   - Stores user account information and document metadata.
   - Maintains document ownership through user relationships.

4. **Document Processing**
   - Extracts text from uploaded PDFs using PyPDF.
   - Cleans and splits extracted text into overlapping chunks.
   - Generates embeddings using Sentence Transformers.

5. **Vector Retrieval – FAISS**
   - Stores document embeddings in individual FAISS index files.
   - Retrieves relevant document chunks based on semantic similarity.
   - Uses associated JSON metadata to identify source information.

6. **Answer Generation – Groq**
   - Receives retrieved document context and the user's question.
   - Generates answers using the `openai/gpt-oss-20b` model.
   - Returns a predefined fallback response when the requested information is unavailable in the retrieved context.

### Data Flow

User → Streamlit Frontend → FastAPI Backend → Authentication and Document Processing → FAISS Retrieval → Groq Answer Generation → Response and Retrieved Sources → Streamlit Frontend

## RAG Pipeline

The application uses a Retrieval-Augmented Generation (RAG) pipeline to answer questions based on uploaded PDF documents.

### 1. Document Indexing

1. An authenticated user uploads a PDF document.
2. PyPDF extracts text from the PDF pages.
3. Extracted text is cleaned and processed.
4. LangChain Text Splitters divides the text into chunks using a chunk size of 500 characters and an overlap of 100 characters.
5. Sentence Transformers (`all-MiniLM-L6-v2`) generates 384-dimensional embeddings for the chunks.
6. FAISS stores the embeddings in an individual index for the uploaded document.
7. Document metadata, including source filename, page number, and chunk ID, is stored separately in a JSON file.

### 2. Question Retrieval

1. The user submits a question about an uploaded document.
2. The question is converted into a 384-dimensional embedding using the same embedding model.
3. FAISS performs similarity search against the document index.
4. The application retrieves up to 5 candidate chunks.
5. A similarity threshold of 0.52 is applied to filter the retrieved chunks.

**Note:** The similarity threshold is an experimental configuration and has not been established through a formal benchmark.

### 3. Answer Generation

1. Retrieved chunks are combined into context.
2. The question and retrieved context are passed to the Groq API.
3. The `openai/gpt-oss-20b` model generates an answer using the provided context.
4. The application returns the generated answer along with the retrieved source information.

### 4. Fallback Handling

The application uses the following fallback response:

`The document does not contain this information.`

The fallback is returned in two situations:

- When no document chunks pass the retrieval similarity threshold, the application returns the fallback response without retrieved sources.
- When chunks are retrieved but do not contain enough information to answer the question, the LLM is instructed to return the fallback response. The retrieved source information may still be displayed.

Retrieved chunks indicate semantic similarity, not necessarily answer-supporting evidence.

## Project Folder Structure

```text
document_QA_system/
│
├── app/
│   ├── auth_schemas.py
│   ├── build_upload_index.py
│   ├── chunking.py
│   ├── create_tables.py
│   ├── database.py
│   ├── embeddings.py
│   ├── main.py
│   ├── models.py
│   ├── pdf_loader.py
│   ├── rag.py
│   ├── security.py
│   ├── text_cleaner.py
│   └── test_*.py
│
├── frontend/
│   ├── app.py
│   ├── pages/
│   └── services/
│       └── api.py
│
├── .streamlit/
│   └── config.toml
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

### Important Files

| File | Purpose |
|---|---|
| `app/main.py` | FastAPI application and API endpoints |
| `app/database.py` | Database connection and configuration |
| `app/models.py` | SQLAlchemy database models |
| `app/security.py` | Password hashing and JWT authentication |
| `app/auth_schemas.py` | Authentication request and response schemas |
| `app/pdf_loader.py` | PDF text extraction |
| `app/text_cleaner.py` | Extracted text cleaning |
| `app/chunking.py` | Text chunking |
| `app/embeddings.py` | Embedding generation |
| `app/build_upload_index.py` | Document indexing |
| `app/rag.py` | Retrieval and answer generation |
| `frontend/app.py` | Streamlit user interface |
| `frontend/services/api.py` | Frontend-to-backend API communication |
| `requirements.txt` | Project dependencies |
| `.env.example` | Environment variable template |

## Installation and Setup

### Prerequisites

Make sure the following tools are installed:

- Python 3.10
- MySQL Server 8.0
- Git
- Groq API key

### 1. Clone the Repository

```bash
git clone https://github.com/Ameersha1007/document_QA_system.git
cd document_QA_system
```

### 2. Create and Activate a Virtual Environment

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

Make sure the virtual environment is activated.

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory using the provided `.env.example` template.

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Open the `.env` file and configure your own values:

```env
GROQ_API_KEY=your_groq_api_key
DATABASE_URL=mysql+pymysql://username:password@localhost/document_qa_db
```

Replace the placeholder values with your actual Groq API key and MySQL credentials.

**Important:** Never upload your `.env` file or expose your API keys on GitHub.

### 5. Create the MySQL Database

Open MySQL Workbench and execute:

```sql
CREATE DATABASE document_qa_db;
```

After creating the database, make sure your `.env` file contains the correct database connection URL.

Navigate to the project root directory and execute:

```bash
python -m app.create_tables
```

This creates the required database tables using SQLAlchemy models.

### 6. Run the Application

#### Start the FastAPI Backend

Open the first terminal in the project root directory and execute:

```bash
uvicorn app.main:app --reload
```

Backend API:

`http://127.0.0.1:8000`

FastAPI Swagger Documentation:

`http://127.0.0.1:8000/docs`

#### Start the Streamlit Frontend

Open a second terminal, navigate to the project root directory, and activate the virtual environment.

Execute:

```bash
python -m streamlit run frontend/app.py
```

Frontend URL:

`http://localhost:8501`

**Note:** The Sentence Transformers model may need to be downloaded the first time it is loaded. Internet access may be required for the initial model download.

## How to Use

1. Open the Streamlit application in your browser.
2. Register a new account using a username and password.
3. Log in using your registered credentials.
4. Upload a PDF document (maximum size: 10 MB).
5. Select an uploaded document from the document list.
6. Enter a question related to the selected PDF.
7. Submit the question.
8. View the generated answer along with the retrieved source filename, page number, chunk ID, and retrieved text when available.

If the requested information is unavailable, the application returns:

`The document does not contain this information.`

## Security Features

- **Password Hashing:** User passwords are hashed using bcrypt.
- **JWT Authentication:** JSON Web Tokens are used to authenticate users.
- **Protected API Endpoints:** Authentication is required for protected operations.
- **Document Ownership:** Users can access only their own uploaded documents.
- **File Size Validation:** PDF uploads are restricted to a maximum size of 10 MB.
- **PDF Validation:** Uploaded files are validated using their extension and PDF file signature.
- **Environment Variables:** API keys and database credentials are configured through a `.env` file instead of being hardcoded in the source code.
- **Input Validation:** Request data is validated using Pydantic schemas.

## Limitations

- Supports PDF documents only.
- Maximum PDF upload size is limited to 10 MB.
- Scanned PDFs and image-based documents may require OCR support.
- Answer quality depends on PDF text extraction, chunking, embedding quality, and retrieval accuracy.
- The similarity threshold is experimental and may require further evaluation.
- Embedding generation uses the locally loaded Sentence Transformers model, while answer generation depends on the external Groq API.
- Groq API availability and rate limits may affect question-answering requests.
- The application has not yet been deployed to a production environment.

## Future Improvements

- **OCR Integration:** Support scanned PDFs and image-based documents using Optical Character Recognition.
- **Advanced Retrieval:** Improve retrieval accuracy using hybrid search and reranking techniques.
- **API Reliability:** Implement retry mechanisms and rate-limit handling for external AI API requests.
- **Improved File Processing:** Implement atomic file operations to improve index and metadata storage reliability.
- **Logging and Monitoring:** Improve structured logging and application monitoring.
- **Database Migrations:** Integrate Alembic for managing database schema changes.
- **Deployment:** Deploy the application using cloud infrastructure and containerization with Docker.
- **Scalability:** Optimize document processing and retrieval for larger document collections.

## Author

Developed as an academic project to explore Python backend development, document processing, semantic search, and Retrieval-Augmented Generation (RAG).