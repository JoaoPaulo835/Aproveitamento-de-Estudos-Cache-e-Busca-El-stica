import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from models import Base, CBOGrandeGrupo

load_dotenv()

class Database:
    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/cbo_db')
        self.engine = create_engine(self.database_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def init_db(self):
        """Cria as tabelas no banco de dados"""
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self):
        """Retorna uma nova sessão do banco de dados"""
        return self.SessionLocal()
    
    def get_all_cbo(self):
        """Retorna todos os registros de CBO"""
        session = self.get_session()
        try:
            return session.query(CBOGrandeGrupo).all()
        finally:
            session.close()
    
    def get_cbo_by_codigo(self, codigo: str):
        """Retorna um CBO pelo código"""
        session = self.get_session()
        try:
            return session.query(CBOGrandeGrupo).filter(CBOGrandeGrupo.codigo == codigo).first()
        finally:
            session.close()
    
    def search_cbo_in_db(self, query: str):
        """Busca CBO no banco de dados (busca exata)"""
        session = self.get_session()
        try:
            return session.query(CBOGrandeGrupo).filter(
                (CBOGrandeGrupo.titulo.ilike(f'%{query}%')) |
                (CBOGrandeGrupo.descricao.ilike(f'%{query}%'))
            ).all()
        finally:
            session.close()
