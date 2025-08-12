from sqlalchemy import Column,Integer,String,Boolean
from pydantic import BaseModel
from database import Base



class ItemModel(Base):
    __tablename__ = "items"
    id = Column(Integer,primary_key=True,index=True)
    name = Column(String,nullable=False,index=True)
    price = Column(Integer,index=True,nullable=False)
    desc = Column(String,nullable=False,index=True)

class ItemCreate(BaseModel):
    name: str
    price: int
    desc: str

class Itemout(BaseModel):
    id: int
    name: str
    price: int
    desc: str

    class Config:
        orm_mode = True

