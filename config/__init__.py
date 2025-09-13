"""
Pacote de configurações do Mini ERP
"""

# Importar funções do config.py diretamente
import sys
import os

# Adicionar o diretório pai ao path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Importar diretamente do arquivo config.py
import importlib.util
config_path = os.path.join(parent_dir, 'config.py')
spec = importlib.util.spec_from_file_location("config_module", config_path)
config_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(config_module)

# Expor as funções
get_theme_colors = config_module.get_theme_colors
get_database_path = config_module.get_database_path
ensure_directories = config_module.ensure_directories
UI_CONFIG = config_module.UI_CONFIG
STOCK_CONFIG = config_module.STOCK_CONFIG

__all__ = ['get_theme_colors', 'get_database_path', 'ensure_directories', 'UI_CONFIG', 'STOCK_CONFIG']
