from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from .db import Base

class Blog(Base):
    __tablename__ = "blogs"
    id = Column(Integer, primary_key=True)
    url = Column(String, unique=True)
    title = Column(String)
    text = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
