from fastapi import FastAPI,HTTPException,UploadFile,File,Depends,status
from pydantic import BaseModel,Field,field_validator

from app.rag import generate_uploaded_answer
from pathlib import Path


from app.build_upload_index import build_index

from jose import JWTError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User,Document
from app.auth_schemas import RegisterRequest
from app.security import hash_password

from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from app.security import verify_password, create_access_token,decode_access_token

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = decode_access_token(token)
        user_id = int(payload.get("sub"))
    except (JWTError, TypeError, ValueError):
        raise credentials_exception

    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if user is None:
        raise credentials_exception

    return user


app = FastAPI(
    title="Document Question Answering System"
)


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1)

    @field_validator("question")
    @classmethod
    def validate_question(cls,value:str) -> str:
        value=value.strip()

        if not value:
            raise ValueError("Question cannot be empty.")

        return value


@app.get("/")
def home():
    return {
        "message": "Document QA API is running"
    }


PROJECT_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = PROJECT_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@app.post("/upload")
def upload_pdf(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Validate file
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )
    
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > MAX_FILE_SIZE:
       raise HTTPException(
        status_code=413,
        detail="PDF file size must not exceed 10 MB."
    )

    pdf_signature = file.file.read(5)

    if pdf_signature != b"%PDF-":
        raise HTTPException(
            status_code=400,
            detail="invalid PDF file"
        )

    file.file.seek(0)
    
    content = file.file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded PDF cannot be empty."
        )

    # 2. Create folder for this user
    user_dir = UPLOAD_DIR / f"user_{current_user.id}"
    user_dir.mkdir(parents=True, exist_ok=True)

    file_path = user_dir / Path(file.filename).name
    index_path = file_path.with_suffix(".index")
    metadata_path = file_path.with_suffix(".json")

    # 3. Reject duplicate filename for this user
    existing_document = (
        db.query(Document)
        .filter(
            Document.owner_id == current_user.id,
            Document.filename == file_path.name
        )
        .first()
    )

    if existing_document or file_path.exists():
        raise HTTPException(
            status_code=409,
            detail="You have already uploaded a file with this name."
        )

    try:
        # 4. Save PDF and build its index
        with file_path.open("wb") as buffer:
            buffer.write(content)

        result = build_index(file_path)

        # 5. Save document ownership in MySQL
        new_document = Document(
            filename=file_path.name,
            owner_id=current_user.id,
            index_path=result["index_path"],
            metadata_path=result["metadata_path"]
        )

        db.add(new_document)
        db.commit()
        db.refresh(new_document)

        return {
            "message": "PDF uploaded and indexed successfully",
            "document_id": new_document.id,
            "filename": new_document.filename
        }

    except HTTPException:
        raise

    except Exception as error:
        db.rollback()
        print("UPLOAD ERROR:", repr(error))

        # Remove files created by this failed upload
        for path in (index_path, metadata_path, file_path):
            try:
                if path.exists():
                    path.unlink()
            except OSError as cleanup_error:
                print("CLEANUP ERROR:", repr(cleanup_error))
                
        if isinstance(error, ValueError):
            raise HTTPException(
                status_code=400,
                detail=str(error)
            ) from error

        # Handle other unexpected errors
        raise HTTPException(
            status_code=500,
            detail="PDF indexing or database save failed. Please try again."
        ) from error
       



@app.post("/ask-uploaded")
def ask_uploaded_document(
    request: QuestionRequest,
    filename: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Find the document in the database
    document = (
        db.query(Document)
        .filter(
            Document.filename == Path(filename).name,
            Document.owner_id == current_user.id
        )
        .first()
    )

    # 2. Allow access only to the owner's document
    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Uploaded document not found."
        )

    # 3. Use the stored document path
    pdf_path = Path(document.index_path).with_suffix(".pdf")

    if not pdf_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Uploaded PDF file not found."
        )

    # 4. Generate the answer
    try:
        result = generate_uploaded_answer(
            request.question,
            pdf_path
        )

        return {
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error


@app.post("/register", status_code=201)
def register_user(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    existing_user = (
        db.query(User)
        .filter(User.username == request.username)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Username already exists."
        )

    hashed_password = hash_password(request.password)

    new_user = User(
        username=request.username,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully.",
        "user_id": new_user.id,
        "username": new_user.username
    }    


@app.post("/login")
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = (
        db.query(User)
        .filter(User.username == form_data.username)
        .first()
    )

    if not user or not verify_password(
        form_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(user_id=user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@app.get("/me")
def get_me(
    current_user: User = Depends(get_current_user)
):
    return {
        "user_id": current_user.id,
        "username": current_user.username
    }

@app.get("/documents")
def get_my_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    documents = (
        db.query(Document)
        .filter(Document.owner_id == current_user.id)
        .order_by(Document.id.desc())
        .all()
    )

    return {
        "documents": [
            {
                "document_id": document.id,
                "filename": document.filename
            }
            for document in documents
        ]
    }