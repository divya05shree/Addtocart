from fastapi import FastAPI, HTTPException, status, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from Models.UserModel import UserModel,GuestOrderCreate,orderModel
from Models.ItemModel import ItemModel
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from jose import JWTError, jwt
from Models.ItemModel import  ItemCreate, Itemout
from Models.UserModel import UserOut,UserCreate
from passlib.context import CryptContext
from datetime import datetime, timedelta,timezone

SECRET_KEY = "a_very_secret_and_random_string_for_signing_tokens_12345"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30
app = FastAPI()
Base.metadata.create_all(bind=engine)


pwd_context=CryptContext(schemes=["bcrypt"],deprecated="auto")
def verify_password(plain_password,hashed_password):
    return pwd_context.verify(plain_password,hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data:dict, expires_delta: timedelta |None=None):
    to_encode=data.copy()
    if expires_delta:
        expire=datetime.now(timezone.utc)+expires_delta
    else:
        expire=datetime.now(timezone.utc)+timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt=jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return encoded_jwt
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credential_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credential_exception

    except JWTError:
        raise credential_exception
    user = db.query(UserModel).filter(UserModel.username == username).first()
    if user is None:
        raise credential_exception
    return user


@app.post("/create-admin-user" ,response_model = UserOut)
def create_admin_user(user:UserCreate,db:Session=Depends(get_db)):
    existing_user=db.query(UserModel).filter(UserModel.username==user.username).first()
    hashed_password = get_password_hash(user.password)
    if existing_user:
        raise HTTPException(status_code=400,detail="Username already exist")
    new_user=UserModel(
        username=user. username,
        password=hashed_password,
        is_admin=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def admin_required(current_user:UserModel=Depends(get_current_user)):
     if not current_user.is_admin:
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Admin permission required")
     return current_user

@app.post("/token", tags=["Authentication"])
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # 1. Find the user by username
    user = db.query(UserModel).filter(UserModel.username == form_data.username).first()

    # 2. If no user or password doesn't match, raise an error
    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. If password is correct, create and return a new token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/admin-add/items",response_model=list[Itemout])
def create_item(items:list[ItemCreate],db:Session=Depends(get_db),current_user:UserModel=Depends(admin_required)):
    created_items=[]
    for item in items:
        db_item= ItemModel(**item.model_dump())
        db.add(db_item)
        created_items.append(db_item)
    db.commit()
    for db_item in created_items:
        db.refresh(db_item)
    return created_items

@app.get("/admin-get/items/{item_id}",response_model=Itemout,tags=["Admin"])
def read_item(item_id : int,db : Session= Depends(get_db),current_user:UserModel=Depends(admin_required)):
    db_item=db.query(ItemModel).filter(ItemModel.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404,detail="Item Not found")
    return db_item

@app.delete("/admin-delete/items/{item_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id:int,db:Session=Depends(get_db),current_user:UserModel=Depends(admin_required)):
    db_item=db.query(ItemModel).filter(ItemModel.id ==item_id).first()
    if not db_item:
        raise HTTPException(status_code=404,detail="Item Not found")
    db.delete(db_item)
    db.commit()
    return None

@app.put("/admin-edit/items/{item_id}",response_model=Itemout)
def update_Item(item_id:int,item:ItemCreate,db:Session=Depends(get_db),current_user:UserModel=Depends(admin_required)):
    db_item=db.query(ItemModel).filter(ItemModel.id==item_id).first()
    if not db_item:
        raise HTTPException(status_code=404,detail="Item Not found")
    db_item.name = item.name
    db_item.price = item.price
    db_item.desc = item.desc
    db.commit()
    db.refresh(db_item)
    return db_item

@app.get("/user-view/items",response_model=list[Itemout])
def view_item(db:Session=Depends(get_db)):
    db_item=db.query(ItemModel).all()
    return db_item

@app.post("/guest-checkout")
def guest_checkout(order:GuestOrderCreate,db:Session=Depends(get_db)):
    items=db.query(ItemModel).filter(ItemModel.id.in_(order.items)).all()
    if not items or len(items) != len(order.items):
        raise HTTPException(status_code=400,detail="One or more items not found")


    new_order=orderModel(
            user_id=None,
            guest_name=order.guest_name,
            guest_email=order.guest_email,
            guest_address=order.guest_address
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return {
            "order_id":new_order.id,
            "message":"Order Placed Successfully as Guest"
        }












