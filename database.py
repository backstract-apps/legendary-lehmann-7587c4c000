

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-acb74eb2710846cc9e6db3c6754602b8-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEzNDg0MzUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjMGEzLWZiMDEtNzlhYi05MjdkLWI1MmJkNTM4M2Q3NiJdfSwicnciOnsibnMiOlsiMDE5ZWMwYTMtZmIwMS03OWFiLTkyN2QtYjUyYmQ1MzgzZDc2Il19fSwicmlkIjoiZTYwNzgzNzMtYTA4OS00ZThmLWJkN2MtM2Q2MTZlNjMwOGRjIn0.3Gz_lIFnwiwQxb3zJpNv-sxHIwsNoFjzMyUVICpV3mibNKVR8BRLnkjd4jRXRe4sDU2ZvVDrBCcb_FdEnURSCA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

