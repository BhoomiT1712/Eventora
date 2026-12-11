from app.models import User,Event


def test_user_model_exists():
    assert User.__tablename__ == "users"
def test_user_model_has_full_name():
    assert "full_name" in User.__table__.columns
def test_user_model_has_email():
    assert "email" in User.__table__.columns
def test_user_model_has_password():
    assert "hashed_password" in User.__table__.columns
def test_user_model_has_role():
    assert "role" in User.__table__.columns
def test_event_model_exists():
    assert Event.__tablename__ == "events"