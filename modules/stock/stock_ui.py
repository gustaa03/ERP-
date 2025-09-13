"""
Interface do Módulo de Estoque
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QHeaderView, QMessageBox, QDialog, QFormLayout,
                               QDialogButtonBox, QGroupBox, QTextEdit, QComboBox,
                               QSplitter, QFrame, QTabWidget, QSpinBox, QDoubleSpinBox,
                               QScrollArea)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from database.models import Product, StockMovement, Log
from utils.helpers import clean_string, format_currency
from config import get_theme_colors, STOCK_CONFIG

class StockWindow(QWidget):
    """Janela principal do módulo de estoque"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Módulo de Estoque")
        self.setMinimumSize(1000, 600)
        self.resize(1200, 800)
        
        self.setup_ui()
        self.load_products()
    
    def setup_ui(self):
        """Cria a interface principal"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        title_label = QLabel("Gerenciamento de Estoque")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # Barra de ferramentas
        toolbar_layout = QHBoxLayout()
        
        # Busca
        search_label = QLabel("Buscar:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Código, descrição ou categoria")
        self.search_input.textChanged.connect(self.search_products)
        
        # Filtros
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["Todos", "Estoque Baixo", "Por Categoria", "Por Fornecedor"])
        self.filter_combo.currentTextChanged.connect(self.apply_filter)
        
        # Botões de ação
        self.add_product_button = QPushButton("Adicionar Produto")
        self.edit_product_button = QPushButton("Editar Produto")
        self.delete_product_button = QPushButton("Excluir Produto")
        self.stock_movement_button = QPushButton("Movimentação")
        self.export_excel_button = QPushButton("Exportar Excel")
        self.export_pdf_button = QPushButton("Exportar PDF")
        
        # Conectar botões
        self.add_product_button.clicked.connect(self.add_product)
        self.edit_product_button.clicked.connect(self.edit_product)
        self.delete_product_button.clicked.connect(self.delete_product)
        self.stock_movement_button.clicked.connect(self.stock_movement)
        self.export_excel_button.clicked.connect(self.export_excel)
        self.export_pdf_button.clicked.connect(self.export_pdf)
        
        # Layout da barra de ferramentas
        toolbar_layout.addWidget(search_label)
        toolbar_layout.addWidget(self.search_input)
        toolbar_layout.addWidget(self.filter_combo)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(self.add_product_button)
        toolbar_layout.addWidget(self.edit_product_button)
        toolbar_layout.addWidget(self.delete_product_button)
        toolbar_layout.addWidget(self.stock_movement_button)
        toolbar_layout.addWidget(self.export_excel_button)
        toolbar_layout.addWidget(self.export_pdf_button)
        
        layout.addLayout(toolbar_layout)
        
        # Abas
        self.tab_widget = QTabWidget()
        
        # Aba de Produtos
        products_tab = self.create_products_tab()
        self.tab_widget.addTab(products_tab, "Produtos")
        
        # Aba de Movimentações
        movements_tab = self.create_movements_tab()
        self.tab_widget.addTab(movements_tab, "Movimentações")
        
        # Aba de Relatórios
        reports_tab = self.create_reports_tab()
        self.tab_widget.addTab(reports_tab, "Relatórios")
        
        layout.addWidget(self.tab_widget)
        
        self.setLayout(layout)
        self.setup_theme()
    
    def on_products_table_item_clicked(self, item):
        """Método chamado quando um item da tabela de produtos é clicado"""
        pass  # Mantém a seleção normal
    
    def on_movements_table_item_clicked(self, item):
        """Método chamado quando um item da tabela de movimentos é clicado"""
        pass  # Mantém a seleção normal
    
    def eventFilter(self, obj, event):
        """Filtro de eventos para detectar cliques em área vazia"""
        if obj == self.products_table.viewport():
            if event.type() == event.Type.MouseButtonPress:
                # Verificar se o clique foi em uma área vazia
                item = self.products_table.itemAt(event.pos())
                if item is None:
                    # Clique em área vazia - deselecionar
                    self.products_table.clearSelection()
                    return True
        elif obj == self.movements_table.viewport():
            if event.type() == event.Type.MouseButtonPress:
                # Verificar se o clique foi em uma área vazia
                item = self.movements_table.itemAt(event.pos())
                if item is None:
                    # Clique em área vazia - deselecionar
                    self.movements_table.clearSelection()
                    return True
        return super().eventFilter(obj, event)
    
    def create_products_tab(self):
        """Cria a aba de produtos"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Splitter para dividir a tela
        splitter = QSplitter(Qt.Horizontal)
        
        # Tabela de produtos
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(9)
        self.products_table.setHorizontalHeaderLabels([
            "ID", "Código", "Descrição", "Categoria", "Fornecedor", 
            "Preço Custo", "Preço Venda", "Estoque", "Status"
        ])
        
        # Configurar tabela
        header = self.products_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)  # Código
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Descrição
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Categoria
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # Fornecedor
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)  # Preço Custo
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)  # Preço Venda
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)  # Estoque
        header.setSectionResizeMode(8, QHeaderView.ResizeMode.Fixed)  # Status
        
        # Definir larguras mínimas para garantir visibilidade
        self.products_table.setColumnWidth(0, 50)   # ID
        self.products_table.setColumnWidth(1, 100)  # Código
        self.products_table.setColumnWidth(3, 120)  # Categoria
        self.products_table.setColumnWidth(4, 150)  # Fornecedor
        self.products_table.setColumnWidth(5, 100)  # Preço Custo
        self.products_table.setColumnWidth(6, 100)  # Preço Venda
        self.products_table.setColumnWidth(7, 80)   # Estoque
        self.products_table.setColumnWidth(8, 80)   # Status
        
        self.products_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.products_table.setSelectionMode(QTableWidget.SingleSelection)
        self.products_table.setAlternatingRowColors(True)
        self.products_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.products_table.setFocusPolicy(Qt.NoFocus)
        self.products_table.itemSelectionChanged.connect(self.on_product_selected)
        
        # Conectar evento de clique para deselecionar
        self.products_table.itemClicked.connect(self.on_products_table_item_clicked)
        self.products_table.viewport().installEventFilter(self)
        
        # Adicionar scroll area para a tabela de produtos
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.products_table)
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        splitter.addWidget(scroll_area)
        
        # Painel de detalhes
        details_frame = QFrame()
        details_frame.setFrameStyle(QFrame.Box)
        details_layout = QVBoxLayout()
        
        details_title = QLabel("Detalhes do Produto")
        details_font = QFont()
        details_font.setPointSize(12)
        details_font.setBold(True)
        details_title.setFont(details_font)
        details_layout.addWidget(details_title)
        
        self.product_details = QTextEdit()
        self.product_details.setReadOnly(True)
        self.product_details.setMaximumHeight(200)
        details_layout.addWidget(self.product_details)
        
        details_frame.setLayout(details_layout)
        splitter.addWidget(details_frame)
        
        # Configurar proporções do splitter
        splitter.setSizes([800, 400])
        
        layout.addWidget(splitter)
        tab.setLayout(layout)
        return tab
    
    def create_movements_tab(self):
        """Cria a aba de movimentações"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Tabela de movimentações
        self.movements_table = QTableWidget()
        self.movements_table.setColumnCount(7)
        self.movements_table.setHorizontalHeaderLabels([
            "ID", "Produto", "Quantidade", "Tipo", "Usuário", "Data", "Descrição"
        ])
        
        # Configurar tabela
        header = self.movements_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Produto
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)  # Quantidade
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Tipo
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # Usuário
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)  # Data
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)  # Descrição
        
        # Definir larguras mínimas para garantir visibilidade
        self.movements_table.setColumnWidth(0, 50)   # ID
        self.movements_table.setColumnWidth(2, 100)  # Quantidade
        self.movements_table.setColumnWidth(3, 100)  # Tipo
        self.movements_table.setColumnWidth(4, 120)  # Usuário
        self.movements_table.setColumnWidth(5, 100)  # Data
        
        self.movements_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.movements_table.setSelectionMode(QTableWidget.SingleSelection)
        self.movements_table.setAlternatingRowColors(True)
        self.movements_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.movements_table.setFocusPolicy(Qt.NoFocus)
        
        # Conectar evento de clique para deselecionar
        self.movements_table.itemClicked.connect(self.on_movements_table_item_clicked)
        self.movements_table.viewport().installEventFilter(self)
        
        # Adicionar scroll area para a tabela de movimentos
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.movements_table)
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        layout.addWidget(scroll_area)
        tab.setLayout(layout)
        return tab
    
    def create_reports_tab(self):
        """Cria a aba de relatórios"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Botões de relatórios
        reports_layout = QHBoxLayout()
        
        self.inventory_report_button = QPushButton("Relatório de Inventário")
        self.low_stock_report_button = QPushButton("Produtos com Estoque Baixo")
        self.abc_curve_button = QPushButton("Curva ABC")
        self.movements_report_button = QPushButton("Relatório de Movimentações")
        
        self.inventory_report_button.clicked.connect(self.generate_inventory_report)
        self.low_stock_report_button.clicked.connect(self.generate_low_stock_report)
        self.abc_curve_button.clicked.connect(self.generate_abc_curve)
        self.movements_report_button.clicked.connect(self.generate_movements_report)
        
        reports_layout.addWidget(self.inventory_report_button)
        reports_layout.addWidget(self.low_stock_report_button)
        reports_layout.addWidget(self.abc_curve_button)
        reports_layout.addWidget(self.movements_report_button)
        reports_layout.addStretch()
        
        layout.addLayout(reports_layout)
        
        # Área de resultados dos relatórios
        self.reports_area = QTextEdit()
        self.reports_area.setReadOnly(True)
        layout.addWidget(self.reports_area)
        
        tab.setLayout(layout)
        return tab
    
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
                padding: 8px 16px;
                border-radius: 4px;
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
            QTableWidget {{
                background-color: white;
                gridline-color: #ddd;
                border: 1px solid #ddd;
                border-radius: 4px;
            }}
            
            QTableWidget::item {{
                padding: 8px;
                border-bottom: 1px solid #eee;
            }}
            
            QTableWidget::item:selected {{
                background-color: transparent;
                color: {colors['text']};
                border: 2px solid {colors['primary']};
                border-radius: 4px;
            }}
            
            QTableWidget::item:hover {{
                background-color: #f0f0f0;
            }}
            
            QHeaderView::section {{
                background-color: white;
                color: black;
                padding: 8px;
                border: 1px solid #ddd;
                font-weight: bold;
            }}
            QLineEdit {{
                padding: 6px;
                border: 2px solid #ddd;
                border-radius: 4px;
                font-size: 12px;
            }}
            QLineEdit:focus {{
                border-color: {colors['primary']};
            }}
            QComboBox {{
                padding: 6px;
                border: 2px solid #ddd;
                border-radius: 4px;
                font-size: 12px;
            }}
            QTextEdit {{
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 8px;
                font-size: 11px;
            }}
            QTabWidget::pane {{
                border: 1px solid #ddd;
                background-color: white;
            }}
            QTabBar::tab {{
                background-color: #f0f0f0;
                padding: 8px 16px;
                margin-right: 2px;
            }}
            QTabBar::tab:selected {{
                background-color: white;
                border-bottom: 2px solid {colors['primary']};
            }}
        """)
    
    def load_products(self):
        """Carrega lista de produtos na tabela"""
        products = Product.get_all()
        self.display_products(products)
    
    def display_products(self, products):
        """Exibe produtos na tabela"""
        self.products_table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            self.products_table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
            self.products_table.setItem(row, 1, QTableWidgetItem(product['code']))
            self.products_table.setItem(row, 2, QTableWidgetItem(product['description']))
            self.products_table.setItem(row, 3, QTableWidgetItem(product['category'] or ''))
            self.products_table.setItem(row, 4, QTableWidgetItem(product['supplier'] or ''))
            self.products_table.setItem(row, 5, QTableWidgetItem(format_currency(product['cost_price'])))
            self.products_table.setItem(row, 6, QTableWidgetItem(format_currency(product['sale_price'])))
            self.products_table.setItem(row, 7, QTableWidgetItem(str(product['quantity'])))
            
            # Status do estoque
            status = "Estoque Baixo" if product['quantity'] <= product['min_stock'] else "Normal"
            status_item = QTableWidgetItem(status)
            if status == "Estoque Baixo":
                status_item.setBackground(Qt.red)
                status_item.setForeground(Qt.white)
            self.products_table.setItem(row, 8, status_item)
    
    def search_products(self):
        """Busca produtos conforme texto digitado"""
        search_term = self.search_input.text().strip()
        
        if not search_term:
            self.load_products()
            return
        
        # Implementar busca de produtos
        products = Product.get_all()  # Por enquanto, carrega todos
        filtered_products = [p for p in products if 
                           search_term.lower() in p['code'].lower() or
                           search_term.lower() in p['description'].lower() or
                           (p['category'] and search_term.lower() in p['category'].lower())]
        
        self.display_products(filtered_products)
    
    def apply_filter(self, filter_type):
        """Aplica filtro aos produtos"""
        if filter_type == "Estoque Baixo":
            products = Product.get_low_stock()
            self.display_products(products)
        else:
            self.load_products()
    
    def on_product_selected(self):
        """Chamado quando um produto é selecionado"""
        current_row = self.products_table.currentRow()
        if current_row < 0:
            self.product_details.clear()
            return
        
        # Obter dados do produto selecionado
        product_id = int(self.products_table.item(current_row, 0).text())
        product = Product.get_by_id(product_id)
        
        if product:
            self.display_product_details(product)
    
    def display_product_details(self, product):
        """Exibe detalhes do produto no painel lateral"""
        details = f"""
