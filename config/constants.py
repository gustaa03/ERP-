"""
Constantes do sistema Mini ERP
Centraliza magic numbers e valores configuráveis
"""

# Dimensões de Interface
class UI_DIMENSIONS:
    """Dimensões padrão da interface"""
    # Tamanhos de janela
    WINDOW_MIN_WIDTH = 1000
    WINDOW_MIN_HEIGHT = 600
    WINDOW_DEFAULT_WIDTH = 1200
    WINDOW_DEFAULT_HEIGHT = 800
    
    # Tamanhos de diálogo
    DIALOG_SMALL_WIDTH = 350
    DIALOG_SMALL_HEIGHT = 200
    DIALOG_MEDIUM_WIDTH = 500
    DIALOG_MEDIUM_HEIGHT = 400
    DIALOG_LARGE_WIDTH = 700
    DIALOG_LARGE_HEIGHT = 600
    
    # Tamanhos de tabela
    TABLE_COLUMN_ID_WIDTH = 50
    TABLE_COLUMN_CODE_WIDTH = 100
    TABLE_COLUMN_NAME_WIDTH = 200
    TABLE_COLUMN_EMAIL_WIDTH = 200
    TABLE_COLUMN_PHONE_WIDTH = 120
    TABLE_COLUMN_DATE_WIDTH = 100
    TABLE_COLUMN_AMOUNT_WIDTH = 100
    TABLE_COLUMN_STATUS_WIDTH = 100
    
    # Alturas de componentes
    TEXT_EDIT_MAX_HEIGHT = 200
    DETAILS_MAX_HEIGHT = 200
    
    # Larguras de componentes
    BUTTON_MIN_WIDTH = 100
    INPUT_MIN_WIDTH = 200
    COMBO_MIN_WIDTH = 200

# Configurações de Performance
class PERFORMANCE_CONFIG:
    """Configurações de performance"""
    # Paginação
    DEFAULT_PAGE_SIZE = 50
    MAX_PAGE_SIZE = 1000
    
    # Cache
    CACHE_TTL_SECONDS = 300  # 5 minutos
    MAX_CACHE_SIZE = 1000
    
    # Lazy loading
    ENABLE_LAZY_LOADING = True
    LAZY_LOAD_BATCH_SIZE = 20
    
    # Timeouts
    DB_QUERY_TIMEOUT = 30
    UI_UPDATE_INTERVAL = 1000  # 1 segundo

# Configurações de Relatórios
class REPORT_CONFIG:
    """Configurações de relatórios"""
    # Tamanhos de linha
    REPORT_LINE_LENGTH = 50
    REPORT_SECTION_LENGTH = 30
    
    # Períodos padrão
    DEFAULT_DAYS_BACK = 30
    DEFAULT_MONTHS_BACK = 3
    
    # Limites
    MAX_REPORT_ITEMS = 1000

# Configurações de Validação
class VALIDATION_CONFIG:
    """Configurações de validação"""
    # Tamanhos mínimos
    MIN_PASSWORD_LENGTH = 6
    MIN_NAME_LENGTH = 2
    MAX_NAME_LENGTH = 100
    MAX_DESCRIPTION_LENGTH = 500
    
    # Valores padrão
    DEFAULT_MIN_STOCK = 5
    DEFAULT_LOW_STOCK_THRESHOLD = 10

# Configurações de Layout
class LAYOUT_CONFIG:
    """Configurações de layout"""
    # Espaçamentos
    DEFAULT_SPACING = 10
    FORM_SPACING = 10
    DIALOG_SPACING = 15
    DIALOG_MARGINS = 20
    
    # Tamanhos de splitter
    SPLITTER_MAIN_SIZES = [800, 300]
    SPLITTER_DETAILS_SIZES = [600, 400]

