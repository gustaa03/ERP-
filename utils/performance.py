"""
Utilitários de performance para o Mini ERP
Inclui cache, lazy loading e otimizações de consulta
"""
import time
import threading
from typing import Any, Dict, List, Optional, Callable
from functools import wraps
# Importar constantes com fallback
import sys
import os

# Adicionar o diretório raiz do projeto ao Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from config.constants import PERFORMANCE_CONFIG, DB_CONFIG
except ImportError as e:
    print(f"Erro ao importar constantes de performance: {e}")
    # Valores padrão como fallback
    class PERFORMANCE_CONFIG:
        CACHE_TTL_SECONDS = 300
        MAX_CACHE_SIZE = 1000
        DEFAULT_PAGE_SIZE = 50
        MAX_PAGE_SIZE = 1000
        LAZY_LOAD_BATCH_SIZE = 20
    
    class DB_CONFIG:
        RECOMMENDED_INDEXES = []
        OPTIMIZED_QUERIES = {}
from database.db_connection import get_db

class SimpleCache:
    """Cache simples em memória com TTL"""
    
    def __init__(self, ttl_seconds=PERFORMANCE_CONFIG.CACHE_TTL_SECONDS, 
                 max_size=PERFORMANCE_CONFIG.MAX_CACHE_SIZE):
        self.cache = {}
        self.timestamps = {}
        self.ttl = ttl_seconds
        self.max_size = max_size
        self.lock = threading.RLock()
    
    def get(self, key: str) -> Optional[Any]:
        """Recupera valor do cache"""
        with self.lock:
            if key not in self.cache:
                return None
            
            # Verificar TTL
            if time.time() - self.timestamps[key] > self.ttl:
                self._remove(key)
                return None
            
            return self.cache[key]
    
    def set(self, key: str, value: Any) -> None:
        """Armazena valor no cache"""
        with self.lock:
            # Verificar tamanho máximo
            if len(self.cache) >= self.max_size:
                self._evict_oldest()
            
            self.cache[key] = value
            self.timestamps[key] = time.time()
    
    def _remove(self, key: str) -> None:
        """Remove item do cache"""
        if key in self.cache:
            del self.cache[key]
            del self.timestamps[key]
    
    def _evict_oldest(self) -> None:
        """Remove item mais antigo"""
        if not self.timestamps:
            return
        
        oldest_key = min(self.timestamps.keys(), key=lambda k: self.timestamps[k])
        self._remove(oldest_key)
    
    def clear(self) -> None:
        """Limpa cache"""
        with self.lock:
            self.cache.clear()
            self.timestamps.clear()
    
    def invalidate_pattern(self, pattern: str) -> None:
        """Invalida itens que correspondem ao padrão"""
        with self.lock:
            keys_to_remove = [key for key in self.cache.keys() if pattern in key]
            for key in keys_to_remove:
                self._remove(key)

# Instância global do cache
cache = SimpleCache()

