from app.models import User,Event,Booking



def test_user_model_has_all_required_columns():
    expected_columns=[
        "id",
        "full_name",
        "email",
        "hashed_password",
        "role"
        ]
    actual_columns=User.__table__.columns.keys()
    for column in expected_columns:
        assert column in actual_columns
def test_user_email_is_unique():
    assert User.__table__.columns["email"].unique is True
def test_user_email_is_not_nullable():
    assert User.__table__.columns["email"].nullable is False
def test_user_password_is_not_nullable():
    assert User.__table__.columns["hashed_password"].nullable is False
def test_user_role_has_default_customer():
    column=User.__table__.columns["role"]
    assert column.default.arg=="customer"
def test_event_model_has_all_required_columns():
    expected_columns = [
        "id",
        "event_code",
        "event_name",
        "venue",
        "category",
        "event_date",
        "ticket_price",
        "available_seats"
    ]

    actual_columns = Event.__table__.columns.keys()

    for column in expected_columns:
        assert column in actual_columns
def test_event_code_is_unique():
    assert Event.__table__.columns["event_code"].unique is True
def test_event_code_is_not_nullable():
    assert Event.__table__.columns["event_code"].nullable is False
def test_event_name_is_not_nullable():
    assert Event.__table__.columns["event_name"].nullable is False
def test_event_ticket_price_is_not_nullable():
    assert Event.__table__.columns["ticket_price"].nullable is False
def test_event_available_seats_is_not_nullable():
    assert Event.__table__.columns["available_seats"].nullable is False

def test_booking_model_has_all_required_columns():
    expected_columns=[
        "id",
        "user_id",
        "event_id",
        "tickets",
        "total_price",
        "booking_date",
        "status"
    ]
    actual_columns=Booking.__table__.columns.keys()
    for column in expected_columns:
        assert column in actual_columns

def test_booking_user_id_is_foreign_key():
    column=Booking.__table__.columns["user_id"]
    assert len(column.foreign_keys)==1
    assert "users.id" in str(column.foreign_keys)

def test_booking_event_id_is_foreign_key():
    column=Booking.__table__.columns["event_id"]
    assert len(column.foreign_keys)==1
    assert "events.id" in str(column.foreign_keys)
def test_booking_ticket_is_not_nullable():
    assert Booking.__table__.columns["tickets"].nullable is False
def test_booking_total_price_is_not_nullable():
    assert Booking.__table__.columns["total_price"].nullable is False
def test_booking_status_has_default_confirmed():
    column=Booking.__table__.columns["status"]
    assert column.default.arg=="confirmed"
def test_user_has_bookings_relationship():
    assert hasattr(User,"bookings")
def test_event_has_bookings_relationship():
    assert hasattr(Event,"bookings")
def test_booking_has_user_relationship():
    assert hasattr(Booking,"user")
def test_booking_has_event_relationship():
    assert hasattr(Booking,"event")
def test_booking_status_is_not_nullable():
    assert Booking.__table__.columns["status"].nullable is False
def test_booking_date_is_not_nullable():
    assert Booking.__table__.columns["booking_date"].nullable is False