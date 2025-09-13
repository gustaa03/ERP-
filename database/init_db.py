"""
Inicialização do banco de dados
"""
import sqlite3
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DATABASE_CONFIG

def init_database():
    """Inicializa o banco de dados com dados padrão"""
    
    # Criar diretório se não existir
    db_dir = os.path.dirname(DATABASE_CONFIG['path'])
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
    
    # Conectar ao banco
    conn = sqlite3.connect(DATABASE_CONFIG['path'])
    cursor = conn.cursor()
    
    try:
        # Criar tabelas se não existirem
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT,
                role TEXT NOT NULL DEFAULT 'user',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                document TEXT UNIQUE NOT NULL,
                email TEXT,
                phone TEXT,
                address TEXT,
                city TEXT,
                state TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                document TEXT UNIQUE NOT NULL,
                email TEXT,
                phone TEXT,
                address TEXT,
                city TEXT,
                state TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                description TEXT NOT NULL,
                category TEXT,
                supplier TEXT,
                cost_price REAL NOT NULL,
                sale_price REAL NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0,
                min_stock INTEGER NOT NULL DEFAULT 5,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                movement_type TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                reason TEXT,
                user_id INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products (id),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS finance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                value REAL NOT NULL,
                category TEXT NOT NULL,
                type TEXT NOT NULL,
                due_date DATE,
                status TEXT NOT NULL DEFAULT 'pending',
                user_id INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                module TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        # Tabela do Plano de Contas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS plano_contas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE NOT NULL,
                descricao TEXT NOT NULL,
                tipo TEXT NOT NULL,
                natureza TEXT NOT NULL,
                nivel INTEGER NOT NULL,
                conta_pai_id INTEGER,
                ativo BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conta_pai_id) REFERENCES plano_contas (id)
            )
        """)
        
        
        # Tabela de Conciliação Bancária
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conciliacao_bancaria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                banco_id INTEGER NOT NULL,
                data_movimento DATE NOT NULL,
                descricao TEXT NOT NULL,
                valor REAL NOT NULL,
                tipo TEXT NOT NULL,
                status TEXT DEFAULT 'pendente',
                data_conciliacao DATETIME,
                documento TEXT,
                observacoes TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (banco_id) REFERENCES bancos (id)
            )
        """)
        
        # Tabela de Fornecedores
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fornecedores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                cpf_cnpj TEXT UNIQUE NOT NULL,
                telefone TEXT,
                email TEXT,
                endereco TEXT,
                cidade TEXT,
                estado TEXT,
                conta_contabil_id INTEGER,
                ativo BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conta_contabil_id) REFERENCES plano_contas (id)
            )
        """)
        
        # Tabela de Bancos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bancos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                agencia TEXT,
                conta TEXT,
                saldo_inicial REAL DEFAULT 0,
                plano_conta_id INTEGER NOT NULL,
                ativo BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (plano_conta_id) REFERENCES plano_contas (id)
            )
        """)
        
        # Tabela de Contas a Pagar
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contas_pagar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fornecedor_id INTEGER,
                descricao TEXT NOT NULL,
                numero_documento TEXT,
                data_emissao DATE,
                data_vencimento DATE NOT NULL,
                valor_original REAL NOT NULL,
                juros_multa REAL DEFAULT 0,
                situacao TEXT DEFAULT 'em_aberto',
                data_pagamento DATE,
                valor_pago REAL,
                forma_pagamento TEXT,
                banco_id INTEGER,
                observacoes TEXT,
                observacoes_pagamento TEXT,
                conta_contabil_id INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (fornecedor_id) REFERENCES fornecedores (id),
                FOREIGN KEY (banco_id) REFERENCES bancos (id),
                FOREIGN KEY (conta_contabil_id) REFERENCES plano_contas (id)
            )
        """)
        
        # Tabela de Contas a Receber
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contas_receber (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER,
                descricao TEXT NOT NULL,
                numero_nf TEXT,
                data_emissao DATE,
                data_vencimento DATE NOT NULL,
                valor_original REAL NOT NULL,
                desconto_abatimento REAL DEFAULT 0,
                situacao TEXT DEFAULT 'em_aberto',
                data_recebimento DATE,
                valor_recebido REAL,
                forma_recebimento TEXT,
                banco_id INTEGER,
                observacoes TEXT,
                observacoes_recebimento TEXT,
                conta_contabil_id INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (cliente_id) REFERENCES clients (id),
                FOREIGN KEY (banco_id) REFERENCES bancos (id),
                FOREIGN KEY (conta_contabil_id) REFERENCES plano_contas (id)
            )
        """)
        
        # Tabela de baixa de títulos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS baixa_titulos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo_id INTEGER NOT NULL,
                tipo_titulo TEXT NOT NULL, -- 'pagar' ou 'receber'
                data_baixa DATE NOT NULL,
                valor_baixa REAL NOT NULL,
                banco_id INTEGER,
                forma_pagamento TEXT,
                juros_multa REAL DEFAULT 0,
                desconto REAL DEFAULT 0,
                usuario_id INTEGER,
                observacoes TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (banco_id) REFERENCES bancos (id),
                FOREIGN KEY (usuario_id) REFERENCES users (id)
            )
        """)
        
        # Comandos ALTER TABLE removidos - tabelas já criadas com estrutura completa
        
        # Verificar se já existe usuário admin
        cursor.execute("SELECT id FROM users WHERE username = 'admin'")
        if not cursor.fetchone():
            # Criar usuário admin padrão
            import bcrypt
            password_hash = bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt())
            cursor.execute("""
                INSERT INTO users (username, password, full_name, email, role, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, ("admin", password_hash.decode('utf-8'), "Administrador", "admin@minierp.com", "admin", "2024-01-01 00:00:00"))
            
            print("✅ Usuário admin criado com sucesso!")
            print("   Usuário: admin")
            print("   Senha: 123")
        
        # Criar índices de performance
        print("Criando índices de performance...")
        try:
            import os
            import sys
            constants_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'constants.py')
            if os.path.exists(constants_path):
                import importlib.util
                spec = importlib.util.spec_from_file_location("constants", constants_path)
                constants_module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(constants_module)
                DB_CONFIG = constants_module.DB_CONFIG
            else:
                print("⚠️ Arquivo constants.py não encontrado, pulando criação de índices")
                DB_CONFIG = None
        except ImportError:
            print("⚠️ Erro ao importar constants.py, pulando criação de índices")
            DB_CONFIG = None
        
        if DB_CONFIG and hasattr(DB_CONFIG, 'RECOMMENDED_INDEXES'):
            for index_sql in DB_CONFIG.RECOMMENDED_INDEXES:
                try:
                    cursor.execute(index_sql)
                except Exception as e:
                    print(f"⚠️ Aviso ao criar índice: {e}")
        else:
            print("⚠️ Índices não disponíveis, continuando sem otimizações")
        
        conn.commit()
        print("✅ Banco de dados inicializado com sucesso!")
        print("✅ Índices de performance criados!")
        
    except Exception as e:
        print(f"❌ Erro ao inicializar banco: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    init_database()
