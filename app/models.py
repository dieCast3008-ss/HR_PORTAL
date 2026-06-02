#es para definir como se vera las tablas en nuestro pgadmin
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from .database import Base

#se tienen que declar que usuario heraasa Base hace qeu SQLAlchemy reconoxla la clase como tabla
class User(Base):
    
    __tablename__ = "users"#name de la tabla
    
    id = Column(Integer, primary_key=True, index=True)

    username = Column(String(50), unique=True, index=True, nullable=False)

    email = Column(String(100), unique=True, index=True, nullable=False)

    hashed_password = Column(String(255), nullable=False)

    excel_path = Column(String(500), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):

        return f"<User(id={self.id}, username='{self.username}')>"