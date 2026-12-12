from models import User


def test_user_password_hashing_behaves_correctly():
    user = User(username="testuser")
    user.set_password("secret")

    assert user.check_password("secret") is True
    assert user.check_password("wrong") is False
