"""
Interface do Módulo de Fornecedores
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QHeaderView, QMessageBox, QDialog, QFormLayout,
                               QDialogButtonBox, QGroupBox, QTextEdit, QComboBox,
                               QSplitter, QFrame, QTabWidget, QScrollArea)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from database.models import Supplier, Log
from utils.helpers import validate_cpf, validate_cnpj, validate_email, validate_phone
from utils.helpers import format_cpf, format_cnpj, format_phone
from config import get_theme_colors

class SuppliersWindow(QWidget):
    """Janela principal do módulo de fornecedores"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Gestão de Fornecedores")
        self.setMinimumSize(1000, 600)
        self.resize(1200, 800)
        
        self.setup_ui()
        self.load_suppliers()
    
    def setup_ui(self):
        """Cria a interface principal"""
        layout = QVBoxLayout()
        
        # Widget de abas
        self.tab_widget = QTabWidget()
        
        # Aba de fornecedores
        self.suppliers_tab = self.create_suppliers_tab()
        self.tab_widget.addTab(self.suppliers_tab, "Fornecedores")
        
        # Aba de relatórios
        self.reports_tab = self.create_reports_tab()
        self.tab_widget.addTab(self.reports_tab, "Relatórios")
        
        layout.addWidget(self.tab_widget)
        
        self.setLayout(layout)
        self.setup_theme()
    
    def on_table_item_clicked(self, item):
        """Método chamado quando um item da tabela é clicado"""
        pass  # Mantém a seleção normal
    
    def eventFilter(self, obj, event):
        """Filtro de eventos para detectar cliques em área vazia"""
        if obj == self.suppliers_table.viewport():
            if event.type() == event.Type.MouseButtonPress:
                # Verificar se o clique foi em uma área vazia
                item = self.suppliers_table.itemAt(event.pos())
                if item is None:
                    # Clique em área vazia - deselecionar
                    self.suppliers_table.clearSelection()
                    return True
        return super().eventFilter(obj, event)
    
    def create_suppliers_tab(self):
        """Cria a aba de fornecedores"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Barra de ferramentas
        toolbar_layout = QHBoxLayout()
        
        # Busca
        search_label = QLabel("Buscar:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Nome ou CPF/CNPJ")
        self.search_input.textChanged.connect(self.search_suppliers)
        
        # Filtros
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["Todos", "Por Cidade", "Por Estado"])
        self.filter_combo.currentTextChanged.connect(self.apply_filter)
        
        # Botões de ação
        self.add_supplier_button = QPushButton("Adicionar Fornecedor")
        self.edit_supplier_button = QPushButton("Editar Fornecedor")
        self.delete_supplier_button = QPushButton("Excluir Fornecedor")
        self.export_excel_button = QPushButton("Exportar Excel")
        self.export_pdf_button = QPushButton("Exportar PDF")
        
        # Conectar botões
        self.add_supplier_button.clicked.connect(self.add_supplier)
        self.edit_supplier_button.clicked.connect(self.edit_supplier)
        self.delete_supplier_button.clicked.connect(self.delete_supplier)
        self.export_excel_button.clicked.connect(self.export_excel)
        self.export_pdf_button.clicked.connect(self.export_pdf)
        
        # Layout da barra de ferramentas
        toolbar_layout.addWidget(search_label)
        toolbar_layout.addWidget(self.search_input)
        toolbar_layout.addWidget(self.filter_combo)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(self.add_supplier_button)
        toolbar_layout.addWidget(self.edit_supplier_button)
        toolbar_layout.addWidget(self.delete_supplier_button)
        toolbar_layout.addWidget(self.export_excel_button)
        toolbar_layout.addWidget(self.export_pdf_button)
        
        # Splitter para dividir tabela e detalhes
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Tabela de fornecedores
        self.suppliers_table = QTableWidget()
        self.suppliers_table.setColumnCount(7)
        self.suppliers_table.setHorizontalHeaderLabels([
            "ID", "Nome", "CPF/CNPJ", "Telefone", "E-mail", "Cidade", "Estado"
        ])
        
        # Configurar tabela
        self.suppliers_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.suppliers_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.suppliers_table.setAlternatingRowColors(True)
        self.suppliers_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.suppliers_table.setFocusPolicy(Qt.NoFocus)
        # Estilo será aplicado no setup_theme
        
        # Conectar evento de clique para deselecionar
        self.suppliers_table.itemClicked.connect(self.on_table_item_clicked)
        self.suppliers_table.viewport().installEventFilter(self)
        
        # Ajustar colunas com larguras adequadas
        header = self.suppliers_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Nome
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)  # CPF/CNPJ
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Telefone
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # E-mail
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)  # Cidade
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)  # Estado
        
        # Definir larguras mínimas para garantir visibilidade
        self.suppliers_table.setColumnWidth(0, 50)   # ID
        self.suppliers_table.setColumnWidth(2, 120)  # CPF/CNPJ
        self.suppliers_table.setColumnWidth(3, 120)  # Telefone
        self.suppliers_table.setColumnWidth(4, 200)  # E-mail
        self.suppliers_table.setColumnWidth(5, 150)  # Cidade
        self.suppliers_table.setColumnWidth(6, 80)   # Estado
        self.suppliers_table.itemSelectionChanged.connect(self.on_supplier_selected)
        
        # Painel de detalhes
        details_group = QGroupBox("Detalhes do Suppliere")
        details_layout = QVBoxLayout()
        
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        self.details_text.setMaximumHeight(200)
        
        details_layout.addWidget(self.details_text)
        details_group.setLayout(details_layout)
        
        # Adicionar scroll area para a tabela de fornecedores
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.suppliers_table)
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Adicionar ao splitter
        splitter.addWidget(scroll_area)
        splitter.addWidget(details_group)
        splitter.setSizes([800, 300])
        
        # Layout principal
        layout.addLayout(toolbar_layout)
        layout.addWidget(splitter)
        tab.setLayout(layout)
        
        return tab
    
    def create_reports_tab(self):
        """Cria a aba de relatórios"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Título
        title_label = QLabel("Relatórios de Supplieres")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Botões de relatório
        reports_layout = QHBoxLayout()
        
        self.report_suppliers_button = QPushButton("Lista de Supplieres")
        self.report_cities_button = QPushButton("Supplieres por Cidade")
        self.report_states_button = QPushButton("Supplieres por Estado")
        self.report_new_button = QPushButton("Novos Supplieres")
        
        # Conectar botões
        self.report_suppliers_button.clicked.connect(self.generate_suppliers_report)
        self.report_cities_button.clicked.connect(self.generate_cities_report)
        self.report_states_button.clicked.connect(self.generate_states_report)
        self.report_new_button.clicked.connect(self.generate_new_suppliers_report)
        
        reports_layout.addWidget(self.report_suppliers_button)
        reports_layout.addWidget(self.report_cities_button)
        reports_layout.addWidget(self.report_states_button)
        reports_layout.addWidget(self.report_new_button)
        
        # Área de exibição dos relatórios
        self.reports_area = QTextEdit()
        self.reports_area.setReadOnly(True)
        
        # Layout principal
        layout.addWidget(title_label)
        layout.addLayout(reports_layout)
        layout.addWidget(self.reports_area)
        tab.setLayout(layout)
        
        return tab
    
    def setup_theme(self):
        """Configura o tema da interface"""
        colors = get_theme_colors()
        
        style = f"""
        QWidget {{
            background-color: {colors['background']};
            color: {colors['text']};
            font-family: 'Segoe UI', sans-serif;
        }}
        
        QPushButton {{
            background-color: {colors['primary']};
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
            min-width: 100px;
        }}
        
        QPushButton:hover {{
            background-color: #1976D2;
            color: white;
        }}
        
        QPushButton:pressed {{
            background-color: #0D47A1;
            color: white;
        }}
        
        QPushButton:disabled {{
            background-color: #cccccc;
            color: #666666;
        }}
        
        QLineEdit {{
            background-color: white;
            border: 1px solid #ddd;
            padding: 8px;
            border-radius: 4px;
        }}
        
        QLineEdit:focus {{
            border: 2px solid {colors['primary']};
        }}
        
        QComboBox {{
            background-color: white;
            border: 1px solid #ddd;
            padding: 8px;
            border-radius: 4px;
            min-width: 120px;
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
        
        QTextEdit {{
            background-color: white;
            border: 1px solid #ddd;
            border-radius: 4px;
            padding: 8px;
        }}
        
        QGroupBox {{
            font-weight: bold;
            border: 2px solid #ddd;
            border-radius: 4px;
            margin-top: 8px;
            padding-top: 16px;
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 8px 0 8px;
        }}
        
        QTabWidget::pane {{
            border: 1px solid #ddd;
            border-radius: 4px;
        }}
        
        QTabBar::tab {{
            background-color: #f0f0f0;
            padding: 8px 16px;
            margin-right: 2px;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }}
        
        QTabBar::tab:selected {{
            background-color: white;
            border-bottom: 2px solid {colors['primary']};
        }}
        """
        
        self.setStyleSheet(style)
    
    def load_suppliers(self):
        """Carrega lista de fornecedors na tabela"""
        suppliers = Supplier.get_all()
        self.display_suppliers(suppliers)
    
    def display_suppliers(self, suppliers):
        """Exibe fornecedores na tabela"""
        self.suppliers_table.setRowCount(len(suppliers))
        
        for row, supplier in enumerate(suppliers):
            self.suppliers_table.setItem(row, 0, QTableWidgetItem(str(supplier['id'])))
            self.suppliers_table.setItem(row, 1, QTableWidgetItem(supplier['full_name']))
            self.suppliers_table.setItem(row, 2, QTableWidgetItem(supplier['document']))
            self.suppliers_table.setItem(row, 3, QTableWidgetItem(supplier['phone'] or ''))
            self.suppliers_table.setItem(row, 4, QTableWidgetItem(supplier['email'] or ''))
            self.suppliers_table.setItem(row, 5, QTableWidgetItem(supplier['city'] or 'Não informado'))
            self.suppliers_table.setItem(row, 6, QTableWidgetItem(supplier['state'] or 'Não informado'))
    
    def extract_city_from_address(self, address):
        """Extrai cidade do endereço"""
        if not address:
            return 'Não informado'
        
        # Lógica simples para extrair cidade (assumindo formato brasileiro)
        parts = address.split(',')
        if len(parts) >= 2:
            city_part = parts[-2].strip()
            # Remover estado se houver
            if ' - ' in city_part:
                city_part = city_part.split(' - ')[0]
            return city_part
        
        return 'Não informado'
    
    def search_suppliers(self):
        """Busca fornecedors conforme texto digitado"""
        search_text = self.search_input.text().lower()
        suppliers = Supplier.get_all()
        
        if search_text:
            filtered_suppliers = [
                supplier for supplier in suppliers 
                if search_text in supplier['full_name'].lower() or 
                   search_text in supplier['document'].lower()
            ]
        else:
            filtered_suppliers = suppliers
            
        self.display_suppliers(filtered_suppliers)
    
    def apply_filter(self, filter_type):
        """Aplica filtro aos fornecedors"""
        suppliers = Supplier.get_all()
        
        if filter_type == "Por Cidade":
            cities = {}
            for supplier in suppliers:
                city = self.extract_city_from_address(supplier['address'])
                if city not in cities:
                    cities[city] = []
                cities[city].append(supplier)
            
            # Mostrar fornecedors por cidade
            self.display_suppliers_by_city(cities)
        elif filter_type == "Por Estado":
            states = {}
            for supplier in suppliers:
                state = self.extract_state_from_address(supplier['address'])
                if state not in states:
                    states[state] = []
                states[state].append(supplier)
            
            # Mostrar fornecedors por estado
            self.display_suppliers_by_state(states)
        else:
            self.display_suppliers(suppliers)
    
    def extract_state_from_address(self, address):
        """Extrai estado do endereço"""
        if not address:
            return 'Não informado'
        
        # Lógica simples para extrair estado
        parts = address.split(',')
        if len(parts) >= 1:
            state_part = parts[-1].strip()
            if ' - ' in state_part:
                state_part = state_part.split(' - ')[1]
            return state_part
        
        return 'Não informado'
    
    def display_suppliers_by_city(self, cities):
        """Exibe fornecedors agrupados por cidade"""
        all_suppliers = []
        for city, city_suppliers in cities.items():
            all_suppliers.extend(city_suppliers)
        self.display_suppliers(all_suppliers)
    
    def display_suppliers_by_state(self, states):
        """Exibe fornecedors agrupados por estado"""
        all_suppliers = []
        for state, state_suppliers in states.items():
            all_suppliers.extend(state_suppliers)
        self.display_suppliers(all_suppliers)
    
    def on_supplier_selected(self):
        """Chamado quando um fornecedor é selecionado"""
        current_row = self.suppliers_table.currentRow()
        if current_row >= 0:
            supplier_id = int(self.suppliers_table.item(current_row, 0).text())
            suppliers = Supplier.get_all()
            supplier = next((c for c in suppliers if c['id'] == supplier_id), None)
            if supplier:
                self.display_supplier_details(supplier)
    
    def display_supplier_details(self, supplier):
        """Exibe detalhes do fornecedor no painel lateral"""
        details = f"""
        <h3>{supplier['full_name']}</h3>
        <p><b>ID:</b> {supplier['id']}</p>
        <p><b>CPF/CNPJ:</b> {supplier['document']}</p>
        <p><b>Telefone:</b> {supplier['phone'] or 'Não informado'}</p>
        <p><b>E-mail:</b> {supplier['email'] or 'Não informado'}</p>
        <p><b>Endereço:</b> {supplier['address'] or 'Não informado'}</p>
        <p><b>Cidade:</b> {supplier['city'] or 'Não informado'}</p>
        <p><b>Estado:</b> {supplier['state'] or 'Não informado'}</p>
        <p><b>Data de Cadastro:</b> {self.format_date(supplier['created_at'])}</p>
        """
        
        self.details_text.setHtml(details)
    
    def add_supplier(self):
        """Abre diálogo para adicionar fornecedor"""
        dialog = SupplierDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_suppliers()
            Log.create(self.current_user['id'], "Suppliere adicionado", "suppliers")
    
    def edit_supplier(self):
        """Abre diálogo para editar fornecedor"""
        current_row = self.suppliers_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um fornecedor para editar.")
            return
        
        supplier_id = int(self.suppliers_table.item(current_row, 0).text())
        suppliers = Supplier.get_all()
        supplier = next((c for c in suppliers if c['id'] == supplier_id), None)
        
        if supplier:
            dialog = SupplierDialog(self, supplier)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.load_suppliers()
                Log.create(self.current_user['id'], f"Suppliere {supplier['name']} editado", "suppliers")
    
    def delete_supplier(self):
        """Exclui fornecedor selecionado"""
        current_row = self.suppliers_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um fornecedor para excluir.")
            return
        
        supplier_id = int(self.suppliers_table.item(current_row, 0).text())
        supplier_name = self.suppliers_table.item(current_row, 1).text()
        
        reply = QMessageBox.question(
            self, "Confirmar Exclusão",
            f"Deseja realmente excluir o fornecedor '{supplier_name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if Supplier.delete(supplier_id):
                QMessageBox.information(self, "Sucesso", "Suppliere excluído com sucesso!")
                self.load_suppliers()
                Log.create(self.current_user['id'], f"Suppliere {supplier_name} excluído", "suppliers")
            else:
                QMessageBox.critical(self, "Erro", "Erro ao excluir fornecedor.")
    
    def export_excel(self):
        """Exporta fornecedors para Excel"""
        suppliers = Supplier.get_all()
        if not suppliers:
            QMessageBox.warning(self, "Aviso", "Nenhum fornecedor para exportar.")
            return
        
        from utils.excel_generator import ExcelGenerator
        generator = ExcelGenerator()
        
        try:
            filename = generator.generate_suppliers_report(suppliers)
            QMessageBox.information(self, "Sucesso", f"Relatório exportado para: {filename}")
            Log.create(self.current_user['id'], "Relatório de fornecedors exportado para Excel", "suppliers")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao exportar: {str(e)}")
    
    def export_pdf(self):
        """Exporta fornecedors para PDF"""
        suppliers = Supplier.get_all()
        if not suppliers:
            QMessageBox.warning(self, "Aviso", "Nenhum fornecedor para exportar.")
            return
        
        from utils.pdf_generator import PDFGenerator
        generator = PDFGenerator()
        
        try:
            filename = generator.generate_suppliers_report(suppliers)
            QMessageBox.information(self, "Sucesso", f"Relatório exportado para: {filename}")
            Log.create(self.current_user['id'], "Relatório de fornecedors exportado para PDF", "suppliers")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao exportar: {str(e)}")
    
    def format_date(self, date_str):
        """Formata data para exibição"""
        try:
            from datetime import datetime
            date_obj = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
            return date_obj.strftime('%d/%m/%Y %H:%M')
        except:
            return date_str
    
    def generate_suppliers_report(self):
        """Gera relatório de lista de fornecedors"""
        suppliers = Supplier.get_all()
        
        report_text = "RELATÓRIO DE CLIENTES\n"
        report_text += "=" * 50 + "\n\n"
        
        if not suppliers:
            report_text += "Nenhum fornecedor cadastrado.\n"
        else:
            for supplier in suppliers:
                report_text += f"ID: {supplier['id']}\n"
                report_text += f"Nome: {supplier['name']}\n"
                report_text += f"CPF/CNPJ: {supplier['cpf_cnpj']}\n"
                report_text += f"Telefone: {supplier['phone'] or 'N/A'}\n"
                report_text += f"E-mail: {supplier['email'] or 'N/A'}\n"
                report_text += f"Endereço: {supplier['address'] or 'N/A'}\n"
                report_text += f"Data Cadastro: {supplier['created_at']}\n"
                report_text += "-" * 30 + "\n"
        
        self.reports_area.setText(report_text)
    
    def generate_cities_report(self):
        """Gera relatório de fornecedors por cidade"""
        suppliers = Supplier.get_all()
        
        cities = {}
        for supplier in suppliers:
            city = supplier.get('city', 'Não informado')
            if city not in cities:
                cities[city] = []
            cities[city].append(supplier)
        
        report_text = "RELATÓRIO DE CLIENTES POR CIDADE\n"
        report_text += "=" * 50 + "\n\n"
        
        for city, city_suppliers in sorted(cities.items()):
            report_text += f"{city}: {len(city_suppliers)} fornecedor(s)\n"
            for supplier in city_suppliers:
                report_text += f"  - {supplier['name']} ({supplier['cpf_cnpj']})\n"
            report_text += "\n"
        
        self.reports_area.setText(report_text)
    
    def generate_states_report(self):
        """Gera relatório de fornecedors por estado"""
        suppliers = Supplier.get_all()
        
        states = {}
        for supplier in suppliers:
            state = supplier.get('state', 'Não informado')
            if state not in states:
                states[state] = []
            states[state].append(supplier)
        
        report_text = "RELATÓRIO DE CLIENTES POR ESTADO\n"
        report_text += "=" * 50 + "\n\n"
        
        for state, state_suppliers in sorted(states.items()):
            report_text += f"{state}: {len(state_suppliers)} fornecedor(s)\n"
            for supplier in state_suppliers:
                report_text += f"  - {supplier['name']} ({supplier['cpf_cnpj']})\n"
            report_text += "\n"
        
        self.reports_area.setText(report_text)
    
    def generate_new_suppliers_report(self):
        """Gera relatório de novos fornecedors"""
        from datetime import datetime, timedelta
        
        # Últimos 30 dias
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        suppliers = Supplier.get_all()
        new_suppliers = [
            supplier for supplier in suppliers 
            if datetime.strptime(supplier['created_at'], '%Y-%m-%d %H:%M:%S') >= thirty_days_ago
        ]
        
        report_text = "RELATÓRIO DE NOVOS CLIENTES (ÚLTIMOS 30 DIAS)\n"
        report_text += "=" * 50 + "\n\n"
        
        if not new_suppliers:
            report_text += "Nenhum fornecedor cadastrado nos últimos 30 dias.\n"
        else:
            report_text += f"Total de novos fornecedors: {len(new_suppliers)}\n\n"
            for supplier in new_suppliers:
                report_text += f"ID: {supplier['id']}\n"
                report_text += f"Nome: {supplier['name']}\n"
                report_text += f"CPF/CNPJ: {supplier['cpf_cnpj']}\n"
                report_text += f"Data Cadastro: {supplier['created_at']}\n"
                report_text += "-" * 30 + "\n"
        
        self.reports_area.setText(report_text)


class SupplierDialog(QDialog):
    """Diálogo para adicionar/editar fornecedor"""
    
    def __init__(self, parent, supplier=None):
        super().__init__(parent)
        self.supplier = supplier
        self.setWindowTitle("Adicionar Fornecedor" if not supplier else "Editar Fornecedor")
        self.setFixedSize(500, 400)
        
        self.setup_ui()
        if supplier:
            self.load_supplier_data()
    
    def setup_ui(self):
        """Cria a interface do diálogo"""
        layout = QFormLayout()
        
        # Campos do formulário
        self.name_input = QLineEdit()
        self.cpf_cnpj_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(80)
        self.city_input = QLineEdit()
        self.state_input = QLineEdit()
        
        # Conectar eventos
        self.cpf_cnpj_input.textChanged.connect(self.format_document)
        self.phone_input.textChanged.connect(self.format_phone)
        
        # Adicionar campos ao layout
        layout.addRow("Nome:", self.name_input)
        layout.addRow("CPF/CNPJ:", self.cpf_cnpj_input)
        layout.addRow("Telefone:", self.phone_input)
        layout.addRow("E-mail:", self.email_input)
        layout.addRow("Endereço:", self.address_input)
        layout.addRow("Cidade:", self.city_input)
        layout.addRow("Estado:", self.state_input)
        
        # Botões
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addRow(buttons)
        self.setLayout(layout)
    
    def load_supplier_data(self):
        """Carrega dados do fornecedor para edição"""
        self.name_input.setText(self.supplier['full_name'])
        self.cpf_cnpj_input.setText(self.supplier['document'])
        self.phone_input.setText(self.supplier['phone'] or '')
        self.email_input.setText(self.supplier['email'] or '')
        self.address_input.setPlainText(self.supplier['address'] or '')
        self.city_input.setText(self.supplier['city'] or '')
        self.state_input.setText(self.supplier['state'] or '')
    
    def format_document(self):
        """Formata CPF/CNPJ conforme digitado"""
        text = self.cpf_cnpj_input.text()
        # Remove caracteres não numéricos
        numbers = ''.join(filter(str.isdigit, text))
        
        if len(numbers) <= 11:
            # CPF
            formatted = format_cpf(numbers)
        else:
            # CNPJ
            formatted = format_cnpj(numbers)
        
        self.cpf_cnpj_input.setText(formatted)
    
    def format_phone(self):
        """Formata telefone conforme digitado"""
        text = self.phone_input.text()
        formatted = format_phone(text)
        self.phone_input.setText(formatted)
    
    def accept(self):
        """Valida e salva dados do fornecedor"""
        name = self.name_input.text().strip()
        cpf_cnpj = self.cpf_cnpj_input.text().strip()
        phone = self.phone_input.text().strip()
        email = self.email_input.text().strip()
        address = self.address_input.toPlainText().strip()
        city = self.city_input.text().strip()
        state = self.state_input.text().strip()
        
        # Validações
        if not name:
            QMessageBox.warning(self, "Erro", "Nome é obrigatório.")
            return
        
        if not cpf_cnpj:
            QMessageBox.warning(self, "Erro", "CPF/CNPJ é obrigatório.")
            return
        
        # Validar CPF/CNPJ
        numbers = ''.join(filter(str.isdigit, cpf_cnpj))
        if len(numbers) == 11:
            if not validate_cpf(numbers):
                QMessageBox.warning(self, "Erro de Validação", "CPF inválido.")
                return
        elif len(numbers) == 14:
            if not validate_cnpj(numbers):
                QMessageBox.warning(self, "Erro de Validação", "CNPJ inválido.")
                return
        else:
            QMessageBox.warning(self, "Erro de Validação", "CPF deve ter 11 dígitos ou CNPJ deve ter 14 dígitos.")
            return
        
        # Validar se documento é único
        from utils.helpers import validate_document_unique
        supplier_id = self.supplier['id'] if self.supplier else None
        if not validate_document_unique(numbers, 'suppliers', supplier_id):
            doc_type = "CPF" if len(numbers) == 11 else "CNPJ"
            QMessageBox.warning(self, "Erro de Validação", f"Este {doc_type} já está cadastrado no sistema.")
            return
        
        # Validar email se preenchido
        if email and not validate_email(email):
            QMessageBox.warning(self, "Erro", "E-mail inválido.")
            return
        
        # Validar telefone se preenchido
        if phone and not validate_phone(phone):
            QMessageBox.warning(self, "Erro", "Telefone inválido.")
            return
        
        try:
            if self.supplier:
                # Atualizar fornecedor existente
                self.update_supplier(name, cpf_cnpj, phone, email, address, city, state)
            else:
                # Criar novo fornecedor
                self.create_supplier(name, cpf_cnpj, phone, email, address, city, state)
            
            super().accept()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao salvar fornecedor: {str(e)}")
    
    def create_supplier(self, name, cpf_cnpj, phone, email, address, city, state):
        """Cria novo fornecedor"""
        # Remover formatação do CPF/CNPJ
        numbers = ''.join(filter(str.isdigit, cpf_cnpj))
        
        result = Supplier.create(
            name=name,
            cpf_cnpj=numbers,
            phone=phone or None,
            email=email or None,
            address=address or None,
            city=city or None,
            state=state or None
        )
        
        if not result:
            raise Exception("Erro ao criar fornecedor. Verifique se o CPF/CNPJ já existe.")
        
        return result
    
    def update_supplier(self, name, cpf_cnpj, phone, email, address, city, state):
        """Atualiza fornecedor existente"""
        # Remover formatação do CPF/CNPJ
        numbers = ''.join(filter(str.isdigit, cpf_cnpj))
        
        Supplier.update(
            self.supplier['id'],
            name=name,
            cpf_cnpj=numbers,
            phone=phone or None,
            email=email or None,
            address=address or None,
            city=city or None,
            state=state or None
        )
