"""
Interface do Módulo de Contas a Receber
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QHeaderView, QMessageBox, QDialog, QFormLayout,
                               QDialogButtonBox, QGroupBox, QTextEdit, QComboBox,
                               QSplitter, QFrame, QTabWidget, QDateEdit, QDoubleSpinBox,
                               QScrollArea)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QFont
from database.finance_models import ContaReceber
from database.contabilidade_models import Banco, PlanoContas
from database.models import Client, Log
from utils.helpers import format_currency, format_date

class ContasReceberWindow(QWidget):
    """Janela principal do módulo de Contas a Receber"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Contas a Receber - Mini ERP")
        self.setMinimumSize(1000, 600)
        self.resize(1200, 800)
        
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        """Cria a interface principal"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        title_label = QLabel("Contas a Receber")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # Abas
        self.tab_widget = QTabWidget()
        
        # Aba Contas a Receber
        self.contas_tab = self.create_contas_tab()
        self.tab_widget.addTab(self.contas_tab, "Contas a Receber")
        
        # Aba Relatórios
        self.relatorios_tab = self.create_relatorios_tab()
        self.tab_widget.addTab(self.relatorios_tab, "Relatórios")
        
        layout.addWidget(self.tab_widget, 1)  # Expansão
        self.setLayout(layout)
        self.setup_theme()
    
    def on_table_item_clicked(self, item):
        """Método chamado quando um item da tabela é clicado"""
        pass  # Mantém a seleção normal
    
    def eventFilter(self, obj, event):
        """Filtro de eventos para detectar cliques em área vazia"""
        if obj == self.contas_table.viewport():
            if event.type() == event.Type.MouseButtonPress:
                # Verificar se o clique foi em uma área vazia
                item = self.contas_table.itemAt(event.pos())
                if item is None:
                    # Clique em área vazia - deselecionar
                    self.contas_table.clearSelection()
                    return True
        return super().eventFilter(obj, event)
    
    def create_contas_tab(self):
        """Cria a aba de contas a receber"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Barra de ferramentas
        toolbar_layout = QHBoxLayout()
        
        # Busca
        search_label = QLabel("Buscar:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Descrição ou cliente")
        self.search_input.textChanged.connect(self.search_contas)
        
        # Filtros
        self.status_filter = QComboBox()
        self.status_filter.addItems(["Todos", "Em Aberto", "Recebido", "Cancelado"])
        self.status_filter.currentTextChanged.connect(self.filter_contas)
        
        # Botões de ação
        self.add_conta_button = QPushButton("Adicionar Conta")
        self.edit_conta_button = QPushButton("Editar Conta")
        self.delete_conta_button = QPushButton("Excluir Conta")
        
        # Conectar botões
        self.add_conta_button.clicked.connect(self.add_conta)
        self.edit_conta_button.clicked.connect(self.edit_conta)
        self.delete_conta_button.clicked.connect(self.delete_conta)
        
        # Layout da barra de ferramentas
        toolbar_layout.addWidget(search_label)
        toolbar_layout.addWidget(self.search_input)
        toolbar_layout.addWidget(self.status_filter)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(self.add_conta_button)
        toolbar_layout.addWidget(self.edit_conta_button)
        toolbar_layout.addWidget(self.delete_conta_button)
        
        layout.addLayout(toolbar_layout)
        
        # Tabela de contas
        self.contas_table = QTableWidget()
        self.contas_table.setColumnCount(8)
        self.contas_table.setHorizontalHeaderLabels([
            "ID", "Cliente", "Descrição", "Valor", "Vencimento", "Status", "Recebimento", "Documento"
        ])
        
        # Configurar tabela
        header = self.contas_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Cliente
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Descrição
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Valor
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # Vencimento
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)  # Status
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)  # Recebimento
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)  # Documento
        
        # Definir larguras mínimas para garantir visibilidade
        self.contas_table.setColumnWidth(0, 50)   # ID
        self.contas_table.setColumnWidth(3, 120)  # Valor
        self.contas_table.setColumnWidth(4, 100)  # Vencimento
        self.contas_table.setColumnWidth(5, 100)  # Status
        self.contas_table.setColumnWidth(6, 100)  # Recebimento
        self.contas_table.setColumnWidth(7, 120)  # Documento
        
        self.contas_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.contas_table.setSelectionMode(QTableWidget.SingleSelection)
        self.contas_table.setAlternatingRowColors(True)
        self.contas_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.contas_table.setFocusPolicy(Qt.NoFocus)
        
        # Conectar evento de clique para deselecionar
        self.contas_table.itemClicked.connect(self.on_table_item_clicked)
        self.contas_table.viewport().installEventFilter(self)
        
        # Adicionar scroll area para a tabela de contas
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.contas_table)
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        layout.addWidget(scroll_area)
        
        tab.setLayout(layout)
        return tab
    
    def create_relatorios_tab(self):
        """Cria a aba de relatórios"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Título da aba
        title_label = QLabel("Relatórios de Contas a Receber")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # Botões de relatórios
        reports_layout = QHBoxLayout()
        
        self.report_pendentes_button = QPushButton("Contas Pendentes")
        self.report_vencidas_button = QPushButton("Contas Vencidas")
        self.report_recebidas_button = QPushButton("Contas Recebidas")
        self.report_clientes_button = QPushButton("Por Cliente")
        
        self.report_pendentes_button.clicked.connect(self.generate_pendentes_report)
        self.report_vencidas_button.clicked.connect(self.generate_vencidas_report)
        self.report_recebidas_button.clicked.connect(self.generate_recebidas_report)
        self.report_clientes_button.clicked.connect(self.generate_clientes_report)
        
        reports_layout.addWidget(self.report_pendentes_button)
        reports_layout.addWidget(self.report_vencidas_button)
        reports_layout.addWidget(self.report_recebidas_button)
        reports_layout.addWidget(self.report_clientes_button)
        reports_layout.addStretch()
        
        layout.addLayout(reports_layout)
        
        # Área de relatórios
        self.reports_area = QTextEdit()
        self.reports_area.setReadOnly(True)
        self.reports_area.setPlaceholderText("Selecione um relatório para visualizar...")
        layout.addWidget(self.reports_area)
        
        tab.setLayout(layout)
        return tab
    
    def setup_theme(self):
        """Configura o tema da interface"""
        from config import get_theme_colors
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
        """)
    
    def load_data(self):
        """Carrega dados iniciais"""
        self.load_contas()
    
    def load_contas(self):
        """Carrega contas a receber"""
        contas = ContaReceber.get_all()
        
        self.contas_table.setRowCount(len(contas))
        for row, conta in enumerate(contas):
            self.contas_table.setItem(row, 0, QTableWidgetItem(str(conta['id'])))
            self.contas_table.setItem(row, 1, QTableWidgetItem(conta.get('cliente_nome', '') or ""))
            self.contas_table.setItem(row, 2, QTableWidgetItem(conta['descricao']))
            self.contas_table.setItem(row, 3, QTableWidgetItem(format_currency(conta['valor_original'])))
            self.contas_table.setItem(row, 4, QTableWidgetItem(format_date(conta['data_vencimento'])))
            self.contas_table.setItem(row, 5, QTableWidgetItem(conta['situacao']))
            self.contas_table.setItem(row, 6, QTableWidgetItem(format_date(conta.get('data_recebimento', '')) if conta.get('data_recebimento', '') else ""))
            self.contas_table.setItem(row, 7, QTableWidgetItem(conta.get('numero_nf', '') or ""))
    
    def search_contas(self):
        """Busca contas por texto"""
        # Implementar busca
        pass
    
    def filter_contas(self):
        """Filtra contas por status"""
        status = self.status_filter.currentText()
        if status == "Todos":
            contas = ContaReceber.get_all()
        else:
            status_map = {"Em Aberto": "em_aberto", "Recebido": "recebido", "Cancelado": "cancelado"}
            contas = ContaReceber.get_all(status_map.get(status, "em_aberto"))
        
        self.contas_table.setRowCount(len(contas))
        for row, conta in enumerate(contas):
            self.contas_table.setItem(row, 0, QTableWidgetItem(str(conta['id'])))
            self.contas_table.setItem(row, 1, QTableWidgetItem(conta.get('cliente_nome', '') or ""))
            self.contas_table.setItem(row, 2, QTableWidgetItem(conta['descricao']))
            self.contas_table.setItem(row, 3, QTableWidgetItem(format_currency(conta['valor_original'])))
            self.contas_table.setItem(row, 4, QTableWidgetItem(format_date(conta['data_vencimento'])))
            self.contas_table.setItem(row, 5, QTableWidgetItem(conta['situacao']))
            self.contas_table.setItem(row, 6, QTableWidgetItem(format_date(conta.get('data_recebimento', '')) if conta.get('data_recebimento', '') else ""))
            self.contas_table.setItem(row, 7, QTableWidgetItem(conta.get('numero_nf', '') or ""))
    
    def add_conta(self):
        """Adiciona nova conta a receber"""
        dialog = ContaReceberDialog()
        if dialog.exec() == QDialog.Accepted:
            self.load_contas()
    
    def edit_conta(self):
        """Edita conta selecionada"""
        current_row = self.contas_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione uma conta para editar.")
            return
        
        conta_id = int(self.contas_table.item(current_row, 0).text())
        
        # Verificar se a conta foi baixada
        from database.finance_models import BaixaTitulo
        baixas = BaixaTitulo.get_by_titulo(conta_id, 'receber')
        if baixas:
            QMessageBox.warning(
                self, "Conta Baixada", 
                "Esta conta já foi baixada no banco.\n\n"
                "Para editar, cancele a baixa primeiro no módulo 'Baixa de Títulos'."
            )
            return
        
        # Buscar dados da conta
        contas = ContaReceber.get_all()
        conta = next((c for c in contas if c['id'] == conta_id), None)
        
        if conta:
            dialog = ContaReceberDialog(self, conta)
            if dialog.exec() == QDialog.Accepted:
                self.load_contas()
                QMessageBox.information(self, "Sucesso", "Conta editada com sucesso!")
    
    def delete_conta(self):
        """Exclui conta selecionada"""
        current_row = self.contas_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione uma conta para excluir.")
            return
        
        conta_id = int(self.contas_table.item(current_row, 0).text())
        conta_descricao = self.contas_table.item(current_row, 2).text()
        
        # Verificar se a conta foi baixada
        from database.finance_models import BaixaTitulo
        baixas = BaixaTitulo.get_by_titulo(conta_id, 'receber')
        if baixas:
            QMessageBox.warning(
                self, "Conta Baixada", 
                "Esta conta já foi baixada no banco.\n\n"
                "Para excluir, cancele a baixa primeiro no módulo 'Baixa de Títulos'."
            )
            return
        
        # Confirmar exclusão
        reply = QMessageBox.question(
            self, "Confirmar Exclusão",
            f"Deseja realmente excluir a conta '{conta_descricao}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if ContaReceber.delete(conta_id):
                QMessageBox.information(self, "Sucesso", "Conta excluída com sucesso!")
                self.load_contas()
            else:
                QMessageBox.critical(self, "Erro", "Erro ao excluir a conta.")
    
    def generate_pendentes_report(self):
        """Gera relatório de contas pendentes"""
        contas = ContaReceber.get_all("em_aberto")
        
        report_text = "RELATÓRIO DE CONTAS A RECEBER PENDENTES\n"
        report_text += "=" * 50 + "\n\n"
        
        if not contas:
            report_text += "Nenhuma conta pendente encontrada.\n"
        else:
            total = sum(conta['valor_original'] for conta in contas)
            report_text += f"Total de contas pendentes: {len(contas)}\n"
            report_text += f"Valor total: {format_currency(total)}\n\n"
            
            for conta in contas:
                report_text += f"ID: {conta['id']}\n"
                report_text += f"Cliente: {conta.get('cliente_nome', '') or 'N/A'}\n"
                report_text += f"Descrição: {conta['descricao']}\n"
                report_text += f"Valor: {format_currency(conta['valor_original'])}\n"
                report_text += f"Vencimento: {format_date(conta['data_vencimento'])}\n"
                report_text += "-" * 30 + "\n"
        
        self.reports_area.setText(report_text)
    
    def generate_vencidas_report(self):
        """Gera relatório de contas vencidas"""
        from datetime import datetime, date
        
        contas = ContaReceber.get_all("em_aberto")
        hoje = date.today()
        vencidas = [conta for conta in contas if datetime.strptime(conta['data_vencimento'], '%Y-%m-%d').date() < hoje]
        
        report_text = "RELATÓRIO DE CONTAS VENCIDAS\n"
        report_text += "=" * 50 + "\n\n"
        
        if not vencidas:
            report_text += "Nenhuma conta vencida encontrada.\n"
        else:
            total = sum(conta['valor_original'] for conta in vencidas)
            report_text += f"Total de contas vencidas: {len(vencidas)}\n"
            report_text += f"Valor total: {format_currency(total)}\n\n"
            
            for conta in vencidas:
                report_text += f"ID: {conta['id']}\n"
                report_text += f"Cliente: {conta.get('cliente_nome', '') or 'N/A'}\n"
                report_text += f"Descrição: {conta['descricao']}\n"
                report_text += f"Valor: {format_currency(conta['valor_original'])}\n"
                report_text += f"Vencimento: {format_date(conta['data_vencimento'])}\n"
                report_text += "-" * 30 + "\n"
        
        self.reports_area.setText(report_text)
    
    def generate_recebidas_report(self):
        """Gera relatório de contas recebidas"""
        contas = ContaReceber.get_all("recebido")
        
        report_text = "RELATÓRIO DE CONTAS RECEBIDAS\n"
        report_text += "=" * 50 + "\n\n"
        
        if not contas:
            report_text += "Nenhuma conta recebida encontrada.\n"
        else:
            total = sum(conta['valor_original'] for conta in contas)
            report_text += f"Total de contas recebidas: {len(contas)}\n"
            report_text += f"Valor total: {format_currency(total)}\n\n"
            
            for conta in contas:
                report_text += f"ID: {conta['id']}\n"
                report_text += f"Cliente: {conta.get('cliente_nome', '') or 'N/A'}\n"
                report_text += f"Descrição: {conta['descricao']}\n"
                report_text += f"Valor: {format_currency(conta['valor_original'])}\n"
                report_text += f"Recebimento: {format_date(conta.get('data_recebimento', ''))}\n"
                report_text += "-" * 30 + "\n"
        
        self.reports_area.setText(report_text)
    
    def generate_clientes_report(self):
        """Gera relatório por cliente"""
        clientes = Client.get_all()
        
        report_text = "RELATÓRIO POR CLIENTE\n"
        report_text += "=" * 50 + "\n\n"
        
        for cliente in clientes:
            contas = ContaReceber.get_all()
            contas_cliente = [c for c in contas if c['cliente_id'] == cliente['id']]
            
            if contas_cliente:
                total = sum(conta['valor_original'] for conta in contas_cliente)
                pendentes = [c for c in contas_cliente if c['situacao'] == 'em_aberto']
                recebidas = [c for c in contas_cliente if c['situacao'] == 'recebido']
                
                report_text += f"Cliente: {cliente['name']}\n"
                report_text += f"CPF/CNPJ: {cliente['cpf_cnpj']}\n"
                report_text += f"Total de contas: {len(contas_cliente)}\n"
                report_text += f"Contas pendentes: {len(pendentes)}\n"
                report_text += f"Contas recebidas: {len(recebidas)}\n"
                report_text += f"Valor total: {format_currency(total)}\n"
                report_text += "-" * 30 + "\n"
        
        self.reports_area.setText(report_text)

class ContaReceberDialog(QDialog):
    """Dialog para adicionar/editar conta a receber"""
    
    def __init__(self, parent=None, conta=None):
        super().__init__(parent)
        self.conta = conta
        self.setWindowTitle("Editar Conta a Receber" if conta else "Nova Conta a Receber")
        self.setFixedSize(500, 400)
        
        self.setup_ui()
        if conta:
            self.load_conta_data()
    
    def setup_ui(self):
        """Cria a interface do dialog"""
        layout = QVBoxLayout()
        
        # Formulário
        form_layout = QFormLayout()
        
        # Cliente
        self.cliente_combo = QComboBox()
        clientes = Client.get_all()
        for cliente in clientes:
            self.cliente_combo.addItem(cliente['full_name'], cliente['id'])
        
        # Descrição
        self.descricao_edit = QLineEdit()
        
        # Número da NF
        self.numero_nf_edit = QLineEdit()
        
        # Data de emissão
        self.data_emissao_edit = QDateEdit()
        self.data_emissao_edit.setDate(QDate.currentDate())
        
        # Data de vencimento
        self.vencimento_edit = QDateEdit()
        self.vencimento_edit.setDate(QDate.currentDate().addDays(30))
        
        # Valor original
        self.valor_original_edit = QDoubleSpinBox()
        self.valor_original_edit.setRange(0, 999999.99)
        self.valor_original_edit.setDecimals(2)
        
        # Desconto/Abatimento
        self.desconto_abatimento_edit = QDoubleSpinBox()
        self.desconto_abatimento_edit.setRange(0, 999999.99)
        self.desconto_abatimento_edit.setDecimals(2)
        
        # Situação (sempre inicia como pendente)
        self.situacao_combo = QComboBox()
        self.situacao_combo.addItems(["pendente", "recebido", "cancelado"])
        self.situacao_combo.setCurrentText("pendente")
        self.situacao_combo.setEnabled(False)  # Não permite alterar na criação
        
        # Forma de recebimento
        self.forma_recebimento_combo = QComboBox()
        self.forma_recebimento_combo.addItems(["Dinheiro", "PIX", "Transferência", "Boleto", "Cartão"])
        
        # Observações
        self.observacoes_edit = QTextEdit()
        self.observacoes_edit.setMaximumHeight(80)
        
        form_layout.addRow("Cliente:", self.cliente_combo)
        form_layout.addRow("Descrição:", self.descricao_edit)
        form_layout.addRow("Número da NF:", self.numero_nf_edit)
        form_layout.addRow("Data de Emissão:", self.data_emissao_edit)
        form_layout.addRow("Data de Vencimento:", self.vencimento_edit)
        form_layout.addRow("Valor Original:", self.valor_original_edit)
        form_layout.addRow("Desconto/Abatimento:", self.desconto_abatimento_edit)
        form_layout.addRow("Situação:", self.situacao_combo)
        form_layout.addRow("Observações:", self.observacoes_edit)
        
        layout.addLayout(form_layout)
        
        # Botões
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def load_conta_data(self):
        """Carrega dados da conta para edição"""
        if not self.conta:
            return
        
        # Cliente
        for i in range(self.cliente_combo.count()):
            if self.cliente_combo.itemData(i) == self.conta['cliente_id']:
                self.cliente_combo.setCurrentIndex(i)
                break
        
        # Descrição
        self.descricao_edit.setText(self.conta['descricao'])
        
        # Número da NF
        self.numero_nf_edit.setText(self.conta.get('numero_nf', ''))
        
        # Data de emissão
        if self.conta.get('data_emissao'):
            data_emissao = QDate.fromString(self.conta['data_emissao'], "yyyy-MM-dd")
            self.data_emissao_edit.setDate(data_emissao)
        
        # Data de vencimento
        if self.conta.get('data_vencimento'):
            data_vencimento = QDate.fromString(self.conta['data_vencimento'], "yyyy-MM-dd")
            self.vencimento_edit.setDate(data_vencimento)
        
        # Valor original
        self.valor_original_edit.setValue(self.conta.get('valor_original', 0))
        
        # Juros/Multa
        self.juros_multa_edit.setValue(self.conta.get('juros_multa', 0))
        
        # Situação
        situacao = self.conta.get('situacao', 'em_aberto')
        if situacao == 'em_aberto':
            self.situacao_combo.setCurrentText("Em Aberto")
        elif situacao == 'recebido':
            self.situacao_combo.setCurrentText("Recebido")
        elif situacao == 'cancelado':
            self.situacao_combo.setCurrentText("Cancelado")
        
        # Observações
        self.observacoes_edit.setPlainText(self.conta.get('observacoes', ''))
    
    def accept(self):
        """Salva a conta a receber"""
        cliente_id = self.cliente_combo.currentData()
        descricao = self.descricao_edit.text().strip()
        numero_nf = self.numero_nf_edit.text().strip()
        data_emissao = self.data_emissao_edit.date()
        data_vencimento = self.vencimento_edit.date()
        valor_original = self.valor_original_edit.value()
        desconto_abatimento = self.desconto_abatimento_edit.value()
        situacao = self.situacao_combo.currentText()
        observacoes = self.observacoes_edit.toPlainText().strip()
        
        # Validações obrigatórias
        if not cliente_id:
            QMessageBox.warning(self, "Erro de Validação", "Selecione um cliente.")
            return
        
        if not descricao:
            QMessageBox.warning(self, "Erro de Validação", "Digite a descrição.")
            return
        
        if not numero_nf:
            QMessageBox.warning(self, "Erro de Validação", "Digite o número da NF.")
            return
        
        # Validações de valores
        if valor_original <= 0:
            QMessageBox.warning(self, "Erro de Validação", "Valor original deve ser maior que zero.")
            return
            
        if desconto_abatimento < 0:
            QMessageBox.warning(self, "Erro de Validação", "Desconto/Abatimento não pode ser negativo.")
            return
            
        if desconto_abatimento >= valor_original:
            QMessageBox.warning(self, "Erro de Validação", "Desconto/Abatimento não pode ser maior ou igual ao valor original.")
            return
        
        # Validações de datas
        from PySide6.QtCore import QDate
        hoje = QDate.currentDate()
        
        if data_emissao > hoje:
            QMessageBox.warning(self, "Erro de Validação", "Data de emissão não pode ser futura.")
            return
            
        if data_vencimento < data_emissao:
            QMessageBox.warning(self, "Erro de Validação", "Data de vencimento não pode ser anterior à data de emissão.")
            return
        
        # Converter datas para string
        data_emissao_str = data_emissao.toString("yyyy-MM-dd")
        data_vencimento_str = data_vencimento.toString("yyyy-MM-dd")
        
        try:
            if self.conta:
                # Editar conta existente
                if ContaReceber.update(self.conta['id'], 
                                     cliente_id=cliente_id, 
                                     descricao=descricao, 
                                     numero_nf=numero_nf, 
                                     data_emissao=data_emissao_str, 
                                     data_vencimento=data_vencimento_str, 
                                     valor_original=valor_original, 
                                     desconto_abatimento=desconto_abatimento, 
                                     situacao=situacao, 
                                     banco_id=None, 
                                     observacoes=observacoes):
                    QMessageBox.information(self, "Sucesso", "Conta a receber editada com sucesso!")
                    super().accept()
                else:
                    QMessageBox.critical(self, "Erro", "Erro ao editar conta a receber.")
            else:
                # Criar nova conta
                if ContaReceber.create(cliente_id, descricao, numero_nf, data_emissao_str,
                                     data_vencimento_str, valor_original, desconto_abatimento, situacao,
                                     None, observacoes):
                    QMessageBox.information(self, "Sucesso", "Conta a receber criada com sucesso!")
                    super().accept()
                else:
                    QMessageBox.critical(self, "Erro", "Erro ao criar conta a receber.")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao salvar conta a receber: {str(e)}")

class RecebimentoDialog(QDialog):
    """Dialog para registrar recebimento"""
    
    def __init__(self, conta_id, parent=None):
        super().__init__(parent)
        self.conta_id = conta_id
        self.setWindowTitle("Registrar Recebimento")
        self.setFixedSize(400, 300)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Cria a interface do dialog"""
        layout = QVBoxLayout()
        
        # Formulário
        form_layout = QFormLayout()
        
        # Data de recebimento
        self.data_recebimento_edit = QDateEdit()
        self.data_recebimento_edit.setDate(QDate.currentDate())
        
        # Forma de recebimento
        self.forma_recebimento_combo = QComboBox()
        self.forma_recebimento_combo.addItems(["Dinheiro", "PIX", "Transferência", "Boleto", "Cartão"])
        
        # Banco
        self.banco_combo = QComboBox()
        bancos = Banco.get_all()
        self.banco_combo.addItem("Selecione um banco", None)
        for banco in bancos:
            self.banco_combo.addItem(banco['nome'], banco['id'])
        
        form_layout.addRow("Data Recebimento:", self.data_recebimento_edit)
        form_layout.addRow("Forma Recebimento:", self.forma_recebimento_combo)
        form_layout.addRow("Banco:", self.banco_combo)
        
        layout.addLayout(form_layout)
        
        # Botões
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def accept(self):
        """Registra o recebimento"""
        data_recebimento = self.data_recebimento_edit.date().toString("yyyy-MM-dd")
        forma_recebimento = self.forma_recebimento_combo.currentText()
        banco_id = self.banco_combo.currentData()
        
        if ContaReceber.receber(self.conta_id, data_recebimento, forma_recebimento, banco_id):
            QMessageBox.information(self, "Sucesso", "Recebimento registrado com sucesso!")
            super().accept()
        else:
            QMessageBox.critical(self, "Erro", "Erro ao registrar recebimento.")
