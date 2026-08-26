import math

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.models import User
from app.schemas import UserCreate


class DuplicateEmailError(Exception):
    pass


def create_user(
    session: Session,
    user_data: UserCreate,
) -> User:

    email = str(
        user_data.email
    ).strip().lower()

    # Application-level duplicate check
    existing_statement = (
        select(User)
        .where(User.email == email)
    )

    existing_user = session.exec(
        existing_statement
    ).first()

    if existing_user:
        raise DuplicateEmailError

    user = User(
        name=user_data.name,
        email=email,
    )

    try:
        session.add(user)

        session.commit()

        session.refresh(user)

        return user

    except IntegrityError as exc:

        session.rollback()

        raise DuplicateEmailError from exc


def get_users(
    session: Session,
    skip: int,
    limit: int,
) -> tuple[list[User], int]:

    # Query 1: COUNT(*)
    count_statement = (
        select(func.count())
        .select_from(User)
    )

    total = session.exec(
        count_statement
    ).one()

    # Query 2: requested records only
    users_statement = (
        select(User)
        .order_by(User.id)
        .offset(skip)
        .limit(limit)
    )

    users = session.exec(
        users_statement
    ).all()

    return list(users), total


def calculate_pagination(
    total: int,
    skip: int,
    limit: int,
) -> dict[str, int | bool]:

    pages = (
        math.ceil(total / limit)
        if total > 0
        else 0
    )

    page = (
        skip // limit
    ) + 1

    has_next = (
        skip + limit
    ) < total

    has_previous = (
        skip > 0
        and total > 0
    )

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "page": page,
        "pages": pages,
        "has_next": has_next,
        "has_previous": has_previous,
    }