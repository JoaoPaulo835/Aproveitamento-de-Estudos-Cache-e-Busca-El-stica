from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class CBOGrandeGrupo(Base):
    __tablename__ = 'cbo_grande_grupo'
    
    codigo = Column(String(2), primary_key=True)
    titulo = Column(String(200), nullable=False)
    descricao = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'codigo': self.codigo,
            'titulo': self.titulo,
            'descricao': self.descricao,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def to_solr_dict(self):
        return {
            'id': self.codigo,
            'codigo_s': self.codigo,
            'titulo_txt_pt': self.titulo,
            'descricao_txt_pt': self.descricao,
            'created_at_dt': self.created_at.isoformat() + 'Z' if self.created_at else None
        }
