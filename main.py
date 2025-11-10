from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, HTTPBearer
import models, schemas
from models import User, Task
from utils import hash_password, verify_password
from auth import get_current_user, create_access_token
from sqlalchemy.orm import Session
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Task Management API",
    description="API for managing tasks with JWT Bearer Authentication.",
    version="1.0.0",
    swagger_ui_init_oauth={}
)

# Add HTTPBearer security scheme to OpenAPI
from fastapi.openapi.utils import get_openapi

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }
    # Set global security
    openapi_schema["security"] = [{"BearerAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------
# AUTH ROUTES
# --------------------------
@app.post("/auth/register")
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    try:
        print("===DEBUG: Entered REGISTER ENDPOINT===")
        db_user = db.query(User).filter(User.email == user.email).first()
        if db_user:
            print("DEBUG: Duplicate email detected")
            raise HTTPException(status_code=400, detail="Email already exists")
        print("Received password:", user.password, "Length:", len(user.password))
        if len(user.password) > 72:
            print("WARNING: Password exceeds 72 characters and will be truncated!")
        password = user.password[:72]
        print("DEBUG: Truncated password sent to hash length:", len(password))
        new_user = User(email=user.email, password=hash_password(password))
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        print("DEBUG: Registration successful")
        return new_user
    except Exception as e:
        print("Registration error:", e)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/login")
def login(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    token = create_access_token({"id": db_user.id})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/auth/me", response_model=schemas.UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

# --------------------------
# TASK ROUTES
# --------------------------
@app.post("/tasks", response_model=schemas.TaskResponse)
def create_task(
    task: schemas.TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    request: Request = None
):
    print("\n====== ENTERED /tasks ENDPOINT ======")
    print("===DEBUG: AUTH HEADER===")
    if request:
        print(request.headers.get('authorization'))
    print("====== END HEADER DEBUG ======\n")
    # Normal task creation logic
    new_task = Task(
        title=task.title,
        description=task.description,
        status=task.status,
        assignee_id=task.assignee_id,
        reporter_id=current_user.id,
        due_date=task.due_date,
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@app.get("/tasks", response_model=list[schemas.TaskResponse])
def list_tasks(db: Session = Depends(get_db)):
    return db.query(Task).all()

@app.get("/")
def root():
    return {"message": "Welcome to Task Management API 🚀"}
