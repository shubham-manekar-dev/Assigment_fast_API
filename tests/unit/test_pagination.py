from app.services import (
    calculate_pagination,
)


def test_pagination_calculation() -> None:

    pagination = calculate_pagination(
        total=25,
        skip=10,
        limit=10,
    )

    assert pagination[
        "total"
    ] == 25

    assert pagination[
        "skip"
    ] == 10

    assert pagination[
        "limit"
    ] == 10

    assert pagination[
        "page"
    ] == 2

    assert pagination[
        "pages"
    ] == 3

    assert pagination[
        "has_next"
    ] is True

    assert pagination[
        "has_previous"
    ] is True


def test_empty_pagination_calculation() -> None:

    pagination = calculate_pagination(
        total=0,
        skip=0,
        limit=10,
    )

    assert pagination[
        "total"
    ] == 0

    assert pagination[
        "page"
    ] == 1

    assert pagination[
        "pages"
    ] == 0

    assert pagination[
        "has_next"
    ] is False

    assert pagination[
        "has_previous"
    ] is False