"""
Interface do Módulo de Baixa de Títulos
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QHeaderView, QMessageBox, QDialog, QFormLayout,
                               QDialogButtonBox, QGroupBox, QTextEdit, QComboBox,
                               QSplitter, QFrame, QTabWidget, QDateEdit, QDoubleSpinBox,
                               QScrollArea)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QFont
from database.finance_models import BaixaTitulo, ContaPagar, ContaReceber
from database.contabilidade_models import Banco, ConciliacaoBancaria
from database.models import Log
from config import get_theme_colors

class BaixaTitulosWindow(QWidget):
    """Janela principal do módulo de baixa de títulos"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Baixa de Títulos")
        self.setMinimumSize(1200, 700)
        self.resize(1400, 800)
        
        self.setup_ui()
        self.load_baixas()
    
    def setup_ui(self):
        """Cria a interface principal"""
        layout = QVBoxLayout()
        
        # Widget de abas
        self.tab_widget = QTabWidget()
        
        # Aba de baixa de títulos
        self.baixa_tab = self.create_baixa_tab()
        self.tab_widget.addTab(self.baixa_tab, "Baixa de Títulos")
        
        # Aba de histórico
        self.historico_tab = self.create_historico_tab()
        self.tab_widget.addTab(self.historico_tab, "Histórico")
        
        # Aba de relatórios
        self.relatorios_tab = self.create_relatorios_tab()
        self.tab_widget.addTab(self.relatorios_tab, "Relatórios")
        
        layout.addWidget(self.tab_widget)
        
        self.setLayout(layout)
        self.setup_theme()
    
    def on_titulos_table_item_clicked(self, item):
        """Método chamado quando um item da tabela de títulos é clicado"""
        pass  # Mantém a seleção normal
    
    def on_historico_table_item_clicked(self, item):
        """Método chamado quando um item da tabela de histórico é clicado"""
        pass  # Mantém a seleção normal
    
    def eventFilter(self, obj, event):
        """Filtro de eventos para detectar cliques em área vazia"""
        if obj == self.titulos_table.viewport():
            if event.type() == event.Type.MouseButtonPress:
                # Verificar se o clique foi em uma área vazia
                item = self.titulos_table.itemAt(event.pos())
                if item is None:
                    # Clique em área vazia - deselecionar
                    self.titulos_table.clearSelection()
                    return True
        elif obj == self.historico_table.viewport():
            if event.type() == event.Type.MouseButtonPress:
                # Verificar se o clique foi em uma área vazia
                item = self.historico_table.itemAt(event.pos())
                if item is None:
                    # Clique em área vazia - deselecionar
                    self.historico_table.clearSelection()
                    return True
        return super().eventFilter(obj, event)
    
    def create_baixa_tab(self):
        """Cria a aba de baixa de títulos"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Título
        title_label = QLabel("Baixa de Títulos")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Instrução
        instruction_label = QLabel("💡 Dica: Dê duplo clique em um título para baixá-lo")
        instruction_label.setStyleSheet("color: #666; font-style: italic; padding: 5px;")
        instruction_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Filtros
        filters_group = QGroupBox("Filtros")
        filters_layout = QHBoxLayout()
        
        # Tipo de título
        self.tipo_titulo_combo = QComboBox()
        self.tipo_titulo_combo.addItems(["Todos", "Contas a Pagar", "Contas a Receber"])
        self.tipo_titulo_combo.currentTextChanged.connect(self.load_titulos_abertos)
        
        # Status
        self.status_combo = QComboBox()
        self.status_combo.addItems(["Em Aberto", "Todos"])
        self.status_combo.currentTextChanged.connect(self.load_titulos_abertos)
        
        # Busca por texto
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar por descrição, documento ou cliente/fornecedor...")
        self.search_input.textChanged.connect(self.filter_titulos)
        
        # Botões
        self.refresh_button = QPushButton("Atualizar")
        self.refresh_button.clicked.connect(self.load_titulos_abertos)
        
        filters_layout.addWidget(QLabel("Tipo:"))
        filters_layout.addWidget(self.tipo_titulo_combo)
        filters_layout.addWidget(QLabel("Status:"))
        filters_layout.addWidget(self.status_combo)
        filters_layout.addWidget(QLabel("Buscar:"))
        filters_layout.addWidget(self.search_input)
        filters_layout.addWidget(self.refresh_button)
        filters_group.setLayout(filters_layout)
        
        # Tabela de títulos encontrados
        self.titulos_table = QTableWidget()
        self.titulos_table.setColumnCount(7)
        self.titulos_table.setHorizontalHeaderLabels([
            "ID", "Fornecedor/Cliente", "Descrição", "Número Doc", 
            "Vencimento", "Valor Original", "Situação"
        ])
        
        # Configurar tabela
        self.titulos_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.titulos_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.titulos_table.setAlternatingRowColors(True)
        self.titulos_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.titulos_table.setFocusPolicy(Qt.NoFocus)
        # Estilo será aplicado no setup_theme
        
        # Conectar duplo clique para baixar título
        self.titulos_table.itemDoubleClicked.connect(self.on_titulo_double_clicked)
        
        # Conectar evento de clique para deselecionar
        self.titulos_table.itemClicked.connect(self.on_titulos_table_item_clicked)
        self.titulos_table.viewport().installEventFilter(self)
        
        # Ajustar colunas com larguras adequadas
        header = self.titulos_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Fornecedor/Cliente
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Descrição
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Número Doc
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # Vencimento
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)  # Valor Original
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)  # Situação
        
        # Definir larguras mínimas para garantir visibilidade
        self.titulos_table.setColumnWidth(0, 50)   # ID
        self.titulos_table.setColumnWidth(3, 100)  # Número Doc
        self.titulos_table.setColumnWidth(4, 100)  # Vencimento
        self.titulos_table.setColumnWidth(5, 120)  # Valor Original
        self.titulos_table.setColumnWidth(6, 100)  # Situação
        
        # Adicionar scroll area para a tabela de títulos
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.titulos_table)
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Layout principal
        layout.addWidget(title_label)
        layout.addWidget(instruction_label)
        layout.addWidget(filters_group)
        layout.addWidget(scroll_area)
        tab.setLayout(layout)
        
        # Carregar títulos em aberto ao inicializar
        self.load_titulos_abertos()
        
        return tab
    
    def create_historico_tab(self):
        """Cria a aba de histórico"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Título
        title_label = QLabel("Histórico de Baixas")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Filtros
        filters_layout = QHBoxLayout()
        
        self.filtro_tipo_combo = QComboBox()
        self.filtro_tipo_combo.addItems(["Todos", "Contas a Pagar", "Contas a Receber"])
        self.filtro_tipo_combo.currentTextChanged.connect(self.load_baixas)
        
        self.filtro_banco_combo = QComboBox()
        self.filtro_banco_combo.addItem("Todos os Bancos")
        self.load_bancos()
        self.filtro_banco_combo.currentTextChanged.connect(self.load_baixas)
        
        filters_layout.addWidget(QLabel("Tipo:"))
        filters_layout.addWidget(self.filtro_tipo_combo)
        filters_layout.addWidget(QLabel("Banco:"))
        filters_layout.addWidget(self.filtro_banco_combo)
        filters_layout.addStretch()
        
        # Tabela de histórico
        self.historico_table = QTableWidget()
        self.historico_table.setColumnCount(8)
        self.historico_table.setHorizontalHeaderLabels([
            "ID", "Título ID", "Tipo", "Data Baixa", "Valor", 
            "Banco", "Forma Pagamento", "Usuário"
        ])
        
        # Configurar tabela
        self.historico_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.historico_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.historico_table.setAlternatingRowColors(True)
        self.historico_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.historico_table.setFocusPolicy(Qt.NoFocus)
        # Estilo será aplicado no setup_theme
        
        # Conectar evento de clique para deselecionar
        self.historico_table.itemClicked.connect(self.on_historico_table_item_clicked)
        self.historico_table.viewport().installEventFilter(self)
        
        # Ajustar colunas
        header = self.historico_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)  # Título ID
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)  # Tipo
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Data Baixa
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # Valor
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)  # Banco
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)  # Forma Pagamento
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)  # Usuário
        
        self.historico_table.setColumnWidth(0, 50)   # ID
        self.historico_table.setColumnWidth(1, 80)   # Título ID
        self.historico_table.setColumnWidth(2, 80)   # Tipo
        self.historico_table.setColumnWidth(3, 100)  # Data Baixa
        self.historico_table.setColumnWidth(4, 100)  # Valor
        self.historico_table.setColumnWidth(6, 120)  # Forma Pagamento
        self.historico_table.setColumnWidth(7, 100)  # Usuário
        
        # Adicionar scroll area para a tabela de histórico
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.historico_table)
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Layout principal
        layout.addWidget(title_label)
        layout.addLayout(filters_layout)
        layout.addWidget(scroll_area)
        tab.setLayout(layout)
        
        return tab
    
    def create_relatorios_tab(self):
        """Cria a aba de relatórios"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Título
        title_label = QLabel("Relatórios de Baixas")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Filtros de relatório
        filters_group = QGroupBox("Filtros do Relatório")
        filters_layout = QFormLayout()
        
        # Período
        self.rel_data_inicio = QDateEdit()
        self.rel_data_inicio.setDate(QDate.currentDate().addMonths(-1))
        self.rel_data_inicio.setCalendarPopup(True)
        
        self.rel_data_fim = QDateEdit()
        self.rel_data_fim.setDate(QDate.currentDate())
        self.rel_data_fim.setCalendarPopup(True)
        
        # Tipo de título
        self.rel_tipo_combo = QComboBox()
        self.rel_tipo_combo.addItems(["Todos", "Contas a Pagar", "Contas a Receber"])
        
        # Banco
        self.rel_banco_combo = QComboBox()
        self.rel_banco_combo.addItem("Todos os Bancos")
        self.load_bancos_relatorio()
        
        # Forma de pagamento
        self.rel_forma_combo = QComboBox()
        self.rel_forma_combo.addItems([
            "Todas", "Dinheiro", "Transferência", "PIX", "Cartão de Débito", 
            "Cartão de Crédito", "Boleto", "Cheque"
        ])
        
        filters_layout.addRow("Data Início:", self.rel_data_inicio)
        filters_layout.addRow("Data Fim:", self.rel_data_fim)
        filters_layout.addRow("Tipo de Título:", self.rel_tipo_combo)
        filters_layout.addRow("Banco:", self.rel_banco_combo)
        filters_layout.addRow("Forma de Pagamento:", self.rel_forma_combo)
        filters_group.setLayout(filters_layout)
        
        # Botões de relatório
        buttons_layout = QHBoxLayout()
        
        self.gerar_relatorio_btn = QPushButton("Gerar Relatório")
        self.gerar_relatorio_btn.clicked.connect(self.gerar_relatorio)
        
        self.exportar_excel_btn = QPushButton("Exportar Excel")
        self.exportar_excel_btn.clicked.connect(self.exportar_excel)
        
        self.exportar_pdf_btn = QPushButton("Exportar PDF")
        self.exportar_pdf_btn.clicked.connect(self.exportar_pdf)
        
        buttons_layout.addWidget(self.gerar_relatorio_btn)
        buttons_layout.addWidget(self.exportar_excel_btn)
        buttons_layout.addWidget(self.exportar_pdf_btn)
        buttons_layout.addStretch()
        
        # Área de resultados
        self.relatorio_text = QTextEdit()
        self.relatorio_text.setReadOnly(True)
        self.relatorio_text.setMaximumHeight(300)
        
        # Resumo financeiro
        self.resumo_group = QGroupBox("Resumo Financeiro")
        self.resumo_layout = QHBoxLayout()
        
        self.total_pagamentos_label = QLabel("Total Pagamentos: R$ 0,00")
        self.total_recebimentos_label = QLabel("Total Recebimentos: R$ 0,00")
        self.saldo_label = QLabel("Saldo: R$ 0,00")
        
        self.resumo_layout.addWidget(self.total_pagamentos_label)
        self.resumo_layout.addWidget(self.total_recebimentos_label)
        self.resumo_layout.addWidget(self.saldo_label)
        self.resumo_group.setLayout(self.resumo_layout)
        
        # Layout principal
        layout.addWidget(title_label)
        layout.addWidget(filters_group)
        layout.addLayout(buttons_layout)
        layout.addWidget(self.relatorio_text)
        layout.addWidget(self.resumo_group)
        tab.setLayout(layout)
        
        return tab
    
    def load_bancos_relatorio(self):
        """Carrega lista de bancos para relatórios"""
        bancos = Banco.get_all()
        for banco in bancos:
            self.rel_banco_combo.addItem(banco['nome'])
    
    def gerar_relatorio(self):
        """Gera relatório de baixas"""
        try:
            # Obter filtros
            data_inicio = self.rel_data_inicio.date().toString("yyyy-MM-dd")
            data_fim = self.rel_data_fim.date().toString("yyyy-MM-dd")
            tipo_filtro = self.rel_tipo_combo.currentText()
            banco_filtro = self.rel_banco_combo.currentText()
            forma_filtro = self.rel_forma_combo.currentText()
            
            # Buscar baixas
            baixas = BaixaTitulo.get_all()
            
            # Aplicar filtros
            baixas_filtradas = []
            for baixa in baixas:
                # Filtro de data
                if not (data_inicio <= baixa['data_baixa'] <= data_fim):
                    continue
                
                # Filtro de tipo
                if tipo_filtro != "Todos":
                    if tipo_filtro == "Contas a Pagar" and baixa['tipo_titulo'] != 'pagar':
                        continue
                    if tipo_filtro == "Contas a Receber" and baixa['tipo_titulo'] != 'receber':
                        continue
                
                # Filtro de banco
                if banco_filtro != "Todos os Bancos" and baixa.get('banco_nome') != banco_filtro:
                    continue
                
                # Filtro de forma de pagamento
                if forma_filtro != "Todas" and baixa.get('forma_pagamento') != forma_filtro:
                    continue
                
                baixas_filtradas.append(baixa)
            
            # Gerar relatório
            self.exibir_relatorio(baixas_filtradas, data_inicio, data_fim)
            
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao gerar relatório: {str(e)}")
    
    def exibir_relatorio(self, baixas, data_inicio, data_fim):
        """Exibe o relatório na área de texto"""
        relatorio = f"""
