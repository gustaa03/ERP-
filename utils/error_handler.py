"""
Sistema de tratamento e logging de erros para o Mini ERP
"""
import logging
import traceback
import sys
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, Any
from PySide6.QtWidgets import QMessageBox, QWidget

class ErrorHandler:
    """Classe para gerenciar erros do sistema"""
    
    def __init__(self, log_file: str = "logs/erp_errors.log"):
        self.log_file = Path(log_file)
        self.setup_logging()
        self.last_error_time = {}  # Para cooldown de mensagens
        self.cooldown_seconds = 5  # Cooldown de 5 segundos
    
    def setup_logging(self):
        """Configura o sistema de logging"""
        try:
            # Criar diretório de logs se não existir
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Configurar logger
            logging.basicConfig(
                level=logging.ERROR,
                format='%(asctime)s - %(levelname)s - %(message)s',
                handlers=[
                    logging.FileHandler(self.log_file, encoding='utf-8'),
                    logging.StreamHandler(sys.stdout)
                ]
            )
            self.logger = logging.getLogger(__name__)
        except Exception as e:
            print(f"Erro ao configurar logging: {e}")
            self.logger = None
    
    def log_error(self, error: Exception, context: str = "", user_id: Optional[int] = None):
        """
        Registra erro no log
        
        Args:
            error: Exceção ocorrida
            context: Contexto onde o erro ocorreu
            user_id: ID do usuário (se disponível)
        """
        try:
            error_msg = f"ERRO: {type(error).__name__}: {str(error)}"
            if context:
                error_msg = f"[{context}] {error_msg}"
            if user_id:
                error_msg = f"[User: {user_id}] {error_msg}"
            
            # Stack trace completo
            stack_trace = traceback.format_exc()
            full_message = f"{error_msg}\n{stack_trace}"
            
            if self.logger:
                self.logger.error(full_message)
            else:
                print(f"[{datetime.now()}] {full_message}")
                
        except Exception as log_error:
            print(f"Erro crítico no sistema de log: {log_error}")
    
    def show_user_error(self, parent: QWidget, error: Exception, context: str = ""):
        """
        Mostra erro amigável para o usuário
        
        Args:
            parent: Widget pai para o diálogo
            error: Exceção ocorrida
            context: Contexto do erro
        """
        try:
            # Verificar cooldown
            current_time = datetime.now()
            if context in self.last_error_time:
                time_diff = (current_time - self.last_error_time[context]).total_seconds()
                if time_diff < self.cooldown_seconds:
                    return  # Cooldown ativo, não mostrar novamente
            
            self.last_error_time[context] = current_time
            # Mensagens amigáveis para erros comuns
            error_messages = {
                'PermissionError': 'Erro de permissão. Verifique se o arquivo não está aberto em outro programa.',
                'FileNotFoundError': 'Arquivo não encontrado. Verifique se o caminho está correto.',
                'sqlite3.OperationalError': 'Erro no banco de dados. Tente novamente ou reinicie o sistema.',
                'ImportError': 'Dependência não encontrada. Verifique se todos os componentes estão instalados.',
                'ConnectionError': 'Erro de conexão. Verifique sua conexão com a internet.',
                'ValueError': 'Dados inválidos fornecidos. Verifique os valores inseridos.',
                'KeyError': 'Erro interno de dados. Contate o suporte técnico.',
            }
            
            error_type = type(error).__name__
            user_message = error_messages.get(error_type, f"Erro inesperado: {str(error)}")
            
            if context:
                user_message = f"Erro em {context}: {user_message}"
            
            QMessageBox.critical(
                parent, 
                "Erro no Sistema", 
                f"{user_message}\n\nO erro foi registrado para análise."
            )
            
        except Exception as display_error:
            print(f"Erro crítico ao exibir mensagem de erro: {display_error}")
    
    def handle_critical_error(self, error: Exception, context: str = ""):
        """
        Trata erros críticos que podem travar o sistema
        
        Args:
            error: Exceção crítica
            context: Contexto do erro
        """
        try:
            self.log_error(error, f"CRÍTICO - {context}")
            
            # Para erros críticos, tentar recuperação básica
            if isinstance(error, (sqlite3.Error, ConnectionError)):
                print("Tentando recuperação de conexão...")
                # Aqui poderia implementar lógica de reconexão
            
        except Exception as handler_error:
            print(f"Erro crítico no handler: {handler_error}")
            sys.exit(1)  # Última opção para evitar corrupção

# Instância global do handler de erros
error_handler = ErrorHandler()

def safe_execute(func, *args, **kwargs):
    """
    Executa função de forma segura com tratamento de erro
    
    Args:
        func: Função a ser executada
        *args: Argumentos posicionais
        **kwargs: Argumentos nomeados
    
    Returns:
        Resultado da função ou None em caso de erro
    """
    try:
        return func(*args, **kwargs)
    except Exception as e:
        error_handler.log_error(e, f"safe_execute({func.__name__})")
        return None

def database_safe_execute(func, *args, **kwargs):
    """
    Executa operação de banco de forma segura
    
    Args:
        func: Função de banco a ser executada
        *args: Argumentos posicionais
        **kwargs: Argumentos nomeados
    
    Returns:
        Resultado da função ou valor padrão em caso de erro
    """
    try:
        return func(*args, **kwargs)
    except Exception as e:
        error_handler.log_error(e, f"database_operation({func.__name__})")
        # Retornar valores padrão seguros para operações de banco
        if 'get_all' in func.__name__:
            return []
        elif 'get_by_id' in func.__name__:
            return None
        elif 'create' in func.__name__ or 'update' in func.__name__ or 'delete' in func.__name__:
            return False
        else:
            return None
