from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base


Base = declarative_base()

class Cat(Base):
    __tablename__ = "cats"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    years_of_experience = Column(Integer, index=True)
    salary = Column(Float, index=True)
    breed = Column(String, index=True)
    mission = relationship("Mission", back_populates="cat", uselist=False)


class Target(Base):
    __tablename__ = "targets"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    country = Column(String, index=True)
    mission_id = Column(Integer, ForeignKey("missions.id"))
    mission = relationship("Mission", back_populates="targets")
    complete = Column(Boolean, index=True, default=False)
    notes = Column(String, index=True, nullable=True)


class Mission(Base):
    __tablename__ = "missions"
    id = Column(Integer, primary_key=True, index=True)
    targets = relationship("Target", back_populates="mission")
    cat_id = Column(Integer, ForeignKey("cats.id"), nullable=True)
    cat = relationship("Cat", back_populates="mission")
    complete = Column(Boolean, index=True, default=False)
