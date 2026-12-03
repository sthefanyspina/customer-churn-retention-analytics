from sqlalchemy import create_engine

DB_URL = (
    "postgresql+psycopg2://"
    "postgres:SUA_SENHA@localhost:5432/cloudflow"
)

engine = create_engine(DB_URL)
