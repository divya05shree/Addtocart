from sqlalchemy import Column,Integer,String,Boolean,ForeignKey
from pydantic import BaseModel
from database import Base



class UserModel(Base):
    __tablename__="users"
    id=Column(Integer,index=True,primary_key=True)
    username=Column(String,index=True,unique=True,nullable=False)
    password=Column(String,nullable=False)
    is_admin=Column(Boolean,default=False)


class UserCreate(BaseModel):
    username: str
    password: str
    is_admin: bool = False


class UserOut(BaseModel):
    id: int
    username: str
    is_admin: bool

    class Config:
        orm_mode = True

class orderModel(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    user_id=Column(Integer,ForeignKey("users.id"),nullable=True)
    guest_name = Column(String,nullable=False)
    guest_email = Column(String,nullable=False)
    guest_address = Column(String,nullable=False)

class GuestOrderCreate(BaseModel):
    guest_name: str
    guest_email: str
    guest_address: str
    items: list[int]