# Configurações de Banco de Dados
class DB_CONFIG:
    """Configurações de banco de dados"""
    # Índices recomendados
    RECOMMENDED_INDEXES = [
        "CREATE INDEX IF NOT EXISTS idx_clients_document ON clients(document);",
        "CREATE INDEX IF NOT EXISTS idx_clients_name ON clients(full_name);",
        "CREATE INDEX IF NOT EXISTS idx_suppliers_document ON suppliers(document);",
        "CREATE INDEX IF NOT EXISTS idx_suppliers_name ON suppliers(full_name);",
        "CREATE INDEX IF NOT EXISTS idx_products_code ON products(code);",
        "CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);",
        "CREATE INDEX IF NOT EXISTS idx_finance_due_date ON finance(due_date);",
        "CREATE INDEX IF NOT EXISTS idx_finance_type ON finance(type);",
        "CREATE INDEX IF NOT EXISTS idx_stock_movements_product ON stock_movements(product_id);",
        "CREATE INDEX IF NOT EXISTS idx_stock_movements_date ON stock_movements(created_at);",
        "CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON logs(timestamp);",
        "CREATE INDEX IF NOT EXISTS idx_logs_user ON logs(user_id);",
        "CREATE INDEX IF NOT EXISTS idx_contas_pagar_vencimento ON contas_pagar(data_vencimento);",
        "CREATE INDEX IF NOT EXISTS idx_contas_pagar_situacao ON contas_pagar(situacao);",
        "CREATE INDEX IF NOT EXISTS idx_contas_receber_vencimento ON contas_receber(data_vencimento);",
        "CREATE INDEX IF NOT EXISTS idx_contas_receber_situacao ON contas_receber(situacao);",
    ]
    
    # Consultas otimizadas
    OPTIMIZED_QUERIES = {
        'dashboard_stats': """
            SELECT 
                (SELECT COUNT(*) FROM clients) as total_clients,
                (SELECT COUNT(*) FROM products) as total_products,
                (SELECT COUNT(*) FROM products WHERE quantity <= min_stock) as low_stock_count,
                (SELECT COALESCE(SUM(valor_original), 0) FROM contas_pagar 
                 WHERE situacao IN ('em_aberto', 'pendente') AND strftime('%Y-%m', data_vencimento) = strftime('%Y-%m', 'now')) as total_payable,
                (SELECT COALESCE(SUM(valor_original), 0) FROM contas_receber 
                 WHERE situacao IN ('em_aberto', 'pendente') AND strftime('%Y-%m', data_vencimento) = strftime('%Y-%m', 'now')) as total_receivable
        """,
        'recent_activity': """
            SELECT l.*, u.full_name as user_name
            FROM logs l
            LEFT JOIN users u ON l.user_id = u.id
            ORDER BY l.timestamp DESC
            LIMIT 10
        """,
        'low_stock_products': """
            SELECT * FROM products 
            WHERE quantity <= min_stock
            ORDER BY (quantity - min_stock)
            LIMIT 50
        """
    }

# Configurações de Tema
class THEME_CONFIG:
    """Configurações de tema"""
    # Cores padrão
    COLORS = {
        'primary': '#2196F3',
        'secondary': '#FFC107',
        'success': '#4CAF50',
        'danger': '#F44336',
        'warning': '#FF9800',
        'info': '#00BCD4',
        'light': '#F5F5F5',
        'dark': '#212121',
        'white': '#FFFFFF',
        'gray': '#757575',
        'border': '#DDD',
        'hover': '#F0F0F0'
    }
    
    # Estilos CSS reutilizáveis
    COMMON_STYLES = {
        'button_primary': """
            QPushButton {
                background-color: {primary};
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """,
        'input_field': """
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
                background-color: white;
                border: 1px solid #ddd;
                padding: 10px 12px;
                border-radius: 4px;
                font-size: 14px;
                min-height: 20px;
                min-width: 200px;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
                border: 2px solid {primary};
            }
        """,
        'table_widget': """
            QTableWidget {
                background-color: white;
                gridline-color: #ddd;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #eee;
            }
            QTableWidget::item:selected {
                background-color: transparent;
                color: {text};
                border: 2px solid {primary};
                border-radius: 4px;
            }
            QTableWidget::item:hover {
                background-color: #f0f0f0;
            }
            QHeaderView::section {
                background-color: white;
                color: black;
                padding: 8px;
                border: 1px solid #ddd;
                font-weight: bold;
                text-align: center;
            }
        """,
        'group_box': """
            QGroupBox {
                font-weight: bold;
                border: 2px solid #ddd;
                border-radius: 4px;
                margin-top: 8px;
                padding-top: 16px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px 0 8px;
            }
        """
    }