def cached(ttl_seconds=None, key_prefix=""):
    """Decorator para cache de funções"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Gerar chave do cache
            cache_key = f"{key_prefix}:{func.__name__}:{hash(str(args) + str(kwargs))}"
            
            # Tentar recuperar do cache
            if ttl_seconds is None:
                ttl_seconds = PERFORMANCE_CONFIG.CACHE_TTL_SECONDS
            
            cached_result = cache.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # Executar função e cachear resultado
            result = func(*args, **kwargs)
            cache.set(cache_key, result)
            return result
        
        return wrapper
    return decorator

class LazyLoader:
    """Carregador lazy para dados grandes"""
    
    def __init__(self, load_func: Callable, batch_size=PERFORMANCE_CONFIG.LAZY_LOAD_BATCH_SIZE):
        self.load_func = load_func
        self.batch_size = batch_size
        self.data = []
        self.loaded_count = 0
        self.total_count = None
        self.is_loading = False
    
    def get_batch(self, start_index: int, count: int = None) -> List[Any]:
        """Carrega lote de dados"""
        if count is None:
            count = self.batch_size
        
        end_index = start_index + count
        
        # Se já temos os dados carregados, retornar diretamente
        if end_index <= len(self.data):
            return self.data[start_index:end_index]
        
        # Carregar mais dados se necessário
        if not self.is_loading:
            self._load_more_data()
        
        return self.data[start_index:end_index] if end_index <= len(self.data) else self.data[start_index:]
    
    def _load_more_data(self):
        """Carrega mais dados"""
        if self.is_loading:
            return
        
        self.is_loading = True
        try:
            # Carregar próximo lote
            new_data = self.load_func(len(self.data), self.batch_size)
            if new_data:
                self.data.extend(new_data)
                self.loaded_count += len(new_data)
            else:
                self.total_count = len(self.data)
        finally:
            self.is_loading = False
    
    def get_total_count(self) -> int:
        """Retorna contagem total de itens"""
        if self.total_count is not None:
            return self.total_count
        
        # Se não sabemos o total, carregar até o fim
        while self.is_loading or (self.total_count is None and len(self.data) > 0):
            if not self.is_loading:
                self._load_more_data()
            time.sleep(0.01)  # Pequena pausa para evitar busy waiting
        
        return len(self.data)
    
    def reset(self):
        """Reseta o carregador"""
        self.data.clear()
        self.loaded_count = 0
        self.total_count = None
        self.is_loading = False

class OptimizedQueries:
    """Consultas otimizadas para o banco de dados"""
    
    @staticmethod
    @cached(key_prefix="dashboard")
    def get_dashboard_stats():
        """Busca estatísticas do dashboard em uma única consulta"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute(DB_CONFIG.OPTIMIZED_QUERIES['dashboard_stats'])
            result = cursor.fetchone()
            
            return {
                'total_clients': result[0] or 0,
                'total_products': result[1] or 0,
                'low_stock_count': result[2] or 0,
                'total_payable': result[3] or 0,
                'total_receivable': result[4] or 0
            }
        finally:
            conn.close()
    
    @staticmethod
    @cached(key_prefix="activity", ttl_seconds=60)  # Cache por 1 minuto
    def get_recent_activity(limit=10):
        """Busca atividade recente"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute(DB_CONFIG.OPTIMIZED_QUERIES['recent_activity'])
            results = cursor.fetchall()
            return [dict(row) for row in results]
        finally:
            conn.close()
    
    @staticmethod
    @cached(key_prefix="low_stock", ttl_seconds=300)  # Cache por 5 minutos
    def get_low_stock_products():
        """Busca produtos com estoque baixo"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute(DB_CONFIG.OPTIMIZED_QUERIES['low_stock_products'])
            results = cursor.fetchall()
            return [dict(row) for row in results]
        finally:
            conn.close()
    
    @staticmethod
    def get_paginated_data(table_name: str, page: int = 0, page_size: int = None, 
                          filters: Dict = None, order_by: str = None):
        """Busca dados paginados"""
        if page_size is None:
            page_size = PERFORMANCE_CONFIG.DEFAULT_PAGE_SIZE
        
        offset = page * page_size
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Construir query base
            query = f"SELECT * FROM {table_name}"
            params = []
            
            # Adicionar filtros
            if filters:
                where_clauses = []
                for field, value in filters.items():
                    if value is not None:
                        where_clauses.append(f"{field} = ?")
                        params.append(value)
                
                if where_clauses:
                    query += " WHERE " + " AND ".join(where_clauses)
            
            # Adicionar ordenação
            if order_by:
                query += f" ORDER BY {order_by}"
            
            # Adicionar paginação
            query += " LIMIT ? OFFSET ?"
            params.extend([page_size, offset])
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            # Buscar total de registros
            count_query = f"SELECT COUNT(*) FROM {table_name}"
            if filters:
                where_clauses = []
                for field, value in filters.items():
                    if value is not None:
                        where_clauses.append(f"{field} = ?")
                
                if where_clauses:
                    count_query += " WHERE " + " AND ".join(where_clauses)
            
            cursor.execute(count_query, [p for p in params if p not in [page_size, offset]])
            total_count = cursor.fetchone()[0]
            
            return {
                'data': [dict(row) for row in results],
                'total_count': total_count,
                'page': page,
                'page_size': page_size,
                'total_pages': (total_count + page_size - 1) // page_size
            }
        finally:
            conn.close()

class DatabaseOptimizer:
    """Otimizador de banco de dados"""
    
    @staticmethod
    def create_recommended_indexes():
        """Cria índices recomendados para melhorar performance"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            for index_sql in DB_CONFIG.RECOMMENDED_INDEXES:
                cursor.execute(index_sql)
            
            conn.commit()
            print("✅ Índices de performance criados com sucesso!")
        except Exception as e:
            print(f"❌ Erro ao criar índices: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    @staticmethod
    def analyze_query_performance():
        """Analisa performance das consultas"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Habilitar análise de performance
            cursor.execute("PRAGMA analysis_limit=1000")
            cursor.execute("ANALYZE")
            
            # Buscar estatísticas de tabelas
            cursor.execute("""
                SELECT name, 
                       (SELECT COUNT(*) FROM sqlite_master WHERE type='index' AND tbl_name=m.name) as index_count
                FROM sqlite_master m 
                WHERE type='table' AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """)
            
            tables = cursor.fetchall()
            
            print("📊 ANÁLISE DE PERFORMANCE DO BANCO DE DADOS")
            print("=" * 50)
            
            for table_name, index_count in tables:
                print(f"Tabela: {table_name}")
                print(f"  Índices: {index_count}")
                
                # Contar registros
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                row_count = cursor.fetchone()[0]
                print(f"  Registros: {row_count}")
                print()
            
        finally:
            conn.close()

def invalidate_cache_pattern(pattern: str):
    """Invalida cache por padrão"""
    cache.invalidate_pattern(pattern)

def clear_all_cache():
    """Limpa todo o cache"""
    cache.clear()

# Funções de conveniência
def get_dashboard_stats_cached():
    """Busca estatísticas do dashboard com cache"""
    return OptimizedQueries.get_dashboard_stats()

def get_recent_activity_cached(limit=10):
    """Busca atividade recente com cache"""
    return OptimizedQueries.get_recent_activity(limit)

def get_low_stock_products_cached():
    """Busca produtos com estoque baixo com cache"""
    return OptimizedQueries.get_low_stock_products()

def get_paginated_clients(page=0, page_size=None, filters=None):
    """Busca clientes paginados"""
    return OptimizedQueries.get_paginated_data(
        'clients', page, page_size, filters, 'full_name'
    )

def get_paginated_products(page=0, page_size=None, filters=None):
    """Busca produtos paginados"""
    return OptimizedQueries.get_paginated_data(
        'products', page, page_size, filters, 'description'
    )

def get_paginated_suppliers(page=0, page_size=None, filters=None):
    """Busca fornecedores paginados"""
    return OptimizedQueries.get_paginated_data(
        'suppliers', page, page_size, filters, 'full_name'
    )
