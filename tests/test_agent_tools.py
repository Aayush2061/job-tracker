from agent_tools import count_applications, list_applications, update_status , create_application
from models import Application, User


def make_user(db, email):
    user = User(email=email, hashed_password="x")
    db.add(user)
    db.commit()
    return user


def test_cannot_update_another_users_application(db):
    # 1. SET UP: two users, and one application that belongs to Alice
    alice = make_user(db, "alice@example.com")
    bob = make_user(db, "bob@example.com")
    item = Application(company="Daraz", role="Intern", status="applied", user_id=alice.id)
    db.add(item)
    db.commit()

    # 2. DO: Bob tries to change Alice's application
    result = update_status(db, bob.id, item.id, "offer")

    # 3. CHECK: it was refused, and the row didn't change
    assert "error" in result
    db.refresh(item)
    assert item.status == "applied"

def test_update_rejects_invalid_status(db):
    # 1. SET UP: one user, and one application that belongs to them
    alice = make_user(db, "alice@example.com")
    item = Application(company="Daraz", role="Intern", status="applied", user_id=alice.id)
    db.add(item)
    db.commit()

    # 2. DO: Alice (the owner!) tries a bad status
    result = update_status(db, alice.id, item.id, "banana")

    # 3. CHECK
    assert "error" in result
    db.refresh(item)
    assert item.status == "applied"

def test_list_returns_only_own_applications(db):
    # 1. SET UP: two users, one application each
    alice = make_user(db, "alice@example.com")
    bob = make_user(db, "bob@example.com")
    db.add(Application(company="AliceCo", role="Intern", status="applied", user_id=alice.id))
    db.add(Application(company="BobCo", role="Intern", status="applied", user_id=bob.id))
    db.commit()

    # 2. DO: Alice lists her applications
    result = list_applications(db, alice.id)

    # 3. CHECK
    assert len(result["applications"]) == 1
    assert result["applications"][0]["company"] == "AliceCo"

def test_create_application_rejects_invalid_status(db):
    alice = make_user(db, "alice@example.com")

    result = create_application(db, alice.id, "Foo", "Intern", "maybe")

    assert "error" in result
    assert db.query(Application).count() == 0

def test_create_application_is_owned_by_caller(db):
    # 1. SET UP: two users
    alice = make_user(db, "alice@example.com")
    bob = make_user(db, "bob@example.com")

    # 2. DO: Alice creates an application through the tool
    result = create_application(db, alice.id, "Uber", "Backend Intern")

    # 3. CHECK
    assert "error" not in result
    assert list_applications(db, bob.id)["applications"] == []
    assert len(list_applications(db, alice.id)["applications"]) == 1