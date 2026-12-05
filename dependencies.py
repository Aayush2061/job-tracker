# Shared dependencies used with Depends(): get_db gives each request
# its own database session. get_current_user will be added here later.

from database import SessionLocal

def get_db():  #get_db() is a dependency. Each request gets its own fresh session, and the session is closed afterwards, even if an error happens.
    db = SessionLocal()
    try:
        yield db #yield db hands the session to the route. Everything after yield (the finally block) runs after the response is done. This is why you don't call db.close() inside every route.
    finally:
        db.close()
