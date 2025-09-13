"""
Gerenciamento de conexão com o banco de dados SQLite
"""
import sqlite3
import os
from pathlib import Path
from config import get_database_path, ensure_directories

class DatabaseConnection:
    """Classe para gerenciar conexões com o banco SQLite"""
    
    def __init__(self):
        self.db_path = get_database_path()
        ensure_directories()
        self._create_tables()
    
    def get_connection(self):
        """Retorna uma nova conexão com o banco"""
        try:
            conn = sqlite3.connect(self.db_path, timeout=30.0)
            conn.row_factory = sqlite3.Row  # Para retornar resultados como dicionários
            # Configurações de performance e segurança
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA journal_mode = WAL")
            return conn
        except sqlite3.Error as e:
            print(f"Erro crítico ao conectar com banco de dados: {e}")
            raise
        except Exception as e:
            print(f"Erro inesperado na conexão: {e}")
            raise
    
    def _create_tables(self):
        """Cria todas as tabelas necessárias"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
        
            # Tabela de usuários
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
            
            # Tabela de clientes
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    document TEXT UNIQUE NOT NULL,
                    phone TEXT,
                    email TEXT,
                    address TEXT,
                    city TEXT,
                    state TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabela de fornecedores
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS suppliers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    document TEXT UNIQUE NOT NULL,
                    phone TEXT,
                    email TEXT,
                    address TEXT,
                    city TEXT,
                    state TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabela de produtos
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT UNIQUE NOT NULL,
                    description TEXT NOT NULL,
                    category TEXT,
                    supplier TEXT,
                    cost_price REAL NOT NULL DEFAULT 0,
                    sale_price REAL NOT NULL DEFAULT 0,
                    quantity INTEGER NOT NULL DEFAULT 0,
                    min_stock INTEGER NOT NULL DEFAULT 5,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabela de movimentações de estoque
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS stock_movements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    type TEXT NOT NULL CHECK (type IN ('entrada', 'saida')),
                    user_id INTEGER NOT NULL,
                    date DATETIME DEFAULT CURRENT_TIMESTAMP,
                    description TEXT,
                    FOREIGN KEY (product_id) REFERENCES products (id),
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Tabela de contas financeiras
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS finance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    type TEXT NOT NULL CHECK (type IN ('pagar', 'receber')),
                    category TEXT NOT NULL,
                    amount REAL NOT NULL,
                    due_date DATETIME NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pendente' CHECK (status IN ('pendente', 'pago', 'recebido')),
                    user_id INTEGER NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Tabela de logs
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
            
            # Tabela de Bancos
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bancos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    agencia TEXT,
                    conta TEXT,
                    saldo_inicial REAL DEFAULT 0,
                    plano_conta_id INTEGER,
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
                    FOREIGN KEY (fornecedor_id) REFERENCES suppliers (id),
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
                    tipo_titulo TEXT NOT NULL,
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
            
            # Criar índices para melhor performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_clients_document ON clients(document)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_clients_name ON clients(full_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_suppliers_document ON suppliers(document)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_suppliers_name ON suppliers(full_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_code ON products(code)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_category ON products(category)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_stock_movements_product ON stock_movements(product_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_stock_movements_date ON stock_movements(date)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_finance_due_date ON finance(due_date)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_finance_status ON finance(status)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_finance_type ON finance(type)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON logs(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_logs_user ON logs(user_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_contas_pagar_vencimento ON contas_pagar(data_vencimento)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_contas_pagar_situacao ON contas_pagar(situacao)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_contas_receber_vencimento ON contas_receber(data_vencimento)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_contas_receber_situacao ON contas_receber(situacao)")
            
            conn.commit()
            
            # Criar usuário administrador padrão se não existir
            self._create_default_admin(cursor)
            conn.commit()
            
        except Exception as e:
            print(f"Erro crítico ao criar tabelas: {e}")
            if conn:
                conn.rollback()
            raise  # Re-raise para indicar falha crítica
        finally:
            if conn:
                conn.close()
    
    def _create_default_admin(self, cursor):
        """Cria usuário administrador padrão"""
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'admin'")
        admin_count = cursor.fetchone()[0]
        
        if admin_count == 0:
            import bcrypt
            # Senha padrão: admin123
            password_hash = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt())
            cursor.execute("""
                INSERT INTO users (username, password, full_name, email, role)
                VALUES (?, ?, ?, ?, ?)
            """, ("admin", password_hash.decode('utf-8'), "Administrador", "admin@erp.com", "admin"))

# Instância global da conexão
db_connection = DatabaseConnection()

def get_db():
    """Retorna uma nova conexão com o banco"""
    return db_connection.get_connection()
