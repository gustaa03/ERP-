"""
Interface do Dashboard Principal
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QGridLayout, QFrame, QGroupBox,
                               QScrollArea, QSizePolicy)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont, QPixmap, QIcon
from database.models import Client, Product, Finance, Log
from utils.helpers import format_currency, format_date
from config import get_theme_colors

class DashboardWindow(QWidget):
    """Janela principal do dashboard"""
    
    # Sinais para comunicação com a janela principal
    open_clients = Signal()
    open_suppliers = Signal()
    open_stock = Signal()
    open_finance = Signal()
    open_contas_pagar = Signal()
    open_contas_receber = Signal()
    open_relatorios_financeiros = Signal()
    open_contabilidade = Signal()
    open_users = Signal()
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Mini ERP - Dashboard")
        
        self.setup_ui()
        self.load_dashboard_data()
        
        # Timer para atualizar dados automaticamente
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.load_dashboard_data)
        self.update_timer.start(30000)  # Atualiza a cada 30 segundos
    
    def setup_ui(self):
        """Cria a interface do dashboard"""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        title_label = QLabel("Dashboard - Mini ERP")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # Saudação
        greeting_label = QLabel(f"Bem-vindo, {self.current_user['full_name']}!")
        greeting_font = QFont()
        greeting_font.setPointSize(14)
        greeting_label.setFont(greeting_font)
        greeting_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(greeting_label)
        
        # Área de scroll para o conteúdo
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Widget de conteúdo
        content_widget = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setSpacing(20)
        
        # Cards de resumo
        summary_cards = self.create_summary_cards()
        content_layout.addLayout(summary_cards)
        
        # Atalhos para módulos
        module_shortcuts = self.create_module_shortcuts()
        content_layout.addLayout(module_shortcuts)
        
        # Gráficos e relatórios rápidos
        charts_section = self.create_charts_section()
        content_layout.addLayout(charts_section)
        
        # Atividade recente
        recent_activity = self.create_recent_activity()
        content_layout.addLayout(recent_activity)
        
        content_widget.setLayout(content_layout)
        scroll_area.setWidget(content_widget)
        layout.addWidget(scroll_area)
        
        self.setLayout(layout)
        self.setup_theme()
    
    def create_summary_cards(self):
        """Cria os cards de resumo"""
        layout = QGridLayout()
        layout.setSpacing(15)
        
        # Card de Clientes
        self.clients_card = self.create_summary_card(
            "Clientes", "0", "Total de clientes cadastrados", "clients"
        )
        layout.addWidget(self.clients_card, 0, 0)
        
        # Card de Produtos
        self.products_card = self.create_summary_card(
            "Produtos", "0", "Total de produtos em estoque", "stock"
        )
        layout.addWidget(self.products_card, 0, 1)
        
        # Card de Estoque Baixo
        self.low_stock_card = self.create_summary_card(
            "Estoque Baixo", "0", "Produtos com estoque baixo", "stock"
        )
        layout.addWidget(self.low_stock_card, 0, 2)
        
        # Card de Contas a Pagar
        self.payable_card = self.create_summary_card(
            "A Pagar", "R$ 0,00", "Total de contas a pagar no mês", "finance"
        )
        layout.addWidget(self.payable_card, 1, 0)
        
        # Card de Contas a Receber
        self.receivable_card = self.create_summary_card(
            "A Receber", "R$ 0,00", "Total de contas a receber no mês", "finance"
        )
        layout.addWidget(self.receivable_card, 1, 1)
        
        # Card de Saldo
        self.balance_card = self.create_summary_card(
            "Saldo", "R$ 0,00", "Saldo líquido do mês", "finance"
        )
        layout.addWidget(self.balance_card, 1, 2)
        
        return layout
    
    def create_summary_card(self, title, value, description, module):
        """Cria um card de resumo"""
        card = QFrame()
        card.setFrameStyle(QFrame.Box)
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 15px;
            }
            QFrame:hover {
                border-color: #2196F3;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(8)
        
        # Título
        title_label = QLabel(title)
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # Valor
        value_label = QLabel(value)
        value_font = QFont()
        value_font.setPointSize(18)
        value_font.setBold(True)
        value_label.setFont(value_font)
        value_label.setAlignment(Qt.AlignCenter)
        value_label.setStyleSheet("color: #2196F3;")
        layout.addWidget(value_label)
        
        # Descrição
        desc_label = QLabel(description)
        desc_font = QFont()
        desc_font.setPointSize(10)
        desc_label.setFont(desc_font)
        desc_label.setAlignment(Qt.AlignCenter)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("color: #666;")
        layout.addWidget(desc_label)
        
        card.setLayout(layout)
        
        # Conectar clique para abrir módulo
        card.mousePressEvent = lambda event: self.open_module(module)
        
        return card
    
    def create_module_shortcuts(self):
        """Cria os atalhos para os módulos"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Título da seção
        section_title = QLabel("Módulos do Sistema")
        section_font = QFont()
        section_font.setPointSize(16)
        section_font.setBold(True)
        section_title.setFont(section_font)
        layout.addWidget(section_title)
        
        # Grid de botões
        buttons_layout = QGridLayout()
        buttons_layout.setSpacing(15)
        
        # Botão de Clientes
        clients_btn = self.create_module_button("Clientes", "Gerencie o cadastro de clientes")
        clients_btn.clicked.connect(self.open_clients.emit)
        buttons_layout.addWidget(clients_btn, 0, 0)
        
        # Botão de Fornecedores
        suppliers_btn = self.create_module_button("Fornecedores", "Gerencie o cadastro de fornecedores")
        suppliers_btn.clicked.connect(self.open_suppliers.emit)
        buttons_layout.addWidget(suppliers_btn, 0, 1)
        
        # Botão de Estoque
        stock_btn = self.create_module_button("Estoque", "Controle de produtos e movimentações")
        stock_btn.clicked.connect(self.open_stock.emit)
        buttons_layout.addWidget(stock_btn, 0, 2)
        
        # Botão de Financeiro
        finance_btn = self.create_module_button("Financeiro", "Contas a pagar e receber")
        finance_btn.clicked.connect(self.open_finance.emit)
        buttons_layout.addWidget(finance_btn, 0, 3)
        
        # Botão de Contabilidade
        contabilidade_btn = self.create_module_button("Contabilidade", "Plano de contas e conciliação")
        contabilidade_btn.clicked.connect(self.open_contabilidade.emit)
        buttons_layout.addWidget(contabilidade_btn, 1, 0)
        
        # Botão de Usuários (apenas para admin)
        if self.current_user['role'] == 'admin':
            users_btn = self.create_module_button("Usuários", "Gerenciamento de usuários")
            users_btn.clicked.connect(self.open_users.emit)
            buttons_layout.addWidget(users_btn, 1, 1)
        
        layout.addLayout(buttons_layout)
        return layout
    
    def create_module_button(self, title, description):
        """Cria um botão de módulo"""
        button = QPushButton()
        button.setMinimumHeight(80)
        button.setStyleSheet("""
            QPushButton {
                background-color: white;
                border: 2px solid #ddd;
                border-radius: 8px;
                padding: 15px;
                text-align: left;
            }
            QPushButton:hover {
                border-color: #2196F3;
                background-color: #f8f9ff;
            }
            QPushButton:pressed {
                background-color: #e3f2fd;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(5)
        
        # Título
        title_label = QLabel(title)
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #2196F3;")
        layout.addWidget(title_label)
        
        # Descrição
        desc_label = QLabel(description)
        desc_font = QFont()
        desc_font.setPointSize(10)
        desc_label.setFont(desc_font)
        desc_label.setStyleSheet("color: #666;")
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)
        
        button.setLayout(layout)
        return button
    
    def create_charts_section(self):
        """Cria a seção de gráficos"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Título da seção
        section_title = QLabel("Relatórios Rápidos")
        section_font = QFont()
        section_font.setPointSize(16)
        section_font.setBold(True)
        section_title.setFont(section_font)
        layout.addWidget(section_title)
        
        # Grid de relatórios
        reports_layout = QGridLayout()
        reports_layout.setSpacing(15)
        
        # Relatório de Estoque Baixo
        low_stock_btn = QPushButton("Produtos com Estoque Baixo")
        low_stock_btn.clicked.connect(self.show_low_stock_report)
        reports_layout.addWidget(low_stock_btn, 0, 0)
        
        # Relatório de Contas Vencidas
        overdue_btn = QPushButton("Contas Vencidas")
        overdue_btn.clicked.connect(self.show_overdue_report)
        reports_layout.addWidget(overdue_btn, 0, 1)
        
        # Relatório de Movimentações Recentes
        movements_btn = QPushButton("Movimentações Recentes")
        movements_btn.clicked.connect(self.show_recent_movements)
        reports_layout.addWidget(movements_btn, 0, 2)
        
        layout.addLayout(reports_layout)
        return layout
    
    def create_recent_activity(self):
        """Cria a seção de atividade recente"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Título da seção
        section_title = QLabel("Atividade Recente")
        section_font = QFont()
        section_font.setPointSize(16)
        section_font.setBold(True)
        section_title.setFont(section_font)
        layout.addWidget(section_title)
        
        # Área de atividade
        self.activity_area = QLabel("Carregando atividade recente...")
        self.activity_area.setStyleSheet("""
            QLabel {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 15px;
                font-family: monospace;
                font-size: 11px;
            }
        """)
        self.activity_area.setWordWrap(True)
        self.activity_area.setAlignment(Qt.AlignTop)
        layout.addWidget(self.activity_area)
        
        return layout
    
    def setup_theme(self):
        """Configura o tema da interface"""
        colors = get_theme_colors()
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {colors['background']};
                color: {colors['text']};
            }}
            QPushButton {{
                background-color: {colors['primary']};
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #1976D2;
                color: white;
            }}
            QPushButton:pressed {{
                background-color: #0D47A1;
                color: white;
            }}
        """)
    
    def load_dashboard_data(self):
        """Carrega dados do dashboard"""
        try:
            # Carregar estatísticas
            self.load_summary_statistics()
            
            # Carregar atividade recente
            self.load_recent_activity()
        except Exception as e:
            print(f"Erro ao carregar dados do dashboard: {e}")
    
    def load_summary_statistics(self):
        """Carrega estatísticas de resumo usando consultas otimizadas"""
        try:
            import sys
            import os
            # Adicionar o diretório raiz ao path
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            if project_root not in sys.path:
                sys.path.insert(0, project_root)
            
            from utils.performance import get_dashboard_stats_cached
            
            # Buscar todas as estatísticas em uma única consulta otimizada
            stats = get_dashboard_stats_cached()
            
            # Atualizar cards com dados em cache
            self.update_card_value(self.clients_card, str(stats['total_clients']))
            self.update_card_value(self.products_card, str(stats['total_products']))
            self.update_card_value(self.low_stock_card, str(stats['low_stock_count']))
            self.update_card_value(self.payable_card, format_currency(stats['total_payable']))
            self.update_card_value(self.receivable_card, format_currency(stats['total_receivable']))
            
            # Saldo líquido
            balance = stats['total_receivable'] - stats['total_payable']
            self.update_card_value(self.balance_card, format_currency(balance))
            
        except Exception as e:
            print(f"Erro ao carregar estatísticas: {e}")
            # Fallback para método antigo em caso de erro
            self._load_summary_statistics_fallback()
    
    def update_card_value(self, card, value):
        """Atualiza o valor de um card"""
        layout = card.layout()
        if layout and layout.count() >= 2:
            value_label = layout.itemAt(1).widget()
            if isinstance(value_label, QLabel):
                value_label.setText(value)
    
    def load_recent_activity(self):
        """Carrega atividade recente usando consulta otimizada"""
        try:
            import sys
            import os
            # Adicionar o diretório raiz ao path
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            if project_root not in sys.path:
                sys.path.insert(0, project_root)
            
            from utils.performance import get_recent_activity_cached
            
            # Buscar atividade recente com cache
            results = get_recent_activity_cached(10)
            
            if results:
                activity_text = "ATIVIDADE RECENTE:\n\n"
                for log in results:
                    timestamp = log['timestamp']
                    user_name = log['user_name'] or 'Sistema'
                    action = log['action']
                    module = log['module']
                    
                    activity_text += f"[{timestamp}] {user_name} - {action} ({module})\n"
                
                self.activity_area.setText(activity_text)
            else:
                self.activity_area.setText("Nenhuma atividade recente encontrada.")
            
        except Exception as e:
            self.activity_area.setText(f"Erro ao carregar atividade: {str(e)}")
    
    def _load_summary_statistics_fallback(self):
        """Método fallback para carregar estatísticas (método antigo)"""
        try:
            # Total de clientes
            clients = Client.get_all()
            total_clients = len(clients)
            self.update_card_value(self.clients_card, str(total_clients))
            
            # Total de produtos
            products = Product.get_all()
            total_products = len(products)
            self.update_card_value(self.products_card, str(total_products))
            
            # Produtos com estoque baixo
            low_stock_products = Product.get_low_stock()
            low_stock_count = len(low_stock_products)
            self.update_card_value(self.low_stock_card, str(low_stock_count))
            
            # Contas financeiras do mês
            from database.db_connection import get_db
            conn = get_db()
            cursor = conn.cursor()
            
            # Contas a pagar do mês
            cursor.execute("""
                SELECT SUM(amount) FROM finance 
                WHERE type = 'pagar' AND strftime('%Y-%m', due_date) = strftime('%Y-%m', 'now')
            """)
            total_payable = cursor.fetchone()[0] or 0
            self.update_card_value(self.payable_card, format_currency(total_payable))
            
            # Contas a receber do mês
            cursor.execute("""
                SELECT SUM(amount) FROM finance 
                WHERE type = 'receber' AND strftime('%Y-%m', due_date) = strftime('%Y-%m', 'now')
            """)
            total_receivable = cursor.fetchone()[0] or 0
            self.update_card_value(self.receivable_card, format_currency(total_receivable))
            
            # Saldo líquido
            balance = total_receivable - total_payable
            self.update_card_value(self.balance_card, format_currency(balance))
            
            conn.close()
            
        except Exception as e:
            print(f"Erro no fallback de estatísticas: {e}")
    
    def open_module(self, module):
        """Abre um módulo específico"""
        if module == "clients":
            self.open_clients.emit()
        elif module == "stock":
            self.open_stock.emit()
        elif module == "finance":
            self.open_finance.emit()
        elif module == "contas_pagar":
            self.open_contas_pagar.emit()
        elif module == "contas_receber":
            self.open_contas_receber.emit()
        elif module == "relatorios_financeiros":
            self.open_relatorios_financeiros.emit()
        elif module == "contabilidade":
            self.open_contabilidade.emit()
        elif module == "users":
            self.open_users.emit()
    
    def show_low_stock_report(self):
        """Mostra relatório de produtos com estoque baixo"""
        try:
            products = Product.get_low_stock()
            
            if not products:
                self.activity_area.setText("Nenhum produto com estoque baixo encontrado.")
                return
            
            report = "PRODUTOS COM ESTOQUE BAIXO:\n\n"
            for product in products:
                deficit = product['min_stock'] - product['quantity']
                report += f"• {product['code']} - {product['description']}\n"
                report += f"  Quantidade: {product['quantity']} (Mín: {product['min_stock']})\n"
                report += f"  Déficit: {deficit} unidades\n\n"
            
            self.activity_area.setText(report)
        except Exception as e:
            self.activity_area.setText(f"Erro ao gerar relatório: {str(e)}")
    
    def show_overdue_report(self):
        """Mostra relatório de contas vencidas"""
        try:
            from database.db_connection import get_db
            from datetime import datetime, date
            
            conn = get_db()
            cursor = conn.cursor()
            
            # Buscar contas vencidas
            today = date.today().strftime('%Y-%m-%d')
            cursor.execute("""
                SELECT * FROM finance 
                WHERE due_date < ? AND status = 'pendente'
                ORDER BY due_date
            """, (today,))
            results = cursor.fetchall()
            
            if not results:
                self.activity_area.setText("Nenhuma conta vencida encontrada.")
                return
            
            report = "CONTAS VENCIDAS:\n\n"
            for finance in results:
                type_text = "A Pagar" if finance['type'] == 'pagar' else "A Receber"
                days_overdue = (date.today() - datetime.strptime(finance['due_date'], '%Y-%m-%d').date()).days
                
                report += f"• {finance['description']} - {type_text}\n"
                report += f"  Valor: {format_currency(finance['amount'])}\n"
                report += f"  Vencimento: {format_date(finance['due_date'])}\n"
                report += f"  Atraso: {days_overdue} dias\n\n"
            
            self.activity_area.setText(report)
            conn.close()
        except Exception as e:
            self.activity_area.setText(f"Erro ao gerar relatório: {str(e)}")
    
    def show_recent_movements(self):
        """Mostra movimentações recentes de estoque"""
        try:
            from database.db_connection import get_db
            
            conn = get_db()
            cursor = conn.cursor()
            
            # Buscar movimentações recentes
            cursor.execute("""
                SELECT sm.*, p.description as product_name, u.full_name as user_name
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                JOIN users u ON sm.user_id = u.id
                ORDER BY sm.date DESC
                LIMIT 10
            """)
            results = cursor.fetchall()
            
            if not results:
                self.activity_area.setText("Nenhuma movimentação encontrada.")
                return
            
            report = "MOVIMENTAÇÕES RECENTES DE ESTOQUE:\n\n"
            for movement in results:
                movement_type = "Entrada" if movement['type'] == 'entrada' else "Saída"
                report += f"• {movement['product_name']} - {movement_type}\n"
                report += f"  Quantidade: {movement['quantity']}\n"
                report += f"  Usuário: {movement['user_name']}\n"
                report += f"  Data: {movement['date']}\n"
                if movement['description']:
                    report += f"  Descrição: {movement['description']}\n"
                report += "\n"
            
            self.activity_area.setText(report)
            conn.close()
        except Exception as e:
            self.activity_area.setText(f"Erro ao gerar relatório: {str(e)}")
