from flask import Flask, jsonify, request
from datetime import datetime
import time
from database import Database
from redis_cache import RedisCache
from solr_search import SolrSearch
from models import CBOGrandeGrupo
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Inicializar componentes
db = Database()
cache = RedisCache()
solr = SolrSearch()

def initialize_data():
    """Inicializa os dados no banco e indexa no Solr"""
    # Criar tabelas
    db.init_db()
    
    # Obter todos os CBOs do banco
    cbo_list = db.get_all_cbo()
    
    # Indexar no Solr
    solr_docs = [cbo.to_solr_dict() for cbo in cbo_list]
    if solr_docs:
        solr.index_multiple_cbo(solr_docs)
        print(f"Indexados {len(solr_docs)} documentos no Solr")
    
    # Armazenar no cache
    cache_data = [cbo.to_dict() for cbo in cbo_list]
    cache.set_all_cbo(cache_data)
    
    return cbo_list

@app.route('/')
def home():
    """Página inicial"""
    return jsonify({
        'message': 'API de CBO com Redis Cache e Solr Search',
        'endpoints': {
            '/cbo/<codigo>': 'Buscar CBO por código (com cache)',
            '/cbo/search/db/<query>': 'Buscar CBO no banco de dados',
            '/cbo/search/solr/<query>': 'Buscar CBO no Solr (busca elástica)',
            '/cbo/all': 'Listar todos os CBOs (com cache)',
            '/cbo/cache/stats': 'Estatísticas do cache',
            '/cbo/reindex': 'Reindexar dados no Solr',
            '/cbo/cache/clear': 'Limpar cache Redis'
        }
    })

@app.route('/cbo/<codigo>')
def get_cbo(codigo):
    """Busca CBO por código com cache Redis"""
    start_time = time.time()
    
    # Tentar obter do cache primeiro
    cached_cbo = cache.get_cbo(codigo)
    
    if cached_cbo:
        response_time = time.time() - start_time
        return jsonify({
            'data': cached_cbo,
            'source': 'cache',
            'response_time': f"{response_time:.4f}s"
        })
    
    # Se não estiver no cache, buscar no banco
    cbo = db.get_cbo_by_codigo(codigo)
    
    if not cbo:
        return jsonify({'error': 'CBO não encontrado'}), 404
    
    cbo_dict = cbo.to_dict()
    
    # Armazenar no cache para próximas requisições
    cache.set_cbo(codigo, cbo_dict)
    
    response_time = time.time() - start_time
    return jsonify({
        'data': cbo_dict,
        'source': 'database',
        'response_time': f"{response_time:.4f}s"
    })

@app.route('/cbo/all')
def get_all_cbo():
    """Lista todos os CBOs com cache"""
    start_time = time.time()
    
    # Tentar obter do cache
    cached_all = cache.get_all_cbo()
    
    if cached_all:
        response_time = time.time() - start_time
        return jsonify({
            'data': cached_all,
            'count': len(cached_all),
            'source': 'cache',
            'response_time': f"{response_time:.4f}s"
        })
    
    # Buscar no banco se não estiver no cache
    cbo_list = db.get_all_cbo()
    cbo_dicts = [cbo.to_dict() for cbo in cbo_list]
    
    # Armazenar no cache
    cache.set_all_cbo(cbo_dicts)
    
    response_time = time.time() - start_time
    return jsonify({
        'data': cbo_dicts,
        'count': len(cbo_dicts),
        'source': 'database',
        'response_time': f"{response_time:.4f}s"
    })

@app.route('/cbo/search/db/<query>')
def search_cbo_db(query):
    """Busca CBO no banco de dados (busca exata)"""
    start_time = time.time()
    
    cbo_list = db.search_cbo_in_db(query)
    cbo_dicts = [cbo.to_dict() for cbo in cbo_list]
    
    response_time = time.time() - start_time
    return jsonify({
        'data': cbo_dicts,
        'count': len(cbo_dicts),
        'query': query,
        'response_time': f"{response_time:.4f}s"
    })

@app.route('/cbo/search/solr/<query>')
def search_cbo_solr(query):
    """Busca CBO no Solr (busca elástica com aproximação)"""
    start_time = time.time()
    
    results = solr.search(query)
    
    if not results:
        return jsonify({
            'data': [],
            'count': 0,
            'query': query,
            'response_time': f"{time.time() - start_time:.4f}s"
        })
    
    # Processar resultados
    docs = []
    for doc in results.docs:
        docs.append({
            'codigo': doc.get('codigo_s'),
            'titulo': doc.get('titulo_txt_pt'),
            'descricao': doc.get('descricao_txt_pt'),
            'score': doc.get('score')
        })
    
    # Obter highlights se disponíveis
    highlights = {}
    if hasattr(results, 'highlighting'):
        highlights = results.highlighting
    
    response_time = time.time() - start_time
    return jsonify({
        'data': docs,
        'count': len(docs),
        'total_results': results.hits,
        'query': query,
        'highlights': highlights,
        'response_time': f"{response_time:.4f}s"
    })

@app.route('/cbo/cache/stats')
def cache_stats():
    """Estatísticas do cache Redis"""
    try:
        # Verificar conexão com Redis
        cache_info = {
            'connected': cache.client.ping(),
            'keys_count': len(cache.client.keys('*')),
            'cbo_keys': [key.decode() for key in cache.client.keys('cbo:*')] if cache.client.keys('cbo:*') else []
        }
        return jsonify(cache_info)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/cbo/reindex', methods=['POST'])
def reindex_data():
    """Reindexar todos os dados no Solr"""
    try:
        # Limpar índice atual
        solr.delete_all()
        
        # Buscar dados do banco
        cbo_list = db.get_all_cbo()
        
        # Indexar no Solr
        solr_docs = [cbo.to_solr_dict() for cbo in cbo_list]
        solr.index_multiple_cbo(solr_docs)
        
        # Atualizar cache
        cache_data = [cbo.to_dict() for cbo in cbo_list]
        cache.set_all_cbo(cache_data)
        
        return jsonify({
            'message': 'Dados reindexados com sucesso',
            'documents_indexed': len(solr_docs)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/cbo/cache/clear', methods=['POST'])
def clear_cache():
    """Limpar cache Redis"""
    try:
        cache.clear()
        return jsonify({'message': 'Cache limpo com sucesso'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/cbo/performance/comparison/<query>')
def performance_comparison(query):
    """Comparar performance entre busca no banco e no Solr"""
    results = {}
    
    # Teste de busca no banco
    start_time = time.time()
    db_results = db.search_cbo_in_db(query)
    db_time = time.time() - start_time
    results['database'] = {
        'time': f"{db_time:.4f}s",
        'results': len(db_results)
    }
    
    # Teste de busca no Solr
    start_time = time.time()
    solr_results = solr.search(query)
    solr_time = time.time() - start_time
    results['solr'] = {
        'time': f"{solr_time:.4f}s",
        'results': solr_results.hits if solr_results else 0
    }
    
    # Teste de cache
    start_time = time.time()
    cache.get_all_cbo()
    cache_time = time.time() - start_time
    results['cache'] = {
        'time': f"{cache_time:.4f}s"
    }
    
    return jsonify({
        'query': query,
        'comparison': results,
        'winner': 'solr' if solr_time < db_time else 'database'
    })

if __name__ == '__main__':
    print("Inicializando aplicação...")
    print("Carregando dados no banco, cache e Solr...")
    initialize_data()
    print("Aplicação rodando na porta 8000")
    app.run(host='0.0.0.0', port=8000, debug=True)
