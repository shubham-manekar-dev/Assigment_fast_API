import logging
from contextlib import asynccontextmanager

from fastapi import (
    BackgroundTasks,
    Depends,
    FastAPI,
    HTTPException,
    Query,
    status,
)
from app.background import log_query
from app.config import settings

from sqlmodel import Session

from app.database import create_db_and_tables
from app.dependencies import get_session
from app.schemas import (
    PaginatedUserResponse,
    UserCreate,
    UserRead,
)
from app.services import (
    DuplicateEmailError,
    calculate_pagination,
    create_user,
    get_users,
)


logging.basicConfig(
    level=logging.INFO
)

logger = logging.getLogger(
    __name__
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Creating database tables")

    create_db_and_tables()

    logger.info("Database ready")

    yield


app = FastAPI(
    title="User Management API",
    description=(
        "FastAPI + SQLModel "
        "User Management API"
    ),
    version="1.0.0",
    lifespan=lifespan,
)


@app.get(
    "/health",
    status_code=status.HTTP_200_OK,
)
def health():

    return {
        "status": "ok"
    }


@app.post(
    "/users",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
def create_user_endpoint(
    user: UserCreate,
    session: Session = Depends(
        get_session
    ),
):

    try:

        created_user = create_user(
            session=session,
            user_data=user,
        )

        return created_user

    except DuplicateEmailError as exc:

        raise HTTPException(
            status_code=409,
            detail=(
                "A user with this email "
                "already exists"
            ),
        ) from exc


@app.get(
    "/users",
    response_model=PaginatedUserResponse,
)
def get_users_endpoint(
    background_tasks: BackgroundTasks,

    skip: int = Query(
        default=0,
        ge=0,
    ),

    limit: int = Query(
        default=10,
        ge=1,
        le=100,
    ),

    session: Session = Depends(
        get_session
    ),
):
    users, total = get_users(
        session=session,
        skip=skip,
        limit=limit,
    )

    pagination = calculate_pagination(
        total=total,
        skip=skip,
        limit=limit,
    )

    background_tasks.add_task(
        log_query,
        endpoint="/users",
        skip=skip,
        limit=limit,
        log_file=settings.query_log_file,
    )

    return {
        "items": users,
        **pagination,
    }