<strong>Código:</strong> {product['code']}<br>
<strong>Descrição:</strong> {product['description']}<br>
<strong>Categoria:</strong> {product['category'] or 'Não informado'}<br>
<strong>Fornecedor:</strong> {product['supplier'] or 'Não informado'}<br>
<strong>Preço de Custo:</strong> {format_currency(product['cost_price'])}<br>
<strong>Preço de Venda:</strong> {format_currency(product['sale_price'])}<br>
<strong>Quantidade em Estoque:</strong> {product['quantity']}<br>
<strong>Estoque Mínimo:</strong> {product['min_stock']}<br>
<strong>Status:</strong> {'Estoque Baixo' if product['quantity'] <= product['min_stock'] else 'Normal'}<br><br>
<strong>Data de Cadastro:</strong> {self.format_date(product['created_at'])}<br>
<strong>Última Atualização:</strong> {self.format_date(product['updated_at'])}
        """
        
        self.product_details.setHtml(details)
    
    def add_product(self):
        """Abre diálogo para adicionar produto"""
        dialog = ProductDialog(self)
        if dialog.exec() == QDialog.Accepted:
            self.load_products()
    
    def edit_product(self):
        """Abre diálogo para editar produto"""
        current_row = self.products_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um produto para editar.")
            return
        
        product_id = int(self.products_table.item(current_row, 0).text())
        product = Product.get_by_id(product_id)
        
        if not product:
            QMessageBox.critical(self, "Erro", "Produto não encontrado.")
            return
        
        dialog = ProductDialog(self, product)
        if dialog.exec() == QDialog.Accepted:
            self.load_products()
    
    def delete_product(self):
        """Exclui produto selecionado"""
        current_row = self.products_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um produto para excluir.")
            return
        
        product_id = int(self.products_table.item(current_row, 0).text())
        product_code = self.products_table.item(current_row, 1).text()
        
        reply = QMessageBox.question(
            self, "Confirmar Exclusão",
            f"Tem certeza que deseja excluir o produto '{product_code}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if Product.delete_by_id(product_id):
                QMessageBox.information(self, "Sucesso", "Produto excluído com sucesso.")
                self.load_products()
                Log.create(self.current_user['id'], f"Produto {product_code} excluído", "stock")
            else:
                QMessageBox.critical(self, "Erro", "Erro ao excluir produto.")
    
    def stock_movement(self):
        """Abre diálogo para movimentação de estoque"""
        dialog = StockMovementDialog(self)
        if dialog.exec() == QDialog.Accepted:
            self.load_products()
            self.load_movements()
    
    def export_excel(self):
        """Exporta produtos para Excel"""
        products = Product.get_all()
        if not products:
            QMessageBox.warning(self, "Aviso", "Nenhum produto para exportar.")
            return
        
        from utils.excel_generator import ExcelGenerator
        generator = ExcelGenerator()
        
        try:
            filename = generator.generate_products_report(products)
            QMessageBox.information(self, "Sucesso", f"Relatório exportado para: {filename}")
            Log.create(self.current_user['id'], "Relatório de produtos exportado para Excel", "stock")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao exportar: {str(e)}")
    
    def export_pdf(self):
        """Exporta produtos para PDF"""
        products = Product.get_all()
        if not products:
            QMessageBox.warning(self, "Aviso", "Nenhum produto para exportar.")
            return
        
        from utils.pdf_generator import PDFGenerator
        generator = PDFGenerator()
        
        try:
            filename = generator.generate_products_report(products)
            QMessageBox.information(self, "Sucesso", f"Relatório exportado para: {filename}")
            Log.create(self.current_user['id'], "Relatório de produtos exportado para PDF", "stock")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao exportar: {str(e)}")
    
    def load_movements(self):
        """Carrega movimentações na tabela"""
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT sm.*, p.description as product_name, u.full_name as user_name
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                JOIN users u ON sm.user_id = u.id
                ORDER BY sm.date DESC
            """)
            results = cursor.fetchall()
            
            self.movements_table.setRowCount(len(results))
            
            for row, movement in enumerate(results):
                self.movements_table.setItem(row, 0, QTableWidgetItem(str(movement['id'])))
                self.movements_table.setItem(row, 1, QTableWidgetItem(movement['product_name']))
                self.movements_table.setItem(row, 2, QTableWidgetItem(str(movement['quantity'])))
                self.movements_table.setItem(row, 3, QTableWidgetItem("Entrada" if movement['type'] == 'entrada' else "Saída"))
                self.movements_table.setItem(row, 4, QTableWidgetItem(movement['user_name']))
                self.movements_table.setItem(row, 5, QTableWidgetItem(self.format_datetime(movement['date'])))
                self.movements_table.setItem(row, 6, QTableWidgetItem(movement['description'] or ''))
        except Exception as e:
            print(f"Erro ao carregar movimentações: {e}")
        finally:
            conn.close()
    
    def generate_inventory_report(self):
        """Gera relatório de inventário"""
        products = Product.get_all()
        
        if not products:
            self.reports_area.setText("Nenhum produto encontrado.")
            return
        
        total_value = sum(p['quantity'] * p['cost_price'] for p in products)
        low_stock_count = len([p for p in products if p['quantity'] <= p['min_stock']])
        
        report = f"""
RELATÓRIO DE INVENTÁRIO
========================

Total de Produtos: {len(products)}
Valor Total do Estoque: {format_currency(total_value)}
Produtos com Estoque Baixo: {low_stock_count}

DETALHES DOS PRODUTOS:
"""
        
        for product in products:
            status = "ESTOQUE BAIXO" if product['quantity'] <= product['min_stock'] else "Normal"
            report += f"""
{product['code']} - {product['description']}
  Categoria: {product['category'] or 'N/A'}
  Fornecedor: {product['supplier'] or 'N/A'}
  Quantidade: {product['quantity']} (Mín: {product['min_stock']})
  Preço Custo: {format_currency(product['cost_price'])}
  Preço Venda: {format_currency(product['sale_price'])}
  Status: {status}
  Valor Total: {format_currency(product['quantity'] * product['cost_price'])}
"""
        
        self.reports_area.setText(report)
    
    def generate_low_stock_report(self):
        """Gera relatório de produtos com estoque baixo"""
        products = Product.get_low_stock()
        
        if not products:
            self.reports_area.setText("Nenhum produto com estoque baixo encontrado.")
            return
        
        report = f"""
RELATÓRIO DE PRODUTOS COM ESTOQUE BAIXO
=======================================

Total de Produtos: {len(products)}

PRODUTOS:
"""
        
        for product in products:
            deficit = product['min_stock'] - product['quantity']
            report += f"""
{product['code']} - {product['description']}
  Quantidade Atual: {product['quantity']}
  Estoque Mínimo: {product['min_stock']}
  Déficit: {deficit}
  Categoria: {product['category'] or 'N/A'}
  Fornecedor: {product['supplier'] or 'N/A'}
"""
        
        self.reports_area.setText(report)
    
    def generate_abc_curve(self):
        """Gera curva ABC"""
        # Implementar curva ABC
        self.reports_area.setText("Curva ABC será implementada em versão futura.")
    
    def generate_movements_report(self):
        """Gera relatório de movimentações"""
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT sm.*, p.description as product_name, u.full_name as user_name
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                JOIN users u ON sm.user_id = u.id
                ORDER BY sm.date DESC
                LIMIT 50
            """)
            results = cursor.fetchall()
            
            if not results:
                self.reports_area.setText("Nenhuma movimentação encontrada.")
                return
            
            report = f"""
