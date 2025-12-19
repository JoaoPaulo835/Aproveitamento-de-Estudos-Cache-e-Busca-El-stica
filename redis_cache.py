import redis
import json
import pickle
from datetime import timedelta
import os
from dotenv import load_dotenv

load_dotenv()

class RedisCache:
    def __init__(self):
        redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
        self.client = redis.from_url(redis_url, decode_responses=False)
        self.default_ttl = 300  # 5 minutos
    
    def get(self, key):
        """Recupera dados do cache"""
        try:
            data = self.client.get(key)
            if data:
                return pickle.loads(data)
            return None
        except Exception as e:
            print(f"Erro ao recuperar do Redis: {e}")
            return None
    
    def set(self, key, value, ttl=None):
        """Armazena dados no cache"""
        try:
            ttl = ttl or self.default_ttl
            serialized_value = pickle.dumps(value)
            self.client.setex(key, ttl, serialized_value)
            return True
        except Exception as e:
            print(f"Erro ao armazenar no Redis: {e}")
            return False
    
    def delete(self, key):
        """Remove dados do cache"""
        try:
            return self.client.delete(key) > 0
        except Exception as e:
            print(f"Erro ao deletar do Redis: {e}")
            return False
    
    def exists(self, key):
        """Verifica se uma chave existe no cache"""
        try:
            return self.client.exists(key) > 0
        except Exception as e:
            print(f"Erro ao verificar existência no Redis: {e}")
            return False
    
    def clear(self):
        """Limpa todo o cache"""
        try:
            self.client.flushdb()
            return True
        except Exception as e:
            print(f"Erro ao limpar Redis: {e}")
            return False
    
    # Métodos específicos para CBO
    def get_cbo(self, codigo: str):
        """Recupera um CBO do cache"""
        key = f"cbo:{codigo}"
        return self.get(key)
    
    def set_cbo(self, codigo: str, cbo_data):
        """Armazena um CBO no cache"""
        key = f"cbo:{codigo}"
        return self.set(key, cbo_data)
    
    def delete_cbo(self, codigo: str):
        """Remove um CBO do cache"""
        key = f"cbo:{codigo}"
        return self.delete(key)
    
    def get_all_cbo(self):
        """Recupera todos os CBOs do cache"""
        return self.get("cbo:all")
    
    def set_all_cbo(self, cbo_list):
        """Armazena todos os CBOs no cache"""
        return self.set("cbo:all", cbo_list)
