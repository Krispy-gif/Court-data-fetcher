from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class QueryLog(Base):
    __tablename__ = 'query_logs'

    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    case_type = Column(String(50))
    case_number = Column(String(50))
    filing_year = Column(String(50))
    court_complex = Column(String(100)) # New field
    raw_response = Column(Text)

    def __repr__(self):
        return f"<QueryLog(case_number='{self.case_number}', year='{self.filing_year}')>"