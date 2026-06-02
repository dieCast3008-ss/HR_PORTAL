from passlib.context import CryptContext
from sqlalchemy.orm import Session
from . import models
from fastapi import Request, HTTPException, status, Depends
from .database import get_db
from fastapi import HTTPException
from fastapi.responses import RedirectResponse
from starlette.exceptions import HTTPException as StarletteHTTPException



pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")



def hash_password(password: str) -> str:

    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def authenticate_user_by_email(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


#se cre una dependencia para porteger la ruta, cerifica   a ver si el usuario se encuentra logueado registrandon y revisando las cookies
def get_current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    
    if not user_id:
        raise StarletteHTTPException(status_code=307, headers={"Location": "/login"})
        
    
    #esto recorre y busca a los usuario en la base de datso
    user = db.query(models.User).filter(models.User.id == user_id).first()
    
    if not user:
        #aqui la sesion a punta a un usario que ya no existe osea que fue eluiminado de la base de datso
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado."
        )
    
    return user

                