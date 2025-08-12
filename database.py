from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base,sessionmaker

Database_url="sqlite:///./test.db"

engine=create_engine(
    Database_url,connect_args={"check_same_thread":False}
)
SessionLocal=sessionmaker(autoflush=False,autocommit=False,bind=engine)

Base=declarative_base()