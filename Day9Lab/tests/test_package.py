import ticket_service


def test_package_is_importable() -> None:
    assert ticket_service.__version__ == "0.1.0"
