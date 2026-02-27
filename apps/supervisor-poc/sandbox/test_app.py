from app import VERSION, greet


def test_greet():
    assert greet("World") == "Hello, World!"


def test_version_format():
    parts = VERSION.split(".")
    assert len(parts) == 3
    assert all(part.isdigit() for part in parts)
