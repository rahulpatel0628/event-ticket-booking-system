from app.core.security import hash_password, verify_password


def test_hash_password_does_not_return_plain_text():
    hashed = hash_password("StrongPass123")

    assert hashed != "StrongPass123"
    assert "StrongPass123" not in hashed


def test_verify_password_accepts_correct_password():
    hashed = hash_password("StrongPass123")

    assert verify_password("StrongPass123", hashed) is True


def test_verify_password_rejects_wrong_password():
    hashed = hash_password("StrongPass123")

    assert verify_password("WrongPass456", hashed) is False


def test_hashing_same_password_twice_gives_different_hashes():
    first = hash_password("StrongPass123")
    second = hash_password("StrongPass123")

    assert first != second