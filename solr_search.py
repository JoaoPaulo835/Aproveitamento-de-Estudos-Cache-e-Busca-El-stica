import pysolr
import os
from dotenv import load_dotenv

load_dotenv()

class SolrSearch:
    def __init__(self):
        solr_url = os.getenv('SOLR_URL', 'http://localhost:8983/solr/cbo')
        self.solr = pysolr.Solr(solr_url, timeout=10)
    
    def index_cbo(self, cbo_data):
        """Indexa um documento CBO no Solr"""
        try:
            self.solr.add([cbo_data], commit=True)
            return True
        except Exception as e:
            print(f"Erro ao indexar no Solr: {e}")
            return False
    
    def index_multiple_cbo(self, cbo_list):
        """Indexa múltiplos documentos CBO no Solr"""
        try:
            if cbo_list:
                self.solr.add(cbo_list, commit=True)
                return True
            return False
        except Exception as e:
            print(f"Erro ao indexar múltiplos no Solr: {e}")
            return False
    
    def search(self, query: str, **kwargs):
        """Busca no Solr com query"""
        try:
            # Busca em múltiplos campos com boosting
            solr_query = f"""
                titulo_txt_pt:"{query}"^2 OR 
                descricao_txt_pt:"{query}"^1.5 OR 
                titulo_txt_pt:{query}~2^1.2 OR 
                descricao_txt_pt:{query}~2
            """
            
            # Parâmetros padrão
            params = {
                'defType': 'edismax',
                'qf': 'titulo_txt_pt descricao_txt_pt',
                'fl': '*,score',
                'hl': 'on',
                'hl.fl': 'titulo_txt_pt,descricao_txt_pt',
                'hl.simple.pre': '<mark>',
                'hl.simple.post': '</mark>',
                'rows': kwargs.get('rows', 10),
                'start': kwargs.get('start', 0)
            }
            
            # Adiciona filtros se fornecidos
            if 'filters' in kwargs:
                params['fq'] = kwargs['filters']
            
            results = self.solr.search(solr_query, **params)
            return results
        except Exception as e:
            print(f"Erro na busca Solr: {e}")
            return None
    
    def delete_all(self):
        """Remove todos os documentos do índice"""
        try:
            self.solr.delete(q='*:*', commit=True)
            return True
        except Exception as e:
            print(f"Erro ao deletar do Solr: {e}")
            return False
    
    def get_by_codigo(self, codigo: str):
        """Busca um documento pelo código"""
        try:
            results = self.solr.search(f'codigo_s:"{codigo}"')
            return results.docs[0] if results.docs else None
        except Exception as e:
            print(f"Erro ao buscar por código no Solr: {e}")
            return None
