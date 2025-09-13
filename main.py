"""
Mini ERP - Sistema de Gestão Empresarial
Arquivo principal para execução do sistema
"""
import sys
import os
import traceback
from PySide6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                               QWidget, QMenuBar, QMenu, QStatusBar, QMessageBox,
                               QToolBar, QSplitter, QStackedWidget, QTabWidget, 
                               QPushButton, QLabel, QTabBar)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QIcon, QFont, QPixmap, QAction, QPainter, QPen

# Importar sistema de tratamento de erros
try:
    from utils.error_handler import error_handler, safe_execute, database_safe_execute
except ImportError as e:
    print(f"Aviso: Sistema de tratamento de erros não disponível: {e}")
    # Fallback simples
    def safe_execute(func, *args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            print(f"Erro em {func.__name__}: {e}")
            return None
    
    def database_safe_execute(func, *args, **kwargs):
        return safe_execute(func, *args, **kwargs)
    
    class DummyErrorHandler:
        def log_error(self, error, context="", user_id=None):
            print(f"Erro: {error}")
        def show_user_error(self, parent, error, context=""):
            if parent:
                QMessageBox.critical(parent, "Erro", str(error))
        def handle_critical_error(self, error, context=""):
            print(f"Erro crítico: {error}")
    
    error_handler = DummyErrorHandler()

# Importar módulos do sistema com proteção contra erros
modules_loaded = {}
try:
    from modules.login.login_ui import LoginWindow
    modules_loaded['login'] = LoginWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de login")
    modules_loaded['login'] = None

try:
    from modules.login.user_management import UserManagementWindow
    modules_loaded['user_management'] = UserManagementWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de usuários")
    modules_loaded['user_management'] = None

try:
    from modules.dashboard.dashboard_ui import DashboardWindow
    modules_loaded['dashboard'] = DashboardWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do dashboard")
    modules_loaded['dashboard'] = None

try:
    from modules.clients.clients_ui import ClientsWindow
    modules_loaded['clients'] = ClientsWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de clientes")
    modules_loaded['clients'] = None

try:
    from modules.suppliers.suppliers_ui import SuppliersWindow
    modules_loaded['suppliers'] = SuppliersWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de fornecedores")
    modules_loaded['suppliers'] = None

try:
    from modules.stock.stock_ui import StockWindow
    modules_loaded['stock'] = StockWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de estoque")
    modules_loaded['stock'] = None

try:
    from modules.finance.contas_pagar.contas_pagar_ui import ContasPagarWindow
    modules_loaded['contas_pagar'] = ContasPagarWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de contas a pagar")
    modules_loaded['contas_pagar'] = None

try:
    from modules.finance.contas_receber.contas_receber_ui import ContasReceberWindow
    modules_loaded['contas_receber'] = ContasReceberWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de contas a receber")
    modules_loaded['contas_receber'] = None

try:
    from modules.finance.relatorios_financeiros.relatorios_financeiros_ui import RelatoriosFinanceirosWindow
    modules_loaded['relatorios_financeiros'] = RelatoriosFinanceirosWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de relatórios financeiros")
    modules_loaded['relatorios_financeiros'] = None

try:
    from modules.finance.baixa_titulos.baixa_titulos_ui import BaixaTitulosWindow
    modules_loaded['baixa_titulos'] = BaixaTitulosWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de baixa de títulos")
    modules_loaded['baixa_titulos'] = None

try:
    from modules.contabilidade.contabilidade_ui import ContabilidadeWindow
    modules_loaded['contabilidade'] = ContabilidadeWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de contabilidade")
    modules_loaded['contabilidade'] = None

try:
    from modules.bancos.bancos_ui import BancosWindow
    modules_loaded['bancos'] = BancosWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de bancos")
    modules_loaded['bancos'] = None

try:
    from modules.conciliacao_bancaria.conciliacao_ui import ConciliacaoBancariaWindow
    modules_loaded['conciliacao_bancaria'] = ConciliacaoBancariaWindow
except ImportError as e:
    error_handler.log_error(e, "Importação do módulo de conciliação bancária")
    modules_loaded['conciliacao_bancaria'] = None

try:
    from config import UI_CONFIG, get_theme_colors, ensure_directories
except ImportError as e:
    error_handler.handle_critical_error(e, "Importação das configurações")
    sys.exit(1)  # Configurações são críticas

class CustomTabBar(QTabBar):
    """TabBar personalizado com botão de fechar customizado"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTabsClosable(True)
        self.setMovable(True)
        
        # Desabilitar seleção de texto
        self.setElideMode(Qt.TextElideMode.ElideRight)
        self.setUsesScrollButtons(True)
    
    def paintEvent(self, event):
        """Pintar o TabBar com botões de fechar customizados"""
        super().paintEvent(event)
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Desenhar X em cada aba
        for i in range(self.count()):
            if self.tabButton(i, QTabBar.ButtonPosition.RightSide):
                rect = self.tabRect(i)
                close_rect = self.tabButton(i, QTabBar.ButtonPosition.RightSide).geometry()
                
                # Verificar se o mouse está sobre o botão de fechar
                mouse_pos = self.mapFromGlobal(self.cursor().pos())
                is_hover = close_rect.contains(mouse_pos)
                
                # Cor do X
                if is_hover:
                    painter.setPen(QPen(Qt.white, 2))
                    painter.fillRect(close_rect, Qt.red)
                else:
                    painter.setPen(QPen(Qt.black, 2))
                
                # Desenhar X
                margin = 4
                x1 = close_rect.left() + margin
                y1 = close_rect.top() + margin
                x2 = close_rect.right() - margin
                y2 = close_rect.bottom() - margin
                
                painter.drawLine(x1, y1, x2, y2)
                painter.drawLine(x1, y2, x2, y1)
    
    def mousePressEvent(self, event):
        """Interceptar eventos de mouse para evitar seleção de texto"""
        # Verificar se o clique foi no texto da aba
        if event.button() == Qt.LeftButton:
            tab_index = self.tabAt(event.pos())
            if tab_index >= 0:
                # Se clicou no texto, apenas mudar a aba ativa
                self.setCurrentIndex(tab_index)
                return
        
        super().mousePressEvent(event)
    
    def mouseDoubleClickEvent(self, event):
        """Interceptar duplo clique para evitar seleção de texto"""
        # Desabilitar duplo clique que pode causar seleção
        pass

class MainWindow(QMainWindow):
    """Janela principal do Mini ERP"""
    
    def __init__(self):
        super().__init__()
        self.current_user = None
        self.setWindowTitle("Mini ERP - Sistema de Gestão Empresarial")
        self.setMinimumSize(UI_CONFIG["min_width"], UI_CONFIG["min_height"])
        self.resize(UI_CONFIG["window_width"], UI_CONFIG["window_height"])
        
        # Dicionário para armazenar instâncias dos módulos
        self.module_instances = {}
        
        # Centralizar janela
        self.center_window()
        
        # Configurar tema
        self.setup_theme()
        
        # Criar interface
        self.setup_ui()
        
        # Inicialmente ocultar a janela principal
        self.hide()
        
        # Mostrar tela de login primeiro
        self.show_login()
    
    def center_window(self):
        """Centraliza a janela na tela"""
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def setup_theme(self):
        """Configura o tema da interface"""
        colors = get_theme_colors()
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {colors['background']};
                color: {colors['text']};
            }}
            QMenuBar {{
                background-color: {colors['surface']};
                color: {colors['text']};
                border-bottom: 1px solid #ddd;
            }}
            QMenuBar::item {{
                background-color: transparent;
                padding: 8px 16px;
            }}
            QMenuBar::item:selected {{
                background-color: transparent;
                color: {colors['text']};
                border: 2px solid {colors['primary']};
                border-radius: 4px;
            }}
            QMenu {{
                background-color: {colors['surface']};
                color: {colors['text']};
                border: 1px solid #ddd;
            }}
            QMenu::item {{
                padding: 8px 20px;
            }}
            QMenu::item:selected {{
                background-color: transparent;
                color: {colors['text']};
                border: 2px solid {colors['primary']};
                border-radius: 4px;
            }}
            QToolBar {{
                background-color: {colors['surface']};
                border: none;
                spacing: 5px;
            }}
            QToolButton {{
                background-color: transparent;
                border: 1px solid transparent;
                padding: 8px 12px;
                border-radius: 4px;
            }}
            QToolButton:hover {{
                background-color: {colors['primary']};
                color: white;
            }}
            QStatusBar {{
                background-color: {colors['surface']};
                color: {colors['text']};
                border-top: 1px solid #ddd;
            }}
            QTabWidget::pane {{
                border: 1px solid #ddd;
                background-color: {colors['background']};
            }}
            QTabBar::tab {{
                background-color: {colors['surface']};
                color: {colors['text']};
                padding: 8px 16px;
                margin-right: 2px;
                border: 1px solid #ddd;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                user-select: none;
                -webkit-user-select: none;
                -moz-user-select: none;
                -ms-user-select: none;
            }}
            QTabBar::tab:selected {{
                background-color: {colors['background']};
                color: {colors['text']};
                border-bottom: 1px solid {colors['background']};
            }}
            QTabBar::tab:hover {{
                background-color: {colors['primary']};
                color: white;
            }}
            QTabBar::close-button {{
                background: transparent;
                border: none;
                width: 16px;
                height: 16px;
                margin: 2px;
            }}
            QTabBar::close-button:hover {{
                background-color: transparent;
            }}
        """)
    
    def setup_ui(self):
        """Cria a interface principal"""
        # Widget central
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        # Layout principal
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.central_widget.setLayout(self.main_layout)
        
        # Tab widget para abas estilo navegador
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.setMovable(True)
        self.tab_widget.tabCloseRequested.connect(self.close_tab)
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        
        # Usar TabBar personalizado
        custom_tab_bar = CustomTabBar()
        self.tab_widget.setTabBar(custom_tab_bar)
        
        self.main_layout.addWidget(self.tab_widget)
        
        # Criar barra de menu
        self.create_menu_bar()
        
        # Criar barra de ferramentas
        self.create_toolbar()
        
        # Criar barra de status
        self.create_status_bar()
    
    def create_menu_bar(self):
        """Cria a barra de menu"""
        menubar = self.menuBar()
        
        # Menu Sistema
        system_menu = menubar.addMenu("Sistema")
        
        # Ação de logout
        self.logout_action = QAction("Sair", self)
        self.logout_action.triggered.connect(self.logout)
        system_menu.addAction(self.logout_action)
        
        # Menu Módulos
        modules_menu = menubar.addMenu("Módulos")
        
        # Ação Dashboard
        self.dashboard_action = QAction("Dashboard", self)
        self.dashboard_action.triggered.connect(self.show_dashboard)
        modules_menu.addAction(self.dashboard_action)
        
        # Ação Clientes
        self.clients_action = QAction("Clientes", self)
        self.clients_action.triggered.connect(self.show_clients)
        modules_menu.addAction(self.clients_action)
        
        # Ação Fornecedores
        self.suppliers_action = QAction("Fornecedores", self)
        self.suppliers_action.triggered.connect(self.show_suppliers)
        modules_menu.addAction(self.suppliers_action)
        
        # Ação Estoque
        self.stock_action = QAction("Estoque", self)
        self.stock_action.triggered.connect(self.show_stock)
        modules_menu.addAction(self.stock_action)
        
        # Menu Financeiro (com submenu)
        self.financeiro_menu = modules_menu.addMenu("Financeiro")
        
        # Ação Contas a Pagar
        self.contas_pagar_action = QAction("Contas a Pagar", self)
        self.contas_pagar_action.triggered.connect(self.show_contas_pagar)
        self.financeiro_menu.addAction(self.contas_pagar_action)
        
        # Ação Contas a Receber
        self.contas_receber_action = QAction("Contas a Receber", self)
        self.contas_receber_action.triggered.connect(self.show_contas_receber)
        self.financeiro_menu.addAction(self.contas_receber_action)
        
        # Ação Relatórios Financeiros
        self.relatorios_financeiros_action = QAction("Relatórios Financeiros", self)
        self.relatorios_financeiros_action.triggered.connect(self.show_relatorios_financeiros)
        self.financeiro_menu.addAction(self.relatorios_financeiros_action)
        
        # Ação Conciliação Financeira
        self.conciliacao_financeira_action = QAction("Conciliação Financeira", self)
        self.conciliacao_financeira_action.triggered.connect(self.show_conciliacao_financeira)
        self.financeiro_menu.addAction(self.conciliacao_financeira_action)
        
        # Ação Baixa de Títulos
        self.baixa_titulos_action = QAction("Baixa de Títulos", self)
        self.baixa_titulos_action.triggered.connect(self.show_baixa_titulos)
        self.financeiro_menu.addAction(self.baixa_titulos_action)
        
        # Menu Contabilidade
        self.contabilidade_menu = QMenu("Contabilidade", self)
        modules_menu.addMenu(self.contabilidade_menu)
        
        # Ação Plano de Contas
        self.plano_contas_action = QAction("Plano de Contas", self)
        self.plano_contas_action.triggered.connect(self.show_contabilidade)
        self.contabilidade_menu.addAction(self.plano_contas_action)
        
        # Ação Bancos
        self.bancos_action = QAction("Configuração de Bancos", self)
        self.bancos_action.triggered.connect(self.show_bancos)
        self.contabilidade_menu.addAction(self.bancos_action)
        
        # Menu Administração (apenas para admin)
        self.admin_menu = menubar.addMenu("Administração")
        
        # Ação Usuários
        self.users_action = QAction("Usuários", self)
        self.users_action.triggered.connect(self.show_users)
        self.admin_menu.addAction(self.users_action)
        
        # Menu Ajuda
        help_menu = menubar.addMenu("Ajuda")
        
        # Ação Sobre
        about_action = QAction("Sobre", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
        # Inicialmente desabilitar menus
        self.set_menu_enabled(False)
    
    def create_toolbar(self):
        """Cria a barra de ferramentas"""
        toolbar = QToolBar("Ferramentas")
        self.addToolBar(toolbar)
        
        # Botões da toolbar
        toolbar.addAction(self.dashboard_action)
        toolbar.addSeparator()
        toolbar.addAction(self.clients_action)
        toolbar.addAction(self.suppliers_action)
        toolbar.addAction(self.stock_action)
        toolbar.addAction(self.financeiro_menu.menuAction())
        toolbar.addAction(self.contabilidade_menu.menuAction())
        toolbar.addSeparator()
        toolbar.addAction(self.logout_action)
    
    def create_status_bar(self):
        """Cria a barra de status"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Sistema não iniciado")
    
    def set_menu_enabled(self, enabled):
        """Habilita ou desabilita os menus"""
        self.dashboard_action.setEnabled(enabled)
        self.clients_action.setEnabled(enabled)
        self.stock_action.setEnabled(enabled)
        self.financeiro_menu.setEnabled(enabled)
        self.contas_pagar_action.setEnabled(enabled)
        self.contas_receber_action.setEnabled(enabled)
        self.relatorios_financeiros_action.setEnabled(enabled)
        self.conciliacao_financeira_action.setEnabled(enabled)
        self.baixa_titulos_action.setEnabled(enabled)
        self.plano_contas_action.setEnabled(enabled)
        self.bancos_action.setEnabled(enabled)
        self.users_action.setEnabled(enabled and self.current_user and self.current_user['role'] == 'admin')
        self.logout_action.setEnabled(enabled)
    
    def show_login(self):
        """Mostra a tela de login"""
        self.login_window = LoginWindow()
        self.login_window.login_successful.connect(self.on_login_successful)
        
        # Limpar todas as abas
        while self.tab_widget.count() > 0:
            self.tab_widget.removeTab(0)
        
        # Limpar instâncias dos módulos
        self.module_instances.clear()
        
        # Desabilitar menus
        self.set_menu_enabled(False)
        self.status_bar.showMessage("Aguardando login...")
        
        # Mostrar tela de login de forma modal
        self.login_window.show()
    
    def on_login_successful(self, user):
        """Chamado quando login é bem-sucedido"""
        self.current_user = user
        self.login_window.close()
        
        # Habilitar menus
        self.set_menu_enabled(True)
        self.status_bar.showMessage(f"Usuário logado: {user['full_name']}")
        
        # Mostrar a janela principal
        self.show()
        
        # Mostrar dashboard
        self.show_dashboard()
    
    def show_dashboard(self):
        """Mostra o dashboard"""
        if not self.current_user:
            return
        
        # Verificar se dashboard já está aberto
        for i in range(self.tab_widget.count()):
            if self.tab_widget.tabText(i) == "Dashboard":
                self.tab_widget.setCurrentIndex(i)
                return
        
        # Criar novo dashboard
        self.dashboard_window = DashboardWindow(self.current_user)
        
        # Conectar sinais
        self.dashboard_window.open_clients.connect(self.show_clients)
        self.dashboard_window.open_suppliers.connect(self.show_suppliers)
        self.dashboard_window.open_stock.connect(self.show_stock)
        self.dashboard_window.open_contas_pagar.connect(self.show_contas_pagar)
        self.dashboard_window.open_contas_receber.connect(self.show_contas_receber)
        self.dashboard_window.open_relatorios_financeiros.connect(self.show_relatorios_financeiros)
        self.dashboard_window.open_contabilidade.connect(self.show_contabilidade)
        
        # Armazenar instância
        self.module_instances['dashboard'] = self.dashboard_window
        
        # Adicionar aba
        index = self.tab_widget.addTab(self.dashboard_window, "Dashboard")
        self.tab_widget.setCurrentIndex(index)
    
    def close_tab(self, index):
        """Fecha uma aba"""
        if index >= 0 and index < self.tab_widget.count():
            widget = self.tab_widget.widget(index)
            tab_text = self.tab_widget.tabText(index)
            
            # Remover do dicionário de instâncias
            for module_name, instance in self.module_instances.items():
                if instance == widget:
                    del self.module_instances[module_name]
                    break
            
            # Remover a aba
            self.tab_widget.removeTab(index)
            widget.deleteLater()
            
            # Se não há mais abas, mostrar dashboard
            if self.tab_widget.count() == 0:
                self.show_dashboard()
    
    def on_tab_changed(self, index):
        """Chamado quando a aba ativa muda"""
        if index >= 0 and index < self.tab_widget.count():
            widget = self.tab_widget.widget(index)
            tab_text = self.tab_widget.tabText(index)
            
            # Atualizar título da janela
            self.setWindowTitle(f"Mini ERP - {tab_text} - {self.current_user['full_name'] if self.current_user else ''}")
            
            # Atualizar status bar
            self.status_bar.showMessage(f"Módulo ativo: {tab_text}")
    
    def open_module_tab(self, module_name, module_class, title, *args):
        """Abre um módulo em uma nova aba"""
        try:
            # Verificar se o módulo foi carregado corretamente
            if module_class is None:
                error_handler.show_user_error(
                    self, 
                    Exception(f"Módulo {title} não está disponível"), 
                    "Abertura de módulo"
                )
                return
            
            # Verificar se o módulo já está aberto
            for i in range(self.tab_widget.count()):
                if self.tab_widget.tabText(i) == title:
                    self.tab_widget.setCurrentIndex(i)
                    return
            
            # Criar nova instância do módulo
            if args:
                module_instance = module_class(*args)
            else:
                module_instance = module_class(self.current_user)
            
            # Armazenar instância
            self.module_instances[module_name] = module_instance
            
            # Adicionar aba
            index = self.tab_widget.addTab(module_instance, title)
            self.tab_widget.setCurrentIndex(index)
            
            # Conectar sinais se necessário
            if hasattr(module_instance, 'open_dashboard'):
                module_instance.open_dashboard.connect(self.show_dashboard)
            
        except Exception as e:
            error_handler.log_error(e, f"Abertura do módulo {title}", getattr(self.current_user, 'id', None))
            error_handler.show_user_error(self, e, f"Abertura do módulo {title}")
    
    def show_clients(self):
        """Mostra o módulo de clientes"""
        if not self.current_user:
            return
        
        self.open_module_tab('clients', modules_loaded.get('clients'), 'Clientes')
    
    def show_suppliers(self):
        """Mostra o módulo de fornecedores"""
        if not self.current_user:
            return
        
        self.open_module_tab('suppliers', modules_loaded.get('suppliers'), 'Fornecedores')
    
    def show_stock(self):
        """Mostra o módulo de estoque"""
        if not self.current_user:
            return
        
        self.open_module_tab('stock', StockWindow, 'Estoque')
    
    def show_contas_pagar(self):
        """Mostra o módulo de contas a pagar"""
        if not self.current_user:
            return
        
        self.open_module_tab('contas_pagar', ContasPagarWindow, 'Contas a Pagar')
    
    def show_contas_receber(self):
        """Mostra o módulo de contas a receber"""
        if not self.current_user:
            return
        
        self.open_module_tab('contas_receber', ContasReceberWindow, 'Contas a Receber')
    
    def show_relatorios_financeiros(self):
        """Mostra o módulo de relatórios financeiros"""
        if not self.current_user:
            return
        
        self.open_module_tab('relatorios_financeiros', RelatoriosFinanceirosWindow, 'Relatórios Financeiros')
    
    def show_baixa_titulos(self):
        """Mostra o módulo de baixa de títulos"""
        if not self.current_user:
            return
        
        self.open_module_tab('baixa_titulos', BaixaTitulosWindow, 'Baixa de Títulos')
    
    def show_contabilidade(self):
        """Mostra o módulo de contabilidade"""
        if not self.current_user:
            return
        
        self.open_module_tab('contabilidade', ContabilidadeWindow, 'Plano de Contas')
    
    def show_bancos(self):
        """Mostra o módulo de configuração de bancos"""
        if not self.current_user:
            return
        
        self.open_module_tab('bancos', BancosWindow, 'Configuração de Bancos')
    
    def show_conciliacao_financeira(self):
        """Mostra o módulo de conciliação financeira"""
        if not self.current_user:
            return
        
        self.open_module_tab('conciliacao', ConciliacaoBancariaWindow, 'Conciliação Bancária')
    
    def show_users(self):
        """Mostra o módulo de usuários"""
        if not self.current_user or self.current_user['role'] != 'admin':
            QMessageBox.warning(self, "Acesso Negado", "Apenas administradores podem gerenciar usuários.")
            return
        
        # Criar janela de gerenciamento de usuários
        self.users_window = UserManagementWindow(self.current_user)
        self.users_window.show()
    
    def logout(self):
        """Realiza logout do usuário"""
        reply = QMessageBox.question(
            self, "Confirmar Logout",
            "Tem certeza que deseja sair do sistema?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Registrar logout
            if self.current_user:
                from modules.login.login_controller import LoginController
                controller = LoginController()
                controller.logout(self.current_user['id'])
            
            # Limpar dados do usuário
            self.current_user = None
            
            # Limpar todas as abas
            while self.tab_widget.count() > 0:
                self.tab_widget.removeTab(0)
            
            # Limpar instâncias dos módulos
            self.module_instances.clear()
            
            # Desabilitar menus
            self.set_menu_enabled(False)
            self.status_bar.showMessage("Usuário deslogado")
            
            # Ocultar janela principal
            self.hide()
            
            # Mostrar tela de login
            self.show_login()
    
    def show_about(self):
        """Mostra informações sobre o sistema"""
        about_text = """
Mini ERP - Sistema de Gestão Empresarial

Versão: 1.0.0
Desenvolvido em Python com PySide6

Funcionalidades:
• Gerenciamento de Clientes
• Controle de Estoque
• Módulo Financeiro
• Dashboard com Indicadores
• Relatórios em Excel e PDF
• Sistema de Usuários e Permissões

Desenvolvido para pequenas e médias empresas.
        """
        
        QMessageBox.about(self, "Sobre o Mini ERP", about_text)
    
    def closeEvent(self, event):
        """Chamado quando a janela é fechada"""
        reply = QMessageBox.question(
            self, "Confirmar Saída",
            "Tem certeza que deseja fechar o sistema?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Registrar logout se usuário estiver logado
            if self.current_user:
                from modules.login.login_controller import LoginController
                controller = LoginController()
                controller.logout(self.current_user['id'])
            
            event.accept()
        else:
            event.ignore()

def main():
    """Função principal"""
    # Garantir que os diretórios existam
    ensure_directories()
    
    # Criar aplicação
    app = QApplication(sys.argv)
    app.setApplicationName("Mini ERP")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Mini ERP Solutions")
    
    # Configurar fonte padrão
    font = QFont()
    font.setFamily("Segoe UI")
    font.setPointSize(9)
    app.setFont(font)
    
    # Criar e mostrar janela principal
    window = MainWindow()
    window.show()
    
    # Executar aplicação
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
