from pydantic import BaseModel
from typing import List


class CatCreate(BaseModel):
    name: str
    years_of_experience: int
    salary: float
    breed: str


class CatUpdateSalary(BaseModel):
    salary: float

class TargetCreate(BaseModel):
    name: str
    country: str


class MissionCreate(BaseModel):
    targets: List[TargetCreate]


class TargetUpdateNotes(BaseModel):
    notes: str


