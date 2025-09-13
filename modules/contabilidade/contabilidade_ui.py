"""
Interface do Módulo de Contabilidade
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QHeaderView, QMessageBox, QDialog, QFormLayout,
                               QDialogButtonBox, QGroupBox, QTextEdit, QComboBox,
                               QSplitter, QFrame, QTabWidget, QDateEdit, QDoubleSpinBox,
                               QScrollArea)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QFont
from database.contabilidade_models import PlanoContas
from database.models import Log
from config import get_theme_colors

class ContabilidadeWindow(QWidget):
    """Janela principal do módulo de contabilidade"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Contabilidade - Mini ERP")
        self.setMinimumSize(1200, 700)
        self.resize(1400, 800)
        
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        """Cria a interface principal"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        title_label = QLabel("Contabilidade")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # Abas
        self.tab_widget = QTabWidget()
        
        # Aba Plano de Contas
        self.plano_contas_tab = self.create_plano_contas_tab()
        self.tab_widget.addTab(self.plano_contas_tab, "Plano de Contas")
        
        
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
    
    def create_plano_contas_tab(self):
        """Cria a aba do plano de contas"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Barra de ferramentas
        toolbar_layout = QHBoxLayout()
        
        # Botões de ação
        self.add_conta_button = QPushButton("Adicionar Conta")
        self.edit_conta_button = QPushButton("Editar Conta")
        self.delete_conta_button = QPushButton("Excluir Conta")
        self.add_banco_button = QPushButton("Adicionar Banco")
        
        # Conectar botões
        self.add_conta_button.clicked.connect(self.add_conta)
        self.edit_conta_button.clicked.connect(self.edit_conta)
        self.delete_conta_button.clicked.connect(self.delete_conta)
        self.add_banco_button.clicked.connect(self.add_banco)
        
        # Layout da barra de ferramentas
        toolbar_layout.addWidget(self.add_conta_button)
        toolbar_layout.addWidget(self.edit_conta_button)
        toolbar_layout.addWidget(self.delete_conta_button)
        toolbar_layout.addWidget(self.add_banco_button)
        toolbar_layout.addStretch()
        
        # Tabela de contas
        self.contas_table = QTableWidget()
        self.contas_table.setColumnCount(5)
        self.contas_table.setHorizontalHeaderLabels([
            "ID", "Código", "Descrição", "Tipo", "Natureza"
        ])
        
        # Configurar tabela
        self.contas_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.contas_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.contas_table.setAlternatingRowColors(True)
        self.contas_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.contas_table.setFocusPolicy(Qt.NoFocus)
        # Estilo será aplicado no setup_theme
        
        # Conectar evento de clique para deselecionar
        self.contas_table.itemClicked.connect(self.on_table_item_clicked)
        self.contas_table.viewport().installEventFilter(self)
        
        # Configurar tabela responsiva
        header = self.contas_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)  # Código
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Descrição
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Tipo
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # Natureza
        
        # Definir larguras mínimas para garantir visibilidade
        self.contas_table.setColumnWidth(0, 50)   # ID
        self.contas_table.setColumnWidth(1, 100)  # Código
        self.contas_table.setColumnWidth(3, 100)  # Tipo
        self.contas_table.setColumnWidth(4, 100)  # Natureza
        
        # Layout principal
        layout.addLayout(toolbar_layout)
        
        # Adicionar scroll area para a tabela de contas
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.contas_table)
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setMinimumHeight(400)  # Altura mínima para garantir que a rolagem funcione
        
        layout.addWidget(scroll_area, 1)  # Expansão da tabela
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
    
    def load_data(self):
        """Carrega dados iniciais"""
        self.load_contas()
    
    def load_contas(self):
        """Carrega contas do plano de contas"""
        contas = PlanoContas.get_all()
        self.display_contas(contas)
    
    def display_contas(self, contas):
        """Exibe contas na tabela"""
        self.contas_table.setRowCount(len(contas))
        
        for row, conta in enumerate(contas):
            self.contas_table.setItem(row, 0, QTableWidgetItem(str(conta['id'])))
            self.contas_table.setItem(row, 1, QTableWidgetItem(conta['codigo']))
            self.contas_table.setItem(row, 2, QTableWidgetItem(conta['descricao']))
            self.contas_table.setItem(row, 3, QTableWidgetItem(conta['tipo']))
            self.contas_table.setItem(row, 4, QTableWidgetItem(conta['natureza']))
    
    
    
    def add_conta(self):
        """Abre diálogo para adicionar conta"""
        dialog = ContaDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_contas()
            Log.create(self.current_user['id'], "Conta adicionada ao plano de contas", "contabilidade")
    
    def add_banco(self):
        """Abre diálogo para adicionar banco como conta do plano de contas"""
        dialog = BancoDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_contas()
            Log.create(self.current_user['id'], "Banco adicionado ao plano de contas", "contabilidade")
    
    def edit_conta(self):
        """Abre diálogo para editar conta"""
        current_row = self.contas_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione uma conta para editar.")
            return
        
        conta_id = int(self.contas_table.item(current_row, 0).text())
        contas = PlanoContas.get_all()
        conta = next((c for c in contas if c['id'] == conta_id), None)
        
        if conta:
            dialog = ContaDialog(self, conta)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.load_contas()
                Log.create(self.current_user['id'], f"Conta {conta['descricao']} editada", "contabilidade")
    
    def edit_conta_dialog(self, conta):
        """Abre diálogo de edição de conta"""
        dialog = ContaDialog(self, conta)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_contas()
            Log.create(self.current_user['id'], f"Conta {conta['descricao']} editada", "contabilidade")
    
    def delete_conta(self):
        """Exclui conta selecionada"""
        current_row = self.contas_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione uma conta para excluir.")
            return
        
        conta_id = int(self.contas_table.item(current_row, 0).text())
        conta_descricao = self.contas_table.item(current_row, 2).text()
        
        reply = QMessageBox.question(
            self, "Confirmar Exclusão",
            f"Deseja realmente excluir a conta '{conta_descricao}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if PlanoContas.delete(conta_id):
                QMessageBox.information(self, "Sucesso", "Conta excluída com sucesso!")
                self.load_contas()
                Log.create(self.current_user['id'], f"Conta {conta_descricao} excluída", "contabilidade")
            else:
                QMessageBox.critical(self, "Erro", "Erro ao excluir conta.")
    
    
    


class ContaDialog(QDialog):
    """Diálogo para adicionar/editar conta"""
    
    def __init__(self, parent, conta=None):
        super().__init__(parent)
        self.conta = conta
        self.setWindowTitle("Adicionar Conta" if not conta else "Editar Conta")
        self.setFixedSize(500, 300)
        
        self.setup_ui()
        if conta:
            self.load_conta_data()
    
    def setup_ui(self):
        """Cria a interface do diálogo"""
        layout = QFormLayout()
        
        # Campos do formulário
        self.codigo_input = QLineEdit()
        self.descricao_input = QLineEdit()
        self.tipo_combo = QComboBox()
        self.tipo_combo.addItems(["Ativo", "Passivo", "Resultado"])
        self.natureza_combo = QComboBox()
        self.natureza_combo.addItems(["Devedora", "Credora"])
        
        # Adicionar campos ao layout
        layout.addRow("Código:", self.codigo_input)
        layout.addRow("Descrição:", self.descricao_input)
        layout.addRow("Tipo:", self.tipo_combo)
        layout.addRow("Natureza:", self.natureza_combo)
        
        # Botões
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addRow(buttons)
        self.setLayout(layout)
    
    def load_conta_data(self):
        """Carrega dados da conta para edição"""
        self.codigo_input.setText(self.conta['codigo'])
        self.descricao_input.setText(self.conta['descricao'])
        self.tipo_combo.setCurrentText(self.conta['tipo'])
        self.natureza_combo.setCurrentText(self.conta['natureza'])
    
    def accept(self):
        """Valida e salva conta"""
        codigo = self.codigo_input.text().strip()
        descricao = self.descricao_input.text().strip()
        tipo = self.tipo_combo.currentText()
        natureza = self.natureza_combo.currentText()
        
        # Validações
        if not codigo:
            QMessageBox.warning(self, "Erro", "Código é obrigatório.")
            return
        
        if not descricao:
            QMessageBox.warning(self, "Erro", "Descrição é obrigatória.")
            return
        
        # Verificar se código já existe (apenas para nova conta)
        if not self.conta:
            existing_contas = PlanoContas.get_all()
            for conta_existente in existing_contas:
                if conta_existente['codigo'] == codigo:
                    QMessageBox.warning(self, "Erro", f"Já existe uma conta com o código '{codigo}'. Escolha outro código.")
                    return
        
        try:
            if self.conta:
                # Atualizar conta existente
                PlanoContas.update(self.conta['id'], codigo=codigo, descricao=descricao, tipo=tipo, natureza=natureza)
            else:
                # Criar nova conta
                PlanoContas.create(codigo=codigo, descricao=descricao, tipo=tipo, natureza=natureza)
            
            super().accept()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao salvar conta: {str(e)}")


class BancoDialog(QDialog):
    """Diálogo para adicionar/editar banco"""
    
    def __init__(self, parent, banco=None):
        super().__init__(parent)
        self.banco = banco
        self.setWindowTitle("Adicionar Banco" if not banco else "Editar Banco")
        self.setFixedSize(500, 300)
        
        self.setup_ui()
        if banco:
            self.load_banco_data()
    
    def setup_ui(self):
        """Cria a interface do diálogo"""
        layout = QFormLayout()
        
        # Campos do formulário
        self.codigo_input = QLineEdit()
        self.codigo_input.setPlaceholderText("Ex: 1.1.2.001, 1.1.2.002...")
        self.nome_input = QLineEdit()
        self.agencia_input = QLineEdit()
        self.conta_input = QLineEdit()
        self.saldo_inicial_input = QDoubleSpinBox()
        self.saldo_inicial_input.setRange(0, 999999.99)
        self.saldo_inicial_input.setDecimals(2)
        
        # Adicionar campos ao layout
        layout.addRow("Código da Conta:", self.codigo_input)
        layout.addRow("Nome do Banco:", self.nome_input)
        layout.addRow("Agência:", self.agencia_input)
        layout.addRow("Conta:", self.conta_input)
        layout.addRow("Saldo Inicial:", self.saldo_inicial_input)
        
        # Botões
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addRow(buttons)
        self.setLayout(layout)
    
    def load_banco_data(self):
        """Carrega dados do banco para edição"""
        self.codigo_input.setText(self.banco['codigo'])
        self.nome_input.setText(self.banco['nome'])
        self.agencia_input.setText(self.banco['agencia'])
        self.conta_input.setText(self.banco['conta'])
        self.saldo_inicial_input.setValue(self.banco['saldo_inicial'])
    
    def accept(self):
        """Valida e salva banco"""
        codigo = self.codigo_input.text().strip()
        nome = self.nome_input.text().strip()
        agencia = self.agencia_input.text().strip()
        conta = self.conta_input.text().strip()
        saldo_inicial = self.saldo_inicial_input.value()
        
        # Validações
        if not codigo:
            QMessageBox.warning(self, "Erro", "Código é obrigatório.")
            return
        
        if not nome:
            QMessageBox.warning(self, "Erro", "Nome é obrigatório.")
            return
        
        if not agencia:
            QMessageBox.warning(self, "Erro", "Agência é obrigatória.")
            return
        
        if not conta:
            QMessageBox.warning(self, "Erro", "Conta é obrigatória.")
            return
        
        try:
            # Criar descrição completa do banco
            descricao = f"{nome} - Ag: {agencia} - C/C: {conta}"
            if saldo_inicial > 0:
                descricao += f" - Saldo: R$ {saldo_inicial:.2f}"
            
            # Criar conta de banco no plano de contas
            PlanoContas.create(
                codigo=codigo,
                descricao=descricao,
                tipo="Ativo",
                natureza="Devedora"
            )
            
            super().accept()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao salvar banco: {str(e)}")