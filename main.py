# App entry point: creates the FastAPI app and plugs in the routers.
# Run with: fastapi dev main.py


from fastapi import FastAPI

from database import Base, engine
import models
from routers import applications,users

Base.metadata.create_all(bind=engine)


app = FastAPI()

app.include_router(applications.router)
app.include_router(users.router)

@app.get("/")
def roots():
    return {"message": "Hello, Aayush Bhandari!"}

@app.get("/about")
def about():
    return {"app":"Job Tracker" , "author":"Aayush Bhandari" , "version":"1.0.0"}

@app.get("/status")
def status():
    return {"status": "ok"}

