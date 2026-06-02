import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()# es el que se conecta con la base de datos que tenemos en nuestro .env

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")# roma la url de nuesta bd

if not SQLALCHEMY_DATABASE_URL:
    raise ValueError(
        
    )

engine = create_engine(SQLALCHEMY_DATABASE_URL)# crea el objeto que matiene conexion con postgres


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)# sirve para comunicarse con ls bd


Base = declarative_base()# crear una base qque hereda los modelos ya declarado


def get_db():#es una dependencia
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()