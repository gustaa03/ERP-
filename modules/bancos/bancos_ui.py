"""
Interface do Módulo de Configuração de Bancos
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QHeaderView, QMessageBox, QDialog, QFormLayout,
                               QDialogButtonBox, QComboBox, QDoubleSpinBox,
                               QScrollArea)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor
from database.models import Banco, Log
from database.contabilidade_models import PlanoContas
from config import get_theme_colors

class BancosWindow(QWidget):
    """Janela principal do módulo de Configuração de Bancos"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Configuração de Bancos - Mini ERP")
        self.setMinimumSize(800, 500)
        self.resize(1000, 700)
        
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        """Cria a interface principal"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        title_label = QLabel("Configuração de Bancos")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # Barra de ferramentas
        toolbar_layout = QHBoxLayout()
        
        # Botões de ação
        self.add_banco_button = QPushButton("Adicionar Banco")
        self.edit_banco_button = QPushButton("Editar Banco")
        self.delete_banco_button = QPushButton("Excluir Banco")
        self.refresh_button = QPushButton("Atualizar")
        
        # Conectar botões
        self.add_banco_button.clicked.connect(self.add_banco)
        self.edit_banco_button.clicked.connect(self.edit_banco)
        self.delete_banco_button.clicked.connect(self.delete_banco)
        self.refresh_button.clicked.connect(self.load_data)
        
        # Layout da barra de ferramentas
        toolbar_layout.addWidget(self.add_banco_button)
        toolbar_layout.addWidget(self.edit_banco_button)
        toolbar_layout.addWidget(self.delete_banco_button)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(self.refresh_button)
        
        # Tabela de bancos
        self.bancos_table = QTableWidget()
        self.bancos_table.setColumnCount(7)
        self.bancos_table.setHorizontalHeaderLabels([
            "ID", "Nome", "Agência", "Conta", "Saldo Inicial", "Saldo Atual", "Conta Contábil"
        ])
        
        # Configurar tabela
        self.bancos_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.bancos_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.bancos_table.setAlternatingRowColors(True)
        self.bancos_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.bancos_table.setFocusPolicy(Qt.NoFocus)
        # Estilo será aplicado no setup_theme
        
        # Conectar evento de clique para deselecionar
        self.bancos_table.itemClicked.connect(self.on_table_item_clicked)
        self.bancos_table.viewport().installEventFilter(self)
        
        # Ajustar colunas com larguras adequadas
        header = self.bancos_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Nome
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)  # Agência
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Conta
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # Saldo Inicial
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)  # Saldo Atual
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)  # Conta Contábil
        
        # Definir larguras mínimas para garantir visibilidade
        self.bancos_table.setColumnWidth(0, 50)   # ID
        self.bancos_table.setColumnWidth(2, 100)  # Agência
        self.bancos_table.setColumnWidth(3, 120)  # Conta
        self.bancos_table.setColumnWidth(4, 120)  # Saldo Inicial
        self.bancos_table.setColumnWidth(5, 120)  # Saldo Atual
        
        # Layout principal
        layout.addLayout(toolbar_layout)
        
        # Adicionar scroll area para a tabela
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.bancos_table)
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setMinimumHeight(500)
        
        layout.addWidget(scroll_area)
        self.setLayout(layout)
        self.setup_theme()
    
    def on_table_item_clicked(self, item):
        """Método chamado quando um item da tabela é clicado"""
        pass  # Mantém a seleção normal
    
    def eventFilter(self, obj, event):
        """Filtro de eventos para detectar cliques em área vazia"""
        if obj == self.bancos_table.viewport():
            if event.type() == event.Type.MouseButtonPress:
                # Verificar se o clique foi em uma área vazia
                item = self.bancos_table.itemAt(event.pos())
                if item is None:
                    # Clique em área vazia - deselecionar
                    self.bancos_table.clearSelection()
                    return True
        return super().eventFilter(obj, event)
    
    def setup_theme(self):
        """Configura o tema da interface"""
        colors = get_theme_colors()
        
        style = f"""
        QWidget {{
            background-color: {colors['background']};
            color: {colors['text']};
        }}
        
        QLabel {{
            color: {colors['text']};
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
            min-width: 200px;
        }}
        
        QComboBox:focus {{
            border: 2px solid {colors['primary']};
        }}
        
        QDoubleSpinBox {{
            background-color: white;
            border: 1px solid #ddd;
            padding: 8px;
            border-radius: 4px;
        }}
        
        QDoubleSpinBox:focus {{
            border: 2px solid {colors['primary']};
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
            text-align: center;
        }}
        
        QScrollArea {{
            border: 1px solid #ddd;
            border-radius: 4px;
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
        
        QDialog {{
            background-color: {colors['background']};
        }}
        
        QFormLayout {{
            spacing: 10px;
        }}
        """
        
        self.setStyleSheet(style)
    
    def load_data(self):
        """Carrega dados iniciais"""
        self.load_bancos()
    
    def load_bancos(self):
        """Carrega bancos"""
        bancos = Banco.get_all()
        self.display_bancos(bancos)
    
    def display_bancos(self, bancos):
        """Exibe bancos na tabela"""
        self.bancos_table.setRowCount(len(bancos))
        
        for row, banco in enumerate(bancos):
            # ID
            id_item = QTableWidgetItem(str(banco['id']))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.bancos_table.setItem(row, 0, id_item)
            
            # Nome
            self.bancos_table.setItem(row, 1, QTableWidgetItem(banco['nome']))
            
            # Agência
            agencia_item = QTableWidgetItem(banco['agencia'] or "")
            agencia_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.bancos_table.setItem(row, 2, agencia_item)
            
            # Conta
            conta_item = QTableWidgetItem(banco['conta'] or "")
            conta_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.bancos_table.setItem(row, 3, conta_item)
            
            # Saldo Inicial - formatar com separadores de milhares
            saldo_inicial = float(banco['saldo_inicial'])
            saldo_inicial_formatado = f"R$ {saldo_inicial:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
            saldo_inicial_item = QTableWidgetItem(saldo_inicial_formatado)
            saldo_inicial_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
            # Aplicar cor baseada no valor do saldo inicial
            if saldo_inicial >= 0:
                saldo_inicial_item.setForeground(QColor(0, 128, 0))  # Verde para saldo positivo
            else:
                saldo_inicial_item.setForeground(QColor(220, 20, 60))  # Vermelho para saldo negativo
            
            self.bancos_table.setItem(row, 4, saldo_inicial_item)
            
            # Saldo Atual - calcular baseado nas movimentações
            try:
                from database.finance_models import ConciliacaoBancaria
                saldo_atual = ConciliacaoBancaria.get_saldo_banco(banco['id'])
                saldo_atual_formatado = f"R$ {saldo_atual:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                saldo_atual_item = QTableWidgetItem(saldo_atual_formatado)
                saldo_atual_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                
                # Aplicar cor baseada no valor do saldo atual
                if saldo_atual >= 0:
                    saldo_atual_item.setForeground(QColor(0, 128, 0))  # Verde para saldo positivo
                else:
                    saldo_atual_item.setForeground(QColor(220, 20, 60))  # Vermelho para saldo negativo
                
                self.bancos_table.setItem(row, 5, saldo_atual_item)
            except Exception as e:
                print(f"Erro ao calcular saldo atual para banco {banco['id']}: {e}")
                saldo_atual_item = QTableWidgetItem("R$ 0,00")
                saldo_atual_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.bancos_table.setItem(row, 5, saldo_atual_item)
            
            # Conta contábil
            conta_descricao = f"{banco['codigo']} - {banco['conta_descricao']}" if banco['codigo'] else "Não vinculada"
            self.bancos_table.setItem(row, 6, QTableWidgetItem(conta_descricao))
        
        # Restaurar larguras das colunas após carregar dados
        self.bancos_table.setColumnWidth(0, 50)   # ID
        self.bancos_table.setColumnWidth(2, 100)  # Agência
        self.bancos_table.setColumnWidth(3, 120)  # Conta
        self.bancos_table.setColumnWidth(4, 120)  # Saldo Inicial
        self.bancos_table.setColumnWidth(5, 120)  # Saldo Atual
        
        # Apenas redimensionar linhas, não colunas
        self.bancos_table.resizeRowsToContents()
    
    def add_banco(self):
        """Abre diálogo para adicionar banco"""
        dialog = BancoDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_bancos()
            Log.create(self.current_user['id'], "Banco adicionado", "bancos")
    
    def edit_banco(self):
        """Abre diálogo para editar banco"""
        current_row = self.bancos_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um banco para editar.")
            return
        
        banco_id = int(self.bancos_table.item(current_row, 0).text())
        bancos = Banco.get_all()
        banco = next((b for b in bancos if b['id'] == banco_id), None)
        
        if banco:
            dialog = BancoDialog(self, banco)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.load_bancos()
                Log.create(self.current_user['id'], f"Banco {banco['nome']} editado", "bancos")
    
    def edit_banco_dialog(self, banco):
        """Abre diálogo de edição de banco"""
        dialog = BancoDialog(self, banco)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_bancos()
            Log.create(self.current_user['id'], f"Banco {banco['nome']} editado", "bancos")
    
    def delete_banco(self):
        """Exclui banco selecionado"""
        current_row = self.bancos_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um banco para excluir.")
            return
        
        banco_id = int(self.bancos_table.item(current_row, 0).text())
        banco_nome = self.bancos_table.item(current_row, 1).text()
        
        reply = QMessageBox.question(
            self, "Confirmar Exclusão",
            f"Deseja realmente excluir o banco '{banco_nome}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if Banco.delete(banco_id):
                QMessageBox.information(self, "Sucesso", "Banco excluído com sucesso!")
                self.load_bancos()
                Log.create(self.current_user['id'], f"Banco {banco_nome} excluído", "bancos")
            else:
                QMessageBox.critical(self, "Erro", "Erro ao excluir banco.")


class BancoDialog(QDialog):
    """Diálogo para adicionar/editar banco"""
    
    def __init__(self, parent, banco=None):
        super().__init__(parent)
        self.banco = banco
        self.setWindowTitle("Adicionar Banco" if not banco else "Editar Banco")
        self.setFixedSize(500, 400)
        
        self.setup_ui()
        if banco:
            self.load_banco_data()
    
    def setup_ui(self):
        """Cria a interface do diálogo"""
        layout = QFormLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # Campos do formulário
        self.nome_input = QLineEdit()
        self.nome_input.setPlaceholderText("Ex: Banco do Brasil, Itaú, Bradesco...")
        
        self.agencia_input = QLineEdit()
        self.agencia_input.setPlaceholderText("Ex: 1234")
        
        self.conta_input = QLineEdit()
        self.conta_input.setPlaceholderText("Ex: 12345-6")
        
        self.saldo_inicial_input = QDoubleSpinBox()
        self.saldo_inicial_input.setRange(0, 999999.99)
        self.saldo_inicial_input.setDecimals(2)
        self.saldo_inicial_input.setPrefix("R$ ")
        
        # Combo para conta contábil
        self.conta_contabil_combo = QComboBox()
        self.load_contas_contabeis()
        
        # Adicionar campos ao layout
        layout.addRow("Nome do Banco:", self.nome_input)
        layout.addRow("Agência:", self.agencia_input)
        layout.addRow("Conta:", self.conta_input)
        layout.addRow("Saldo Inicial:", self.saldo_inicial_input)
        layout.addRow("Conta Contábil:", self.conta_contabil_combo)
        
        # Botões
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addRow(buttons)
        self.setLayout(layout)
    
    def load_contas_contabeis(self):
        """Carrega contas do plano de contas do tipo Ativo"""
        contas = PlanoContas.get_by_tipo("Ativo")
        self.conta_contabil_combo.addItem("Selecione uma conta", None)
        
        for conta in contas:
            # Filtrar apenas contas de banco (que contenham "banco" na descrição ou tenham código 1.1.2)
            if ("banco" in conta['descricao'].lower() or 
                conta['codigo'].startswith("1.1.2")):
                self.conta_contabil_combo.addItem(
                    f"{conta['codigo']} - {conta['descricao']}", 
                    conta['id']
                )
    
    def load_banco_data(self):
        """Carrega dados do banco para edição"""
        if self.banco:
            self.nome_input.setText(self.banco['nome'])
            self.agencia_input.setText(self.banco['agencia'] or "")
            self.conta_input.setText(self.banco['conta'] or "")
            self.saldo_inicial_input.setValue(self.banco['saldo_inicial'])
            
            # Selecionar conta contábil
            if self.banco['plano_conta_id']:
                for i in range(self.conta_contabil_combo.count()):
                    if self.conta_contabil_combo.itemData(i) == self.banco['plano_conta_id']:
                        self.conta_contabil_combo.setCurrentIndex(i)
                        break
    
    def accept(self):
        """Valida e salva os dados"""
        nome = self.nome_input.text().strip()
        agencia = self.agencia_input.text().strip()
        conta = self.conta_input.text().strip()
        saldo_inicial = self.saldo_inicial_input.value()
        plano_conta_id = self.conta_contabil_combo.currentData()
        
        # Validações
        if not nome:
            QMessageBox.warning(self, "Erro", "Nome do banco é obrigatório.")
            return
        
        if not plano_conta_id:
            QMessageBox.warning(self, "Erro", "Selecione uma conta contábil.")
            return
        
        try:
            if self.banco:
                # Atualizar banco existente
                Banco.update(
                    self.banco['id'],
                    nome=nome,
                    agencia=agencia,
                    conta=conta,
                    saldo_inicial=saldo_inicial,
                    plano_conta_id=plano_conta_id
                )
            else:
                # Criar novo banco
                Banco.create(
                    nome=nome,
                    agencia=agencia,
                    conta=conta,
                    saldo_inicial=saldo_inicial,
                    plano_conta_id=plano_conta_id
                )
            
            super().accept()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao salvar banco: {str(e)}")
