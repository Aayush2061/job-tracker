# Pydantic schemas: describe the shape of data coming into the API (requests)
# and going out of it (responses), including validation rules and the Status enum.

from enum import Enum
from pydantic import BaseModel,ConfigDict
from pydantic import EmailStr, Field

class Status(str,Enum):
    applied="applied"
    interview="interview"
    offer="offer"
    rejected="rejected"

class ApplicationIn(BaseModel):
    company : str
    role:str
    status: Status = Status.applied

    model_config = ConfigDict(use_enum_values=True)

class ApplicationUpdate(BaseModel):
    company : str | None = None
    role : str | None = None
    status : str | None = None

class ApplicationOut(BaseModel):
    id:int
    company:str
    role:str
    status:str

    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    email:EmailStr
    password: str = Field(min_length=8, max_length=72)

class UserOut(BaseModel):
    id:int
    email:str

    model_config=ConfigDict(from_attributes=True)

class JobTextIn(BaseModel):
    text: str = Field(min_length=20, max_length=10000)

class JobInfo(BaseModel):
    company:str
    role:str
    skills: list[str]
    location: str|None = None

class ApplicationExtracted(BaseModel):
    application: ApplicationOut
    skills: list[str]
    location: str | None = None