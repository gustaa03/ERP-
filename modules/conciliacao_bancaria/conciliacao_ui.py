"""
Interface do Módulo de Conciliação Bancária
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QHeaderView, QMessageBox, QDialog, QFormLayout,
                               QDialogButtonBox, QGroupBox, QTextEdit, QComboBox,
                               QSplitter, QFrame, QTabWidget, QDoubleSpinBox,
                               QDateEdit, QCheckBox, QCalendarWidget, QScrollArea)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QFont, QColor
from database.contabilidade_models import Banco, ConciliacaoBancaria
from database.models import Log
from config import get_theme_colors

class ConciliacaoBancariaWindow(QWidget):
    """Janela principal do módulo de conciliação bancária"""
    
    # Sinais
    open_dashboard = Signal()
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setMinimumSize(1000, 600)
        self.resize(1200, 800)
        self.setup_ui()
        self.setup_theme()
        self.load_bancos()
    
    def on_table_item_clicked(self, item):
        """Método chamado quando um item da tabela é clicado"""
        pass  # Mantém a seleção normal
    
    def eventFilter(self, obj, event):
        """Filtro de eventos para detectar cliques em área vazia"""
        if obj == self.movimentos_table.viewport():
            if event.type() == event.Type.MouseButtonPress:
                # Verificar se o clique foi em uma área vazia
                item = self.movimentos_table.itemAt(event.pos())
                if item is None:
                    # Clique em área vazia - deselecionar
                    self.movimentos_table.clearSelection()
                    return True
        return super().eventFilter(obj, event)
    
    def setup_ui(self):
        """Configura a interface do usuário"""
        layout = QVBoxLayout()
        
        # Cabeçalho
        header_layout = QHBoxLayout()
        title_label = QLabel("Conciliação Bancária")
        title_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        
        layout.addLayout(header_layout)
        
        # Filtros
        filters_group = QGroupBox("Filtros")
        filters_layout = QHBoxLayout()
        
        # Banco
        filters_layout.addWidget(QLabel("Banco:"))
        self.banco_combo = QComboBox()
        self.banco_combo.addItem("Selecione um banco")
        filters_layout.addWidget(self.banco_combo)
        
        # Data início
        filters_layout.addWidget(QLabel("Data Início:"))
        self.data_inicio_input = QDateEdit()
        self.data_inicio_input.setDate(QDate.currentDate().addDays(-30))
        self.data_inicio_input.setCalendarPopup(True)
        filters_layout.addWidget(self.data_inicio_input)
        
        # Data fim
        filters_layout.addWidget(QLabel("Data Fim:"))
        self.data_fim_input = QDateEdit()
        self.data_fim_input.setDate(QDate.currentDate())
        self.data_fim_input.setCalendarPopup(True)
        filters_layout.addWidget(self.data_fim_input)
        
        # Botão filtrar
        self.filtrar_button = QPushButton("Filtrar")
        self.filtrar_button.clicked.connect(self.filtrar_movimentos)
        filters_layout.addWidget(self.filtrar_button)
        
        filters_layout.addStretch()
        filters_group.setLayout(filters_layout)
        layout.addWidget(filters_group)
        
        # Tabela de movimentos
        self.movimentos_table = QTableWidget()
        self.movimentos_table.setColumnCount(6)
        self.movimentos_table.setHorizontalHeaderLabels([
            "ID", "Data", "Descrição", "Valor", "Tipo", "Status"
        ])
        
        # Configurar tabela
        self.movimentos_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.movimentos_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.movimentos_table.setAlternatingRowColors(True)
        self.movimentos_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.movimentos_table.setFocusPolicy(Qt.NoFocus)
        # Estilo será aplicado no setup_theme
        
        # Conectar evento de clique para deselecionar
        self.movimentos_table.itemClicked.connect(self.on_table_item_clicked)
        self.movimentos_table.viewport().installEventFilter(self)
        
        # Ajustar colunas
        header = self.movimentos_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)  # Data
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Descrição
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Valor
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # Tipo
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)  # Status
        
        # Definir larguras para melhor visibilidade
        self.movimentos_table.setColumnWidth(0, 60)   # ID
        self.movimentos_table.setColumnWidth(1, 120)  # Data
        self.movimentos_table.setColumnWidth(3, 140)  # Valor
        self.movimentos_table.setColumnWidth(4, 100)  # Tipo
        self.movimentos_table.setColumnWidth(5, 120)  # Status
        
        # Adicionar scroll area para a tabela de movimentos
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.movimentos_table)
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        layout.addWidget(scroll_area)
        
        # Painel de totais
        totals_group = QGroupBox("Totais do Período")
        totals_layout = QHBoxLayout()
        
        # Total de entradas
        self.total_entrada_label = QLabel("Total Entradas: R$ 0,00")
        self.total_entrada_label.setStyleSheet("color: green; font-weight: bold; font-size: 14px;")
        totals_layout.addWidget(self.total_entrada_label)
        
        # Total de saídas
        self.total_saida_label = QLabel("Total Saídas: R$ 0,00")
        self.total_saida_label.setStyleSheet("color: red; font-weight: bold; font-size: 14px;")
        totals_layout.addWidget(self.total_saida_label)
        
        # Saldo do período
        self.saldo_periodo_label = QLabel("Saldo do Período: R$ 0,00")
        self.saldo_periodo_label.setStyleSheet("color: blue; font-weight: bold; font-size: 14px;")
        totals_layout.addWidget(self.saldo_periodo_label)
        
        # Saldo total do banco
        self.saldo_total_label = QLabel("Saldo Total do Banco: R$ 0,00")
        self.saldo_total_label.setStyleSheet("color: purple; font-weight: bold; font-size: 14px;")
        totals_layout.addWidget(self.saldo_total_label)
        
        totals_layout.addStretch()
        totals_group.setLayout(totals_layout)
        layout.addWidget(totals_group)
        
        self.setLayout(layout)
        
        # Inicializar totais
        self.update_totals(0, 0)
    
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
            padding-top: 10px;
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }}
        """
        
        self.setStyleSheet(style)
    
    def load_bancos(self):
        """Carrega bancos para conciliação"""
        bancos = Banco.get_all()
        for banco in bancos:
            # Adicionar ID ao nome para distinguir bancos com mesmo nome
            display_name = f"{banco['nome']} (ID: {banco['id']})"
            self.banco_combo.addItem(display_name, banco['id'])
    
    def filtrar_movimentos(self):
        """Filtra movimentos de conciliação"""
        banco_id = self.banco_combo.currentData()
        if not banco_id:
            QMessageBox.warning(self, "Aviso", "Selecione um banco.")
            return
        
        data_inicio = self.data_inicio_input.date().toString("yyyy-MM-dd")
        data_fim = self.data_fim_input.date().toString("yyyy-MM-dd")
        
        try:
            movimentos = ConciliacaoBancaria.get_by_banco(banco_id, data_inicio, data_fim)
            self.display_movimentos(movimentos)
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao buscar movimentos: {str(e)}")
            # Limpar totais em caso de erro
            self.update_totals(0, 0)
    
    def display_movimentos(self, movimentos):
        """Exibe movimentos na tabela"""
        self.movimentos_table.setRowCount(len(movimentos))
        
        # Calcular totais
        total_entrada = 0
        total_saida = 0
        
        for row, movimento in enumerate(movimentos):
            try:
                # ID
                self.movimentos_table.setItem(row, 0, QTableWidgetItem(str(movimento['id'])))
                
                # Data - formatar para DD/MM/YYYY
                data_str = movimento.get('data_movimento', '')
                if data_str:
                    try:
                        from datetime import datetime
                        data_obj = datetime.strptime(data_str, '%Y-%m-%d')
                        data_formatada = data_obj.strftime('%d/%m/%Y')
                    except:
                        data_formatada = data_str
                else:
                    data_formatada = ''
                self.movimentos_table.setItem(row, 1, QTableWidgetItem(data_formatada))
                
                # Descrição
                descricao = movimento.get('descricao', '')
                self.movimentos_table.setItem(row, 2, QTableWidgetItem(descricao))
                
                # Tratar tipo com segurança
                tipo = movimento.get('tipo', '')
                if tipo:
                    self.movimentos_table.setItem(row, 4, QTableWidgetItem(tipo.title()))
                else:
                    self.movimentos_table.setItem(row, 4, QTableWidgetItem(''))
                
                # Valor - formatar com separadores de milhares
                valor = float(movimento.get('valor', 0))
                # Formatação brasileira: R$ 1.234,56
                valor_formatado = f"R$ {valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                valor_item = QTableWidgetItem(valor_formatado)
                valor_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                
                # Aplicar cor baseada no tipo
                if tipo == 'entrada':
                    valor_item.setForeground(QColor(0, 128, 0))  # Verde para entradas
                elif tipo == 'saida':
                    valor_item.setForeground(QColor(220, 20, 60))  # Vermelho para saídas
                
                self.movimentos_table.setItem(row, 3, valor_item)
                
                # Calcular totais
                valor = float(movimento.get('valor', 0))
                if tipo == 'entrada':
                    total_entrada += valor
                elif tipo == 'saida':
                    total_saida += valor
                
                # Status
                status = movimento.get('status', 'pendente')
                status_item = QTableWidgetItem(status.title())
                if status == 'conciliado':
                    status_item.setBackground(QColor(144, 238, 144))  # Verde claro
                else:
                    status_item.setBackground(QColor(255, 255, 224))  # Amarelo claro
                self.movimentos_table.setItem(row, 5, status_item)
                    
            except Exception as e:
                print(f"Erro ao processar movimento {row}: {e}")
                continue
        
        # Atualizar totais na interface
        self.update_totals(total_entrada, total_saida)
        
        # Restaurar larguras das colunas após carregar dados
        self.movimentos_table.setColumnWidth(0, 60)   # ID
        self.movimentos_table.setColumnWidth(1, 120)  # Data
        self.movimentos_table.setColumnWidth(3, 140)  # Valor
        self.movimentos_table.setColumnWidth(4, 100)  # Tipo
        self.movimentos_table.setColumnWidth(5, 120)  # Status
        
        # Apenas redimensionar linhas, não colunas
        self.movimentos_table.resizeRowsToContents()
    
    def update_totals(self, total_entrada, total_saida):
        """Atualiza os totais na interface"""
        # Função para formatar valores
        def format_currency(value):
            return f"R$ {value:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        
        # Atualizar labels de totais
        self.total_entrada_label.setText(f"Total Entradas: {format_currency(total_entrada)}")
        self.total_saida_label.setText(f"Total Saídas: {format_currency(total_saida)}")
        
        # Calcular saldo do período
        saldo_periodo = total_entrada - total_saida
        self.saldo_periodo_label.setText(f"Saldo do Período: {format_currency(saldo_periodo)}")
        
        # Obter saldo atual do banco
        banco_id = self.banco_combo.currentData()
        if banco_id:
            try:
                from database.finance_models import ConciliacaoBancaria
                detalhamento = ConciliacaoBancaria.get_detalhamento_saldo_banco(banco_id)
                
                saldo_atual = detalhamento['saldo_atual']
                
                # Debug: mostrar qual banco está sendo usado
                banco_nome = self.banco_combo.currentText()
                print(f"DEBUG: Calculando saldo para banco {banco_nome} (ID: {banco_id})")
                print(f"DEBUG: Detalhamento: {detalhamento}")
                
                # Mostrar saldo atual (real)
                self.saldo_total_label.setText(f"Saldo Atual: {format_currency(saldo_atual)}")
                
            except Exception as e:
                print(f"Erro ao obter saldo do banco: {e}")
                self.saldo_total_label.setText("Saldo Atual: R$ 0,00")
        else:
            self.saldo_total_label.setText("Saldo Atual: R$ 0,00")
    
    # Funcionalidade de conciliação será implementada quando necessário
    
    # Funcionalidade de desconciliação será implementada quando necessário