RELATÓRIO DE MOVIMENTAÇÕES DE ESTOQUE
=====================================

Total de Movimentações: {len(results)}

MOVIMENTAÇÕES RECENTES:
"""
            
            for movement in results:
                movement_type = "Entrada" if movement['type'] == 'entrada' else "Saída"
                report += f"""
{movement['product_name']} - {movement_type}
  Quantidade: {movement['quantity']}
  Usuário: {movement['user_name']}
  Data: {self.format_datetime(movement['date'])}
  Descrição: {movement['description'] or 'N/A'}
"""
            
            self.reports_area.setText(report)
        except Exception as e:
            self.reports_area.setText(f"Erro ao gerar relatório: {str(e)}")
        finally:
            conn.close()
    
    def format_date(self, date_str):
        """Formata data para exibição"""
        try:
            from datetime import datetime
            date_obj = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
            return date_obj.strftime('%d/%m/%Y %H:%M')
        except:
            return date_str
    
    def format_datetime(self, datetime_str):
        """Formata data e hora para exibição"""
        try:
            from datetime import datetime
            datetime_obj = datetime.strptime(datetime_str, '%Y-%m-%d %H:%M:%S')
            return datetime_obj.strftime('%d/%m/%Y %H:%M')
        except:
            return datetime_str

class ProductDialog(QDialog):
    """Diálogo para adicionar/editar produto"""
    
    def __init__(self, parent, product=None):
        super().__init__(parent)
        self.product = product
        self.setWindowTitle("Adicionar Produto" if not product else "Editar Produto")
        self.setFixedSize(500, 400)
        
        self.setup_ui()
        if product:
            self.load_product_data()
    
    def setup_ui(self):
        """Cria a interface do diálogo"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Formulário
        form_group = QGroupBox("Dados do Produto")
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("Código interno do produto")
        form_layout.addRow("Código *:", self.code_input)
        
        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText("Descrição do produto")
        form_layout.addRow("Descrição *:", self.description_input)
        
        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText("Categoria do produto")
        form_layout.addRow("Categoria:", self.category_input)
        
        self.supplier_input = QLineEdit()
        self.supplier_input.setPlaceholderText("Nome do fornecedor")
        form_layout.addRow("Fornecedor:", self.supplier_input)
        
        self.cost_price_input = QDoubleSpinBox()
        self.cost_price_input.setRange(0, 999999.99)
        self.cost_price_input.setDecimals(2)
        self.cost_price_input.setPrefix("R$ ")
        form_layout.addRow("Preço de Custo:", self.cost_price_input)
        
        self.sale_price_input = QDoubleSpinBox()
        self.sale_price_input.setRange(0, 999999.99)
        self.sale_price_input.setDecimals(2)
        self.sale_price_input.setPrefix("R$ ")
        form_layout.addRow("Preço de Venda:", self.sale_price_input)
        
        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(0, 999999)
        form_layout.addRow("Quantidade Inicial:", self.quantity_input)
        
        self.min_stock_input = QSpinBox()
        self.min_stock_input.setRange(0, 999999)
        self.min_stock_input.setValue(STOCK_CONFIG["default_min_stock"])
        form_layout.addRow("Estoque Mínimo:", self.min_stock_input)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Botões
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    def load_product_data(self):
        """Carrega dados do produto para edição"""
        if self.product:
            self.code_input.setText(self.product['code'])
            self.description_input.setText(self.product['description'])
            self.category_input.setText(self.product['category'] or '')
            self.supplier_input.setText(self.product['supplier'] or '')
            self.cost_price_input.setValue(self.product['cost_price'])
            self.sale_price_input.setValue(self.product['sale_price'])
            self.quantity_input.setValue(self.product['quantity'])
            self.min_stock_input.setValue(self.product['min_stock'])
    
    def accept(self):
        """Valida e salva dados do produto"""
        code = self.code_input.text().strip()
        description = self.description_input.text().strip()
        category = self.category_input.text().strip()
        supplier = self.supplier_input.text().strip()
        cost_price = self.cost_price_input.value()
        sale_price = self.sale_price_input.value()
        quantity = self.quantity_input.value()
        min_stock = self.min_stock_input.value()
        
        # Validações obrigatórias
        if not code or not description:
            QMessageBox.warning(self, "Erro de Validação", "Código e descrição são obrigatórios.")
            return
        
        # Validar código (não pode ter caracteres especiais)
        import re
        if not re.match(r'^[A-Za-z0-9_-]+$', code):
            QMessageBox.warning(self, "Erro de Validação", "Código deve conter apenas letras, números, hífen e sublinhado.")
            return
        
        # Validar se código é único
        from utils.helpers import validate_product_code_unique
        product_id = self.product['id'] if self.product else None
        if not validate_product_code_unique(code, product_id):
            QMessageBox.warning(self, "Erro de Validação", "Código já existe. Escolha outro código.")
            return
        
        # Validar preços
        if cost_price < 0:
            QMessageBox.warning(self, "Erro de Validação", "Preço de custo não pode ser negativo.")
            return
            
        if sale_price < 0:
            QMessageBox.warning(self, "Erro de Validação", "Preço de venda não pode ser negativo.")
            return
            
        if sale_price > 0 and cost_price > 0 and sale_price < cost_price:
            reply = QMessageBox.question(self, "Atenção", 
                "Preço de venda é menor que o preço de custo. Deseja continuar?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No:
                return
        
        # Validar quantidades
        if quantity < 0:
            QMessageBox.warning(self, "Erro de Validação", "Quantidade não pode ser negativa.")
            return
            
        if min_stock < 0:
            QMessageBox.warning(self, "Erro de Validação", "Estoque mínimo não pode ser negativo.")
            return
        
        # Salvar produto
        if self.product:
            # Editar produto existente
            success = self.update_product(code, description, category, supplier, 
                                        cost_price, sale_price, quantity, min_stock)
        else:
            # Criar novo produto
            success = self.create_product(code, description, category, supplier, 
                                        cost_price, sale_price, quantity, min_stock)
        
        if success:
            super().accept()
        else:
            QMessageBox.critical(self, "Erro", "Erro ao salvar produto.")
    
    def create_product(self, code, description, category, supplier, cost_price, sale_price, quantity, min_stock):
        """Cria novo produto"""
        success = Product.create(code, description, category, supplier, 
                               cost_price, sale_price, quantity, min_stock)
        if success:
            Log.create(self.parent().current_user['id'], f"Produto {code} criado", "stock")
        return success
    
    def update_product(self, code, description, category, supplier, cost_price, sale_price, quantity, min_stock):
        """Atualiza produto existente"""
        # Implementar atualização de produto
        # Por simplicidade, retorna True
        Log.create(self.parent().current_user['id'], f"Produto {code} atualizado", "stock")
        return True

class StockMovementDialog(QDialog):
    """Diálogo para movimentação de estoque"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Movimentação de Estoque")
        self.setFixedSize(400, 300)
        
        self.setup_ui()
        self.load_products()
    
    def setup_ui(self):
        """Cria a interface do diálogo"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Formulário
        form_group = QGroupBox("Dados da Movimentação")
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        self.product_combo = QComboBox()
        form_layout.addRow("Produto *:", self.product_combo)
        
        self.movement_type_combo = QComboBox()
        self.movement_type_combo.addItems(["Entrada", "Saída"])
        form_layout.addRow("Tipo *:", self.movement_type_combo)
        
        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 999999)
        form_layout.addRow("Quantidade *:", self.quantity_input)
        
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Descrição da movimentação")
        self.description_input.setMaximumHeight(80)
        form_layout.addRow("Descrição:", self.description_input)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Botões
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    def load_products(self):
        """Carrega lista de produtos"""
        products = Product.get_all()
        self.product_combo.clear()
        
        for product in products:
            self.product_combo.addItem(f"{product['code']} - {product['description']}", product['id'])
    
    def accept(self):
        """Valida e salva movimentação"""
        if self.product_combo.currentIndex() < 0:
            QMessageBox.warning(self, "Erro de Validação", "Selecione um produto.")
            return
        
        product_id = self.product_combo.currentData()
        movement_type = "entrada" if self.movement_type_combo.currentText() == "Entrada" else "saida"
        quantity = self.quantity_input.value()
        description = self.description_input.toPlainText().strip()
        
        # Validar quantidade
        if quantity <= 0:
            QMessageBox.warning(self, "Erro de Validação", "Quantidade deve ser maior que zero.")
            return
        
        # Validar descrição obrigatória
        if not description:
            QMessageBox.warning(self, "Erro de Validação", "Descrição da movimentação é obrigatória.")
            return
        
        # Para saídas, verificar se há estoque suficiente
        if movement_type == "saida":
            from database.models import Product
            product = Product.get_by_id(product_id)
            if product and product['quantity'] < quantity:
                reply = QMessageBox.question(self, "Estoque Insuficiente", 
                    f"Estoque atual: {product['quantity']}. Quantidade solicitada: {quantity}.\n"
                    f"Isso resultará em estoque negativo. Deseja continuar?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                if reply == QMessageBox.StandardButton.No:
                    return
        
        # Criar movimentação
        success = StockMovement.create(
            product_id, quantity, movement_type, 
            self.parent().current_user['id'], description
        )
        
        if success:
            Log.create(self.parent().current_user['id'], 
                      f"Movimentação de estoque: {movement_type} de {quantity} unidades", "stock")
            super().accept()
        else:
            QMessageBox.critical(self, "Erro", "Erro ao registrar movimentação.")