RELATÓRIO DE BAIXAS DE TÍTULOS
Período: {data_inicio} a {data_fim}
Gerado em: {QDate.currentDate().toString("dd/MM/yyyy")}

{'='*80}

"""
        
        # Agrupar por tipo
        pagamentos = [b for b in baixas if b['tipo_titulo'] == 'pagar']
        recebimentos = [b for b in baixas if b['tipo_titulo'] == 'receber']
        
        # Relatório de pagamentos
        if pagamentos:
            relatorio += f"\nPAGAMENTOS ({len(pagamentos)} registros)\n"
            relatorio += "-" * 50 + "\n"
            relatorio += f"{'ID':<5} {'Data':<12} {'Valor':<15} {'Banco':<20} {'Forma':<15}\n"
            relatorio += "-" * 50 + "\n"
            
            total_pagamentos = 0
            for baixa in pagamentos:
                relatorio += f"{baixa['id']:<5} {baixa['data_baixa']:<12} R$ {baixa['valor_baixa']:<12.2f} {baixa.get('banco_nome', ''):<20} {baixa.get('forma_pagamento', ''):<15}\n"
                total_pagamentos += baixa['valor_baixa']
            
            relatorio += f"\nTOTAL PAGAMENTOS: R$ {total_pagamentos:.2f}\n"
        
        # Relatório de recebimentos
        if recebimentos:
            relatorio += f"\nRECEBIMENTOS ({len(recebimentos)} registros)\n"
            relatorio += "-" * 50 + "\n"
            relatorio += f"{'ID':<5} {'Data':<12} {'Valor':<15} {'Banco':<20} {'Forma':<15}\n"
            relatorio += "-" * 50 + "\n"
            
            total_recebimentos = 0
            for baixa in recebimentos:
                relatorio += f"{baixa['id']:<5} {baixa['data_baixa']:<12} R$ {baixa['valor_baixa']:<12.2f} {baixa.get('banco_nome', ''):<20} {baixa.get('forma_pagamento', ''):<15}\n"
                total_recebimentos += baixa['valor_baixa']
            
            relatorio += f"\nTOTAL RECEBIMENTOS: R$ {total_recebimentos:.2f}\n"
        
        # Resumo geral
        total_pagamentos = sum(b['valor_baixa'] for b in pagamentos)
        total_recebimentos = sum(b['valor_baixa'] for b in recebimentos)
        saldo = total_recebimentos - total_pagamentos
        
        relatorio += f"\n{'='*80}\n"
        relatorio += f"RESUMO GERAL\n"
        relatorio += f"Total Pagamentos: R$ {total_pagamentos:.2f}\n"
        relatorio += f"Total Recebimentos: R$ {total_recebimentos:.2f}\n"
        relatorio += f"Saldo: R$ {saldo:.2f}\n"
        
        # Exibir relatório
        self.relatorio_text.setPlainText(relatorio)
        
        # Atualizar resumo
        self.total_pagamentos_label.setText(f"Total Pagamentos: R$ {total_pagamentos:.2f}")
        self.total_recebimentos_label.setText(f"Total Recebimentos: R$ {total_recebimentos:.2f}")
        self.saldo_label.setText(f"Saldo: R$ {saldo:.2f}")
    
    def exportar_excel(self):
        """Exporta relatório para Excel"""
        QMessageBox.information(self, "Info", "Funcionalidade de exportação Excel em desenvolvimento.")
    
    def exportar_pdf(self):
        """Exporta relatório para PDF"""
        QMessageBox.information(self, "Info", "Funcionalidade de exportação PDF em desenvolvimento.")
    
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
    
    def load_bancos(self):
        """Carrega lista de bancos"""
        bancos = Banco.get_all()
        for banco in bancos:
            self.filtro_banco_combo.addItem(banco['nome'])
    
    def load_titulos_abertos(self):
        """Carrega todos os títulos em aberto"""
        tipo_filtro = self.tipo_titulo_combo.currentText()
        status_filtro = self.status_combo.currentText()
        
        titulos = []
        
        # Carregar contas a pagar
        if tipo_filtro in ["Todos", "Contas a Pagar"]:
            contas_pagar = ContaPagar.get_all()
            if status_filtro == "Em Aberto":
                contas_pagar = [c for c in contas_pagar if c['situacao'] in ['pendente', 'em_aberto']]
            for conta in contas_pagar:
                conta['tipo'] = 'pagar'
                conta['fornecedor_cliente'] = conta.get('fornecedor_nome', '')
                conta['numero_doc'] = conta.get('numero_documento', '')
                titulos.append(conta)
        
        # Carregar contas a receber
        if tipo_filtro in ["Todos", "Contas a Receber"]:
            contas_receber = ContaReceber.get_all()
            if status_filtro == "Em Aberto":
                contas_receber = [c for c in contas_receber if c['situacao'] in ['pendente', 'em_aberto']]
            for conta in contas_receber:
                conta['tipo'] = 'receber'
                conta['fornecedor_cliente'] = conta.get('cliente_nome', '')
                conta['numero_doc'] = conta.get('numero_nf', '')
                titulos.append(conta)
        
        self.titulos_data = titulos
        self.filter_titulos()
    
    def filter_titulos(self):
        """Filtra títulos por texto de busca"""
        search_text = self.search_input.text().lower()
        
        if not search_text:
            filtered_titulos = self.titulos_data
        else:
            filtered_titulos = [
                titulo for titulo in self.titulos_data
                if (search_text in titulo['descricao'].lower() or
                    search_text in (titulo.get('fornecedor_cliente', '') or '').lower() or
                    search_text in (titulo.get('numero_doc', '') or '').lower())
            ]
        
        self.display_titulos(filtered_titulos)
    
    def display_titulos(self, titulos):
        """Exibe títulos na tabela"""
        self.titulos_table.setRowCount(len(titulos))
        
        for row, titulo in enumerate(titulos):
            self.titulos_table.setItem(row, 0, QTableWidgetItem(str(titulo['id'])))
            self.titulos_table.setItem(row, 1, QTableWidgetItem(titulo.get('fornecedor_cliente', '')))
            self.titulos_table.setItem(row, 2, QTableWidgetItem(titulo['descricao']))
            self.titulos_table.setItem(row, 3, QTableWidgetItem(titulo.get('numero_doc', '')))
            self.titulos_table.setItem(row, 4, QTableWidgetItem(titulo['data_vencimento']))
            self.titulos_table.setItem(row, 5, QTableWidgetItem(f"R$ {titulo['valor_original']:.2f}"))
            
            # Status com cores
            status_item = QTableWidgetItem(titulo['situacao'].replace('_', ' ').title())
            if titulo['situacao'] in ['pendente', 'em_aberto']:
                status_item.setBackground(Qt.GlobalColor.yellow)
            elif titulo['situacao'] == 'pago' or titulo['situacao'] == 'recebido':
                status_item.setBackground(Qt.GlobalColor.green)
            else:
                status_item.setBackground(Qt.GlobalColor.red)
            self.titulos_table.setItem(row, 6, status_item)
            
            # Armazenar dados do título para acesso no duplo clique
            for col in range(7):
                item = self.titulos_table.item(row, col)
                if item:
                    item.setData(Qt.ItemDataRole.UserRole, titulo)
    
    def on_titulo_double_clicked(self, item):
        """Chamado quando um título é clicado duas vezes"""
        titulo = item.data(Qt.ItemDataRole.UserRole)
        if titulo:
            # Verificar se o título está pago/recebido
            if titulo['situacao'] in ['pago', 'recebido']:
                self.ver_titulo_baixado(titulo, titulo['tipo'])
            else:
                self.baixar_titulo(titulo, titulo['tipo'])
    
    def ver_titulo_baixado(self, titulo, tipo):
        """Abre diálogo para visualizar título baixado com opção de cancelar baixa"""
        dialog = TituloBaixadoDialog(self, titulo, tipo, self.current_user)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_baixas()
            self.load_titulos_abertos()  # Recarregar títulos para mostrar o que voltou a pendente
            Log.create(self.current_user['id'], f"Baixa do título {titulo['id']} cancelada", "baixa_titulos")
    
    def baixar_titulo(self, titulo, tipo):
        """Abre diálogo para baixar título"""
        dialog = BaixaTituloDialog(self, titulo, tipo, self.current_user)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_baixas()
            Log.create(self.current_user['id'], f"Título {titulo['id']} baixado", "baixa_titulos")
    
    def load_baixas(self):
        """Carrega histórico de baixas"""
        tipo_filtro = self.filtro_tipo_combo.currentText()
        banco_filtro = self.filtro_banco_combo.currentText()
        
        if tipo_filtro == "Todos":
            baixas = BaixaTitulo.get_all()
        elif tipo_filtro == "Contas a Pagar":
            baixas = BaixaTitulo.get_all("pagar")
        else:
            baixas = BaixaTitulo.get_all("receber")
        
        # Filtrar por banco se selecionado
        if banco_filtro != "Todos os Bancos":
            baixas = [b for b in baixas if b.get('banco_nome') == banco_filtro]
        
        self.display_baixas(baixas)
    
    def display_baixas(self, baixas):
        """Exibe baixas na tabela de histórico"""
        self.historico_table.setRowCount(len(baixas))
        
        for row, baixa in enumerate(baixas):
            self.historico_table.setItem(row, 0, QTableWidgetItem(str(baixa['id'])))
            self.historico_table.setItem(row, 1, QTableWidgetItem(str(baixa['titulo_id'])))
            self.historico_table.setItem(row, 2, QTableWidgetItem(baixa['tipo_titulo'].title()))
            self.historico_table.setItem(row, 3, QTableWidgetItem(baixa['data_baixa']))
            self.historico_table.setItem(row, 4, QTableWidgetItem(f"R$ {baixa['valor_baixa']:.2f}"))
            self.historico_table.setItem(row, 5, QTableWidgetItem(baixa.get('banco_nome', '')))
            self.historico_table.setItem(row, 6, QTableWidgetItem(baixa.get('forma_pagamento', '')))
            self.historico_table.setItem(row, 7, QTableWidgetItem(baixa.get('usuario_nome', '')))
    
    def excluir_baixa(self, baixa):
        """Exclui baixa de título"""
        tipo_titulo = baixa.get('tipo_titulo', '')
        titulo_id = baixa.get('titulo_id', '')
        
        if tipo_titulo == 'pagar':
            mensagem = f"Deseja realmente excluir a baixa da conta a pagar {titulo_id}?\n\n"
            mensagem += "Esta ação fará com que a conta volte a aparecer como 'Em Aberto' nas Contas a Pagar."
        elif tipo_titulo == 'receber':
            mensagem = f"Deseja realmente excluir a baixa da conta a receber {titulo_id}?\n\n"
            mensagem += "Esta ação fará com que a conta volte a aparecer como 'Pendente' nas Contas a Receber."
        else:
            mensagem = f"Deseja realmente excluir a baixa do título {titulo_id}?\n\n"
            mensagem += "Esta ação fará com que a conta volte a aparecer como pendente."
        
        reply = QMessageBox.question(
            self, "Confirmar Exclusão",
            mensagem,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if BaixaTitulo.delete(baixa['id']):
                QMessageBox.information(
                    self, "Sucesso", 
                    "Baixa excluída com sucesso!\n\nA conta voltou a aparecer como pendente."
                )
                self.load_baixas()
                Log.create(self.current_user['id'], f"Baixa {baixa['id']} excluída - conta {titulo_id} voltou a pendente", "baixa_titulos")
            else:
                QMessageBox.critical(self, "Erro", "Erro ao excluir baixa.")


class BaixaTituloDialog(QDialog):
    """Diálogo para baixar título"""
    
    def __init__(self, parent, titulo, tipo, current_user):
        super().__init__(parent)
        self.titulo = titulo
        self.tipo = tipo
        self.current_user = current_user
        self.setWindowTitle(f"Baixar Título - {titulo['id']}")
        self.setFixedSize(600, 500)
        
        self.setup_ui()
        self.load_titulo_data()
    
    def setup_ui(self):
        """Cria a interface do diálogo"""
        layout = QVBoxLayout()
        
        # Informações do título
        info_group = QGroupBox("Informações do Título")
        info_layout = QFormLayout()
        
        self.titulo_id_label = QLabel(str(self.titulo['id']))
        self.descricao_label = QLabel(self.titulo['descricao'])
        self.valor_original_label = QLabel(f"R$ {self.titulo['valor_original']:.2f}")
        self.vencimento_label = QLabel(self.titulo['data_vencimento'])
        self.fornecedor_cliente_label = QLabel(self.titulo.get('fornecedor_cliente', ''))
        
        info_layout.addRow("ID:", self.titulo_id_label)
        info_layout.addRow("Fornecedor/Cliente:", self.fornecedor_cliente_label)
        info_layout.addRow("Descrição:", self.descricao_label)
        info_layout.addRow("Valor Original:", self.valor_original_label)
        info_layout.addRow("Vencimento:", self.vencimento_label)
        info_group.setLayout(info_layout)
        
        # Dados da baixa
        baixa_group = QGroupBox("Dados da Baixa")
        baixa_layout = QFormLayout()
        
        self.data_baixa_input = QDateEdit()
        self.data_baixa_input.setDate(QDate.currentDate())
        self.data_baixa_input.setCalendarPopup(True)
        
        self.valor_baixa_input = QDoubleSpinBox()
        self.valor_baixa_input.setRange(0, 999999.99)
        self.valor_baixa_input.setDecimals(2)
        self.valor_baixa_input.setValue(self.titulo['valor_original'])
        self.valor_baixa_input.valueChanged.connect(self.calculate_difference)
        
        self.banco_combo = QComboBox()
        self.banco_combo.addItem("Selecione um banco")
        self.load_bancos()
        
        self.forma_pagamento_combo = QComboBox()
        self.forma_pagamento_combo.addItems([
            "Dinheiro", "Transferência", "PIX", "Cartão de Débito", 
            "Cartão de Crédito", "Boleto", "Cheque"
        ])
        
        self.juros_multa_input = QDoubleSpinBox()
        self.juros_multa_input.setRange(0, 999999.99)
        self.juros_multa_input.setDecimals(2)
        self.juros_multa_input.valueChanged.connect(self.calculate_difference)
        
        self.desconto_input = QDoubleSpinBox()
        self.desconto_input.setRange(0, 999999.99)
        self.desconto_input.setDecimals(2)
        self.desconto_input.valueChanged.connect(self.calculate_difference)
        
        # Resumo da baixa
        self.resumo_label = QLabel("")
        self.resumo_label.setStyleSheet("font-weight: bold; color: #1976D2;")
        
        self.observacoes_input = QTextEdit()
        self.observacoes_input.setMaximumHeight(80)
        self.observacoes_input.setPlaceholderText("Observações sobre a baixa...")
        
        baixa_layout.addRow("Data da Baixa:", self.data_baixa_input)
        baixa_layout.addRow("Valor da Baixa:", self.valor_baixa_input)
        baixa_layout.addRow("Banco:", self.banco_combo)
        baixa_layout.addRow("Forma de Pagamento:", self.forma_pagamento_combo)
        baixa_layout.addRow("Juros/Multa:", self.juros_multa_input)
        baixa_layout.addRow("Desconto:", self.desconto_input)
        baixa_layout.addRow("Resumo:", self.resumo_label)
        baixa_layout.addRow("Observações:", self.observacoes_input)
        baixa_group.setLayout(baixa_layout)
        
        # Botões
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        # Layout principal
        layout.addWidget(info_group)
        layout.addWidget(baixa_group)
        layout.addWidget(buttons)
        self.setLayout(layout)
        
        # Calcular diferença inicial
        self.calculate_difference()
    
    def load_titulo_data(self):
        """Carrega dados do título"""
        pass  # Dados já carregados no __init__
    
    def calculate_difference(self):
        """Calcula a diferença entre valor original e valor da baixa"""
        valor_original = self.titulo['valor_original']
        valor_baixa = self.valor_baixa_input.value()
        juros_multa = self.juros_multa_input.value()
        desconto = self.desconto_input.value()
        
        # Calcular valor total a ser pago/recebido
        valor_total = valor_baixa + juros_multa - desconto
        diferenca = valor_total - valor_original
        
        if abs(diferenca) < 0.01:  # Praticamente igual
            self.resumo_label.setText("✅ Baixa normal - Valor exato")
            self.resumo_label.setStyleSheet("font-weight: bold; color: green;")
        elif diferenca > 0:  # Valor maior
            self.resumo_label.setText(f"⚠️ Baixa com juros/multa: +R$ {diferenca:.2f}")
            self.resumo_label.setStyleSheet("font-weight: bold; color: orange;")
        else:  # Valor menor
            self.resumo_label.setText(f"ℹ️ Baixa com desconto: -R$ {abs(diferenca):.2f}")
            self.resumo_label.setStyleSheet("font-weight: bold; color: blue;")
    
    def load_bancos(self):
        """Carrega lista de bancos"""
        from database.contabilidade_models import Banco
        bancos = Banco.get_all()
        for banco in bancos:
            self.banco_combo.addItem(banco['nome'])
    
    def accept(self):
        """Valida e salva baixa do título"""
        # Validações básicas
        if self.banco_combo.currentText() == "Selecione um banco":
            QMessageBox.warning(self, "Erro", "Selecione um banco.")
            return
        
        if not self.forma_pagamento_combo.currentText():
            QMessageBox.warning(self, "Erro", "Selecione uma forma de pagamento.")
            return
        
        valor_baixa = self.valor_baixa_input.value()
        if valor_baixa <= 0:
            QMessageBox.warning(self, "Erro", "Valor da baixa deve ser maior que zero.")
            return
        
        # Verificar se título já foi baixado
        if self.titulo['situacao'] not in ['pendente', 'em_aberto']:
            QMessageBox.warning(self, "Erro", f"Este título já foi {self.titulo['situacao']}.")
            return
        
        # Obter dados
        data_baixa = self.data_baixa_input.date().toString("yyyy-MM-dd")
        banco_nome = self.banco_combo.currentText()
        forma_pagamento = self.forma_pagamento_combo.currentText()
        juros_multa = self.juros_multa_input.value()
        desconto = self.desconto_input.value()
        observacoes = self.observacoes_input.toPlainText()
        
        # Buscar ID do banco
        from database.contabilidade_models import Banco
        bancos = Banco.get_all()
        banco_id = next((b['id'] for b in bancos if b['nome'] == banco_nome), None)
        
        if not banco_id:
            QMessageBox.critical(self, "Erro", "Banco não encontrado.")
            return
        
        # Validação de valor
        valor_total = valor_baixa + juros_multa - desconto
        if valor_total <= 0:
            QMessageBox.warning(self, "Erro", "Valor total da baixa deve ser maior que zero.")
            return
        
        # Confirmar baixa
        diferenca = valor_total - self.titulo['valor_original']
        if abs(diferenca) > 0.01:  # Se há diferença significativa
            msg = f"Valor total: R$ {valor_total:.2f}\n"
            msg += f"Valor original: R$ {self.titulo['valor_original']:.2f}\n"
            if diferenca > 0:
                msg += f"Diferença (juros/multa): +R$ {diferenca:.2f}"
            else:
                msg += f"Diferença (desconto): -R$ {abs(diferenca):.2f}"
            msg += "\n\nDeseja continuar com a baixa?"
            
            reply = QMessageBox.question(
                self, "Confirmar Baixa", msg,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        try:
            # Criar baixa
            if BaixaTitulo.create(
                titulo_id=self.titulo['id'],
                tipo_titulo=self.tipo,
                data_baixa=data_baixa,
                valor_baixa=valor_baixa,
                banco_id=banco_id,
                forma_pagamento=forma_pagamento,
                juros_multa=juros_multa,
                desconto=desconto,
                usuario_id=self.current_user['id'],
                observacoes=observacoes
            ):
                # Atualizar situação do título
                if self.tipo == "pagar":
                    ContaPagar.pagar(
                        self.titulo['id'], data_baixa, valor_baixa,
                        forma_pagamento, banco_id, juros_multa, observacoes
                    )
                else:
                    ContaReceber.receber(
                        self.titulo['id'], data_baixa, valor_baixa,
                        forma_pagamento, banco_id, desconto, observacoes
                    )
                
                # Gerar movimentação bancária
                self.gerar_movimentacao_bancaria(
                    banco_id, data_baixa, valor_baixa, 
                    juros_multa, desconto, forma_pagamento, observacoes
                )
                
                # Lançamentos contábeis serão implementados quando o módulo contabilidade estiver pronto
                
                QMessageBox.information(self, "Sucesso", "Título baixado com sucesso!")
                super().accept()
            else:
                QMessageBox.critical(self, "Erro", "Erro ao baixar título.")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao baixar título: {str(e)}")
    
    def gerar_movimentacao_bancaria(self, banco_id, data_baixa, valor_baixa, 
                                   juros_multa, desconto, forma_pagamento, observacoes):
        """Gera movimentação bancária para a baixa do título"""
        try:
            # Calcular valor total da movimentação
            valor_total = valor_baixa + juros_multa - desconto
            
            # Determinar tipo de movimentação
            if self.tipo == "pagar":
                tipo_movimento = "saida"
                descricao = f"Pagamento de título {self.titulo['id']} - {self.titulo['descricao']}"
            else:
                tipo_movimento = "entrada"
                descricao = f"Recebimento de título {self.titulo['id']} - {self.titulo['descricao']}"
            
            # Adicionar informações extras na descrição
            if juros_multa > 0:
                descricao += f" (Juros/Multa: R$ {juros_multa:.2f})"
            if desconto > 0:
                descricao += f" (Desconto: R$ {desconto:.2f})"
            
            # Criar movimentação bancária
            ConciliacaoBancaria.create(
                banco_id=banco_id,
                data_movimento=data_baixa,
                descricao=descricao,
                valor=valor_total,
                tipo=tipo_movimento,
                documento=f"Título {self.titulo['id']}",
                observacoes=f"Forma: {forma_pagamento}. {observacoes or ''}"
            )
            
        except Exception as e:
            print(f"Erro ao gerar movimentação bancária: {e}")
            # Não falha a baixa se houver erro na movimentação
    
    # Lançamentos contábeis serão implementados quando o módulo contabilidade estiver pronto


class TituloBaixadoDialog(QDialog):
    """Diálogo para visualizar título baixado e cancelar baixa"""
    
    def __init__(self, parent, titulo, tipo, current_user):
        super().__init__(parent)
        self.titulo = titulo
        self.tipo = tipo
        self.current_user = current_user
        self.setWindowTitle(f"Título Baixado - {titulo['id']}")
        self.setFixedSize(600, 500)
        
        self.setup_ui()
        self.load_titulo_data()
    
    def setup_ui(self):
        """Cria a interface do diálogo"""
        layout = QVBoxLayout()
        
        # Informações do título
        info_group = QGroupBox("Informações do Título")
        info_layout = QFormLayout()
        
        self.titulo_id_label = QLabel(str(self.titulo['id']))
        self.descricao_label = QLabel(self.titulo['descricao'])
        self.valor_original_label = QLabel(f"R$ {self.titulo['valor_original']:.2f}")
        self.vencimento_label = QLabel(self.titulo['data_vencimento'])
        self.fornecedor_cliente_label = QLabel(self.titulo.get('fornecedor_cliente', ''))
        self.situacao_label = QLabel(self.titulo['situacao'].replace('_', ' ').title())
        
        info_layout.addRow("ID:", self.titulo_id_label)
        info_layout.addRow("Fornecedor/Cliente:", self.fornecedor_cliente_label)
        info_layout.addRow("Descrição:", self.descricao_label)
        info_layout.addRow("Valor Original:", self.valor_original_label)
        info_layout.addRow("Vencimento:", self.vencimento_label)
        info_layout.addRow("Situação:", self.situacao_label)
        info_group.setLayout(info_layout)
        
        # Informações da baixa
        baixa_group = QGroupBox("Informações da Baixa")
        baixa_layout = QFormLayout()
        
        # Buscar informações da baixa
        baixa_info = self.get_baixa_info()
        
        self.data_baixa_label = QLabel(baixa_info.get('data_baixa', 'N/A'))
        self.valor_baixa_label = QLabel(baixa_info.get('valor_baixa', 'N/A'))
        self.banco_label = QLabel(baixa_info.get('banco_nome', 'N/A'))
        self.forma_pagamento_label = QLabel(baixa_info.get('forma_pagamento', 'N/A'))
        self.observacoes_label = QLabel(baixa_info.get('observacoes', 'N/A'))
        
        baixa_layout.addRow("Data da Baixa:", self.data_baixa_label)
        baixa_layout.addRow("Valor Baixado:", self.valor_baixa_label)
        baixa_layout.addRow("Banco:", self.banco_label)
        baixa_layout.addRow("Forma de Pagamento:", self.forma_pagamento_label)
        baixa_layout.addRow("Observações:", self.observacoes_label)
        baixa_group.setLayout(baixa_layout)
        
        layout.addWidget(info_group)
        layout.addWidget(baixa_group)
        
        # Botões
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        self.cancelar_baixa_button = QPushButton("Cancelar Baixa")
        self.cancelar_baixa_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
            QPushButton:pressed {
                background-color: #b71c1c;
            }
        """)
        self.cancelar_baixa_button.clicked.connect(self.cancelar_baixa)
        
        self.fechar_button = QPushButton("Fechar")
        self.fechar_button.clicked.connect(self.reject)
        
        buttons_layout.addWidget(self.cancelar_baixa_button)
        buttons_layout.addWidget(self.fechar_button)
        
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
    
    def get_baixa_info(self):
        """Busca informações da baixa do título"""
        try:
            from database.db_connection import get_db
            conn = get_db()
            cursor = conn.cursor()
            
            # Buscar baixa do título
            cursor.execute("""
                SELECT bt.*, b.nome as banco_nome
                FROM baixa_titulos bt
                LEFT JOIN bancos b ON bt.banco_id = b.id
                WHERE bt.titulo_id = ? AND bt.tipo_titulo = ?
                ORDER BY bt.data_baixa DESC
                LIMIT 1
            """, (self.titulo['id'], self.tipo))
            
            baixa = cursor.fetchone()
            conn.close()
            
            if baixa:
                return {
                    'data_baixa': baixa['data_baixa'],
                    'valor_baixa': f"R$ {baixa['valor_baixa']:.2f}",
                    'banco_nome': baixa['banco_nome'] or 'N/A',
                    'forma_pagamento': baixa['forma_pagamento'] or 'N/A',
                    'observacoes': baixa['observacoes'] or 'N/A',
                    'banco_id': baixa['banco_id']
                }
            else:
                return {}
                
        except Exception as e:
            print(f"Erro ao buscar informações da baixa: {e}")
            return {}
    
    def cancelar_baixa(self):
        """Cancela a baixa do título"""
        try:
            # Confirmar cancelamento
            reply = QMessageBox.question(
                self, "Confirmar Cancelamento",
                f"Deseja realmente cancelar a baixa do título {self.titulo['id']}?\n\n"
                "Esta ação irá:\n"
                "- Remover a movimentação bancária\n"
                "- Atualizar o saldo do banco\n"
                "- Voltar o título para 'Pendente'\n"
                "- Permitir nova baixa",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return
            
            # Buscar informações da baixa
            baixa_info = self.get_baixa_info()
            if not baixa_info:
                QMessageBox.critical(self, "Erro", "Não foi possível encontrar informações da baixa.")
                return
            
            # Excluir a baixa usando o método do modelo
            from database.db_connection import get_db
            conn = get_db()
            cursor = conn.cursor()
            
            # Buscar ID da baixa
            cursor.execute("""
                SELECT id FROM baixa_titulos 
                WHERE titulo_id = ? AND tipo_titulo = ?
                ORDER BY data_baixa DESC
                LIMIT 1
            """, (self.titulo['id'], self.tipo))
            
            baixa_result = cursor.fetchone()
            if not baixa_result:
                QMessageBox.critical(self, "Erro", "Baixa não encontrada.")
                conn.close()
                return
            
            baixa_id = baixa_result['id']
            conn.close()
            
            # Usar o método delete do modelo BaixaTitulo
            if BaixaTitulo.delete(baixa_id):
                QMessageBox.information(
                    self, "Sucesso", 
                    f"Baixa do título {self.titulo['id']} cancelada com sucesso!\n\n"
                    "O título voltou a aparecer como 'Pendente' e pode ser baixado novamente."
                )
                self.accept()
            else:
                QMessageBox.critical(self, "Erro", "Erro ao cancelar a baixa.")
                
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao cancelar baixa: {str(e)}")
            print(f"Erro ao cancelar baixa: {e}")
    
    def load_titulo_data(self):
        """Carrega dados do título (já carregados no __init__)"""
        pass
