"""
Configurações gerais do Mini ERP
"""
import os
from pathlib import Path

# Caminhos do projeto
PROJECT_ROOT = Path(__file__).parent
DATABASE_PATH = PROJECT_ROOT / "database" / "mini_erp.db"
ASSETS_PATH = PROJECT_ROOT / "assets"

# Configurações do banco de dados
DATABASE_CONFIG = {
    "path": str(DATABASE_PATH),
    "timeout": 30
}

# Configurações da interface
UI_CONFIG = {
    "theme": "light",  # light ou dark
    "window_width": 1200,
    "window_height": 800,
    "min_width": 800,
    "min_height": 600
}

# Configurações de segurança
SECURITY_CONFIG = {
    "password_min_length": 6,
    "session_timeout": 3600,  # 1 hora em segundos
    "max_login_attempts": 3
}

# Configurações de relatórios
REPORT_CONFIG = {
    "default_format": "excel",  # excel ou pdf
    "date_format": "%d/%m/%Y",
    "datetime_format": "%d/%m/%Y %H:%M"
}

# Configurações de estoque
STOCK_CONFIG = {
    "default_min_stock": 5,
    "low_stock_threshold": 10
}

# Configurações financeiras
FINANCE_CONFIG = {
    "currency_symbol": "R$",
    "decimal_places": 2
}

# Cores do tema
THEME_COLORS = {
    "light": {
        "primary": "#2196F3",
        "secondary": "#FFC107",
        "success": "#4CAF50",
        "danger": "#F44336",
        "warning": "#FF9800",
        "info": "#00BCD4",
        "background": "#FFFFFF",
        "surface": "#F5F5F5",
        "text": "#212121",
        "text_secondary": "#757575"
    },
    "dark": {
        "primary": "#2196F3",
        "secondary": "#FFC107",
        "success": "#4CAF50",
        "danger": "#F44336",
        "warning": "#FF9800",
        "info": "#00BCD4",
        "background": "#121212",
        "surface": "#1E1E1E",
        "text": "#FFFFFF",
        "text_secondary": "#B0B0B0"
    }
}

def get_theme_colors():
    """Retorna as cores do tema atual"""
    return THEME_COLORS[UI_CONFIG["theme"]]

def get_database_path():
    """Retorna o caminho do banco de dados"""
    return DATABASE_CONFIG["path"]

def ensure_directories():
    """Cria os diretórios necessários se não existirem"""
    os.makedirs(PROJECT_ROOT / "database", exist_ok=True)
    os.makedirs(ASSETS_PATH / "icons", exist_ok=True)
    os.makedirs(ASSETS_PATH / "images", exist_ok=True)
    os.makedirs(ASSETS_PATH / "styles", exist_ok=True)
    os.makedirs(PROJECT_ROOT / "scripts", exist_ok=True)

# Importar constantes de performance
try:
    import os
    constants_path = os.path.join(os.path.dirname(__file__), 'constants.py')
    if os.path.exists(constants_path):
        import importlib.util
        spec = importlib.util.spec_from_file_location("constants", constants_path)
        constants_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(constants_module)
        UI_DIMENSIONS = constants_module.UI_DIMENSIONS
        PERFORMANCE_CONFIG = constants_module.PERFORMANCE_CONFIG
        REPORT_CONFIG = constants_module.REPORT_CONFIG
    else:
        UI_DIMENSIONS = None
        PERFORMANCE_CONFIG = None
        REPORT_CONFIG = None
except ImportError:
    # Fallback se constants.py não existir
    UI_DIMENSIONS = None
    PERFORMANCE_CONFIG = None
    REPORT_CONFIG = None
