"""
Script para otimizar o banco de dados do Mini ERP
Cria índices, analisa performance e otimiza consultas
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_connection import get_db
from utils.performance import DatabaseOptimizer, clear_all_cache
from config.constants import DB_CONFIG, PERFORMANCE_CONFIG

def optimize_database():
    """Otimiza o banco de dados"""
    print("🚀 INICIANDO OTIMIZAÇÃO DO BANCO DE DADOS")
    print("=" * 50)
    
    # 1. Criar índices recomendados
    print("\n1. Criando índices de performance...")
    DatabaseOptimizer.create_recommended_indexes()
    
    # 2. Analisar performance
    print("\n2. Analisando performance atual...")
    DatabaseOptimizer.analyze_query_performance()
    
    # 3. Limpar cache
    print("\n3. Limpando cache...")
    clear_all_cache()
    
    # 4. Executar VACUUM para otimizar espaço
    print("\n4. Otimizando espaço em disco...")
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("VACUUM")
        print("✅ VACUUM executado com sucesso!")
        
        # Verificar tamanho do banco
        cursor.execute("PRAGMA page_count")
        page_count = cursor.fetchone()[0]
        
        cursor.execute("PRAGMA page_size")
        page_size = cursor.fetchone()[0]
        
        db_size_mb = (page_count * page_size) / (1024 * 1024)
        print(f"📊 Tamanho do banco: {db_size_mb:.2f} MB")
        
    except Exception as e:
        print(f"❌ Erro ao executar VACUUM: {e}")
    finally:
        conn.close()
    
    # 5. Configurar parâmetros de performance
    print("\n5. Configurando parâmetros de performance...")
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Configurações de performance do SQLite
        cursor.execute("PRAGMA journal_mode=WAL")  # Modo WAL para melhor concorrência
        cursor.execute("PRAGMA synchronous=NORMAL")  # Balance entre performance e segurança
        cursor.execute("PRAGMA cache_size=10000")  # Cache maior
        cursor.execute("PRAGMA temp_store=MEMORY")  # Usar memória para temporários
        cursor.execute("PRAGMA mmap_size=268435456")  # 256MB de mmap
        
        conn.commit()
        print("✅ Parâmetros de performance configurados!")
        
    except Exception as e:
        print(f"❌ Erro ao configurar parâmetros: {e}")
    finally:
        conn.close()
    
    print("\n🎉 OTIMIZAÇÃO CONCLUÍDA COM SUCESSO!")
    print("=" * 50)
    print("Melhorias implementadas:")
    print("✅ Índices de performance criados")
    print("✅ Análise de performance executada")
    print("✅ Cache limpo")
    print("✅ Espaço em disco otimizado")
    print("✅ Parâmetros de performance configurados")
    print("\nO sistema agora deve ter melhor performance!")

def test_performance():
    """Testa performance das consultas otimizadas"""
    print("\n🧪 TESTANDO PERFORMANCE DAS CONSULTAS")
    print("=" * 50)
    
    from utils.performance import (
        get_dashboard_stats_cached, 
        get_recent_activity_cached,
        get_low_stock_products_cached
    )
    
    import time
    
    # Teste 1: Dashboard stats
    print("Testando estatísticas do dashboard...")
    start_time = time.time()
    stats = get_dashboard_stats_cached()
    end_time = time.time()
    print(f"✅ Dashboard stats: {(end_time - start_time)*1000:.2f}ms")
    print(f"   Clientes: {stats['total_clients']}")
    print(f"   Produtos: {stats['total_products']}")
    
    # Teste 2: Atividade recente
    print("\nTestando atividade recente...")
    start_time = time.time()
    activity = get_recent_activity_cached(10)
    end_time = time.time()
    print(f"✅ Atividade recente: {(end_time - start_time)*1000:.2f}ms")
    print(f"   Registros: {len(activity)}")
    
    # Teste 3: Produtos com estoque baixo
    print("\nTestando produtos com estoque baixo...")
    start_time = time.time()
    low_stock = get_low_stock_products_cached()
    end_time = time.time()
    print(f"✅ Estoque baixo: {(end_time - start_time)*1000:.2f}ms")
    print(f"   Produtos: {len(low_stock)}")
    
    print("\n🎯 TESTES DE PERFORMANCE CONCLUÍDOS!")

def show_database_info():
    """Mostra informações do banco de dados"""
    print("\n📊 INFORMAÇÕES DO BANCO DE DADOS")
    print("=" * 50)
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Informações gerais
        cursor.execute("PRAGMA user_version")
        user_version = cursor.fetchone()[0]
        print(f"Versão do banco: {user_version}")
        
        # Tabelas
        cursor.execute("""
            SELECT name, 
                   (SELECT COUNT(*) FROM sqlite_master WHERE type='index' AND tbl_name=m.name) as index_count
            FROM sqlite_master m 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        
        tables = cursor.fetchall()
        print(f"\nTabelas ({len(tables)}):")
        for table_name, index_count in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            row_count = cursor.fetchone()[0]
            print(f"  {table_name}: {row_count} registros, {index_count} índices")
        
        # Índices
        cursor.execute("""
            SELECT name, tbl_name, sql
            FROM sqlite_master 
            WHERE type='index' AND name NOT LIKE 'sqlite_%'
            ORDER BY tbl_name, name
        """)
        
        indexes = cursor.fetchall()
        print(f"\nÍndices ({len(indexes)}):")
        for index_name, table_name, sql in indexes:
            print(f"  {table_name}.{index_name}")
        
        # Configurações atuais
        print(f"\nConfigurações atuais:")
        cursor.execute("PRAGMA journal_mode")
        journal_mode = cursor.fetchone()[0]
        print(f"  Journal mode: {journal_mode}")
        
        cursor.execute("PRAGMA synchronous")
        synchronous = cursor.fetchone()[0]
        print(f"  Synchronous: {synchronous}")
        
        cursor.execute("PRAGMA cache_size")
        cache_size = cursor.fetchone()[0]
        print(f"  Cache size: {cache_size}")
        
    finally:
        conn.close()

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Otimizador do banco de dados Mini ERP")
    parser.add_argument("--optimize", action="store_true", help="Executar otimização completa")
    parser.add_argument("--test", action="store_true", help="Testar performance")
    parser.add_argument("--info", action="store_true", help="Mostrar informações do banco")
    
    args = parser.parse_args()
    
    if args.optimize:
        optimize_database()
    
    if args.test:
        test_performance()
    
    if args.info:
        show_database_info()
    
    if not any([args.optimize, args.test, args.info]):
        print("Mini ERP - Otimizador de Banco de Dados")
        print("=" * 50)
        print("Uso:")
        print("  python optimize_database.py --optimize  # Otimizar banco")
        print("  python optimize_database.py --test      # Testar performance")
        print("  python optimize_database.py --info      # Mostrar informações")
        print("  python optimize_database.py --optimize --test --info  # Tudo")
