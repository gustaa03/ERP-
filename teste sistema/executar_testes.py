#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXECUTADOR ÚNICO DE TESTES - SISTEMA MINI ERP
Interface gráfica completa para executar e diagnosticar testes
"""

import sys
import os
import subprocess
import threading
import time
import traceback
import gc
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget,
    QPushButton, QTextEdit, QProgressBar, QLabel, QSplitter,
    QListWidget, QListWidgetItem, QTabWidget, QScrollArea,
    QFrame, QGroupBox, QCheckBox, QMessageBox, QComboBox,
    QSpinBox, QGridLayout, QTreeWidget, QTreeWidgetItem,
    QHeaderView, QMenu, QMenuBar, QStatusBar, QToolBar
)
from PySide6.QtCore import QThread, Signal, QTimer, Qt, QSize, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QColor, QPalette, QIcon, QPixmap, QAction

# Adicionar diretório raiz ao path
ROOT_DIR = Path(__file__).parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

class TestResult:
    """Classe para armazenar resultado detalhado de um teste"""
    def __init__(self, name: str):
        self.name = name
        self.status = "pending"  # pending, running, passed, failed, error
        self.output = ""
        self.error = ""
        self.duration = 0.0
        self.details = ""
        self.timestamp = datetime.now()
        self.exit_code = None
        self.test_count = 0
        self.passed_count = 0
        self.failed_count = 0
        self.error_count = 0

class TestExecutorThread(QThread):
    """Thread para executar testes de forma isolada e robusta"""
    
    # Sinais para comunicação
    test_started = Signal(str)
    test_finished = Signal(str, dict)  # nome, resultado completo
    progress_updated = Signal(int, int, str)  # atual, total, status
    all_finished = Signal(dict)
    
    def __init__(self, test_files: List[str], timeout: int = 120, run_individual: bool = False, selected_test: str = ""):
        super().__init__()
        self.test_files = test_files if not run_individual else [selected_test]
        self.timeout = timeout
        self.should_stop = False
        self.results = {}
        self.run_individual = run_individual
        
    def run(self):
        """Executa testes de forma robusta"""
        try:
            total_tests = len(self.test_files)
            
            for i, test_file in enumerate(self.test_files):
                if self.should_stop:
                    break
                    
                # Limpar memória
                gc.collect()
                
                # Sinalizar início
                self.test_started.emit(test_file)
                self.progress_updated.emit(i, total_tests, f"Executando {test_file}")
                
                # Executar teste
                result = self._execute_test(test_file)
                self.results[test_file] = result
                
                # Sinalizar fim
                self.test_finished.emit(test_file, result.__dict__)
                
                # Pausa para não sobrecarregar
                self.msleep(100)
            
            # Finalizar
            self.progress_updated.emit(total_tests, total_tests, "Concluído!")
            self.all_finished.emit({k: v.__dict__ for k, v in self.results.items()})
            
        except Exception as e:
            print(f"Erro na thread: {e}")
            traceback.print_exc()
    
    def _execute_test(self, test_file: str) -> TestResult:
        """Executa um teste individual com análise detalhada"""
        result = TestResult(test_file)
        start_time = time.time()
        
        try:
            # Caminho completo do teste - primeiro tentar no diretório atual
            test_path = Path(test_file)
            if not test_path.exists():
                # Tentar no diretório teste sistema
                test_path = Path("teste sistema") / test_file
            if not test_path.exists():
                result.status = "error"
                result.error = f"Arquivo de teste não encontrado: {test_file}"
                result.duration = time.time() - start_time
                return result
            
            # Determinar diretório de trabalho baseado na localização do teste
            work_dir = str(ROOT_DIR)
            if test_path.parent.name == "teste sistema":
                # Se o teste está em teste sistema, executar de lá
                work_dir = str(test_path.parent)
                test_file_to_run = test_path.name
            else:
                test_file_to_run = str(test_path)
            
            # Executar em subprocess isolado
            process = subprocess.Popen(
                [sys.executable, test_file_to_run],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                cwd=work_dir
            )
            
            # Aguardar com timeout
            stdout, stderr = process.communicate(timeout=self.timeout)
            
            # Calcular duração
            result.duration = time.time() - start_time
            result.exit_code = process.returncode
            result.output = stdout
            result.error = stderr
            
            # Analisar resultado - mais específico
            # unittest pode enviar saída tanto para stdout quanto stderr
            combined_output = stdout + stderr
            
            if process.returncode == 0:
                # Verificar se realmente passou
                if "FAILED" in combined_output or "ERROR" in combined_output:
                    result.status = "failed"
                    result.details = "Teste teve falhas mesmo com exit code 0"
                elif "OK" in combined_output:
                    result.status = "passed"
                    result.details = "Teste executado com sucesso"
                else:
                    result.status = "passed"
                    result.details = "Teste executado com sucesso (sem saída clara)"
            else:
                result.status = "failed"
                result.details = f"Teste falhou com código {process.returncode}"
            
            # Analisar saída para contar testes
            self._analyze_test_output(result)
            
        except subprocess.TimeoutExpired:
            result.status = "error"
            result.error = f"Timeout após {self.timeout}s"
            result.duration = self.timeout
            result.details = "Teste excedeu tempo limite"
            try:
                process.kill()
                process.communicate(timeout=5)
            except:
                pass
                
        except Exception as e:
            result.status = "error"
            result.error = f"Erro ao executar: {str(e)}"
            result.duration = time.time() - start_time
            result.details = f"Erro interno: {type(e).__name__}"
            
        return result
    
    def _analyze_test_output(self, result: TestResult):
        """Analisa saída do teste para extrair informações detalhadas"""
        # unittest geralmente envia saída para stderr
        output = result.output + result.error
        
        # Contar testes executados
        if "Ran " in output:
            try:
                lines = [l for l in output.split('\n') if l.startswith("Ran ")]
                if lines:
                    line = lines[0]
                    # Extrair número de testes: "Ran 10 tests in 0.338s"
                    parts = line.split()
                    if len(parts) >= 2:
                        result.test_count = int(parts[1])
            except:
                result.test_count = 0
        
        # Analisar resultado final
        if "OK" in output and result.exit_code == 0:
            # Teste passou completamente
            result.status = "passed"
            result.passed_count = result.test_count
            result.failed_count = 0
            result.error_count = 0
        elif "FAILED" in output:
            # Teste falhou - analisar detalhes
            result.status = "failed"
            try:
                import re
                # Padrões possíveis:
                # "FAILED (failures=2, errors=1)"
                # "FAILED (failures=2)"  
                # "FAILED (errors=1)"
                pattern = r"FAILED \((?:failures=(\d+))?(?:, )?(?:errors=(\d+))?\)"
                match = re.search(pattern, output)
                if match:
                    failures = int(match.group(1) or 0)
                    errors = int(match.group(2) or 0)
                    result.failed_count = failures
                    result.error_count = errors
                    result.passed_count = max(0, result.test_count - failures - errors)
                else:
                    # Fallback se não conseguir extrair números
                    result.failed_count = 1
                    result.error_count = 0
                    result.passed_count = max(0, result.test_count - 1)
            except:
                result.failed_count = 1
                result.error_count = 0
                result.passed_count = max(0, result.test_count - 1)
        else:
            # Outros casos (erros, etc.)
            if result.status == "passed":
                result.passed_count = result.test_count
                result.failed_count = 0
                result.error_count = 0
            else:
                result.passed_count = 0
                result.failed_count = 0
                result.error_count = result.test_count if result.test_count > 0 else 1
    
    def stop(self):
        """Para a execução"""
        self.should_stop = True

class TestDetailWidget(QWidget):
    """Widget para mostrar detalhes completos de um teste"""
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Cabeçalho com status
        self.header_frame = QFrame()
        self.header_frame.setStyleSheet("QFrame { background-color: #f0f0f0; border-radius: 5px; padding: 10px; }")
        header_layout = QHBoxLayout(self.header_frame)
        
        self.status_label = QLabel("📋 Selecione um teste")
        self.status_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        header_layout.addWidget(self.status_label)
        
        header_layout.addStretch()
        
        self.info_label = QLabel("")
        self.info_label.setFont(QFont("Arial", 10))
        header_layout.addWidget(self.info_label)
        
        layout.addWidget(self.header_frame)
        
        # Abas com informações
        self.tab_widget = QTabWidget()
        
        # Aba Resumo
        self.summary_widget = QWidget()
        summary_layout = QVBoxLayout(self.summary_widget)
        
        self.summary_text = QTextEdit()
        self.summary_text.setFont(QFont("Arial", 10))
        self.summary_text.setReadOnly(True)
        self.summary_text.setMaximumHeight(150)
        summary_layout.addWidget(QLabel("📊 Resumo do Teste:"))
        summary_layout.addWidget(self.summary_text)
        
        self.tab_widget.addTab(self.summary_widget, "📊 Resumo")
        
        # Aba Saída
        self.output_text = QTextEdit()
        self.output_text.setFont(QFont("Consolas", 9))
        self.output_text.setReadOnly(True)
        self.tab_widget.addTab(self.output_text, "📄 Saída")
        
        # Aba Erros
        self.error_text = QTextEdit()
        self.error_text.setFont(QFont("Consolas", 9))
        self.error_text.setReadOnly(True)
        self.error_text.setStyleSheet("QTextEdit { background-color: #fff5f5; }")
        self.tab_widget.addTab(self.error_text, "❌ Erros")
        
        # Aba Análise
        self.analysis_text = QTextEdit()
        self.analysis_text.setFont(QFont("Arial", 9))
        self.analysis_text.setReadOnly(True)
        self.analysis_text.setStyleSheet("QTextEdit { background-color: #f5f5ff; }")
        self.tab_widget.addTab(self.analysis_text, "🔍 Análise")
        
        layout.addWidget(self.tab_widget)
        
    def update_details(self, result_dict: dict):
        """Atualiza detalhes com resultado do teste"""
        name = result_dict.get('name', 'Desconhecido')
        status = result_dict.get('status', 'pending')
        duration = result_dict.get('duration', 0)
        output = result_dict.get('output', '')
        error = result_dict.get('error', '')
        test_count = result_dict.get('test_count', 0)
        passed_count = result_dict.get('passed_count', 0)
        failed_count = result_dict.get('failed_count', 0)
        error_count = result_dict.get('error_count', 0)
        
        # Atualizar cabeçalho
        status_icons = {
            "pending": "⏳",
            "running": "🔄",
            "passed": "✅",
            "failed": "❌",
            "error": "⚠️"
        }
        
        status_colors = {
            "pending": "#888888",
            "running": "#0066cc",
            "passed": "#00aa00",
            "failed": "#cc0000",
            "error": "#ff8800"
        }
        
        icon = status_icons.get(status, "❓")
        color = status_colors.get(status, "#000000")
        
        self.status_label.setText(f'{icon} {name}')
        self.status_label.setStyleSheet(f"color: {color}; font-weight: bold;")
        
        self.info_label.setText(f"⏱️ {duration:.2f}s | 📊 {test_count} testes")
        
        # Atualizar resumo
        if test_count > 0:
            success_rate = (passed_count / test_count * 100) if test_count > 0 else 0
            summary = f"""🎯 STATUS: {status.upper()}
📊 ESTATÍSTICAS:
   • Total de testes: {test_count}
   • ✅ Passaram: {passed_count}
   • ❌ Falharam: {failed_count}
   • ⚠️ Erros: {error_count}
   • 📈 Taxa de sucesso: {success_rate:.1f}%

⏱️ PERFORMANCE:
   • Duração: {duration:.2f} segundos
   • Média por teste: {(duration/test_count):.3f}s

🔧 CÓDIGO DE SAÍDA: {result_dict.get('exit_code', 'N/A')}"""
        else:
            summary = f"""🎯 STATUS: {status.upper()}
⏱️ Duração: {duration:.2f} segundos
🔧 Código de saída: {result_dict.get('exit_code', 'N/A')}
📝 Detalhes: {result_dict.get('details', 'Nenhum detalhe disponível')}"""
        
        self.summary_text.setPlainText(summary)
        
        # Atualizar saída
        self.output_text.setPlainText(output or "Nenhuma saída disponível")
        
        # Atualizar erros
        self.error_text.setPlainText(error or "Nenhum erro reportado")
        if error:
            self.tab_widget.setCurrentIndex(2)  # Focar na aba de erros
        
        # Análise automática
        analysis = self._generate_analysis(result_dict)
        self.analysis_text.setPlainText(analysis)
    
    def _generate_analysis(self, result_dict: dict) -> str:
        """Gera análise automática do teste"""
        analysis = "🔍 ANÁLISE AUTOMÁTICA\n" + "="*50 + "\n\n"
        
        status = result_dict.get('status', 'pending')
        error = result_dict.get('error', '')
        output = result_dict.get('output', '')
        
        if status == "passed":
            analysis += "✅ RESULTADO: Teste passou com sucesso!\n\n"
            analysis += "🎯 RECOMENDAÇÕES:\n"
            analysis += "   • Teste está funcionando corretamente\n"
            analysis += "   • Nenhuma ação necessária\n"
            
        elif status == "failed":
            analysis += "❌ RESULTADO: Teste falhou\n\n"
            analysis += "🔍 PROBLEMAS IDENTIFICADOS:\n"
            
            # Analisar tipos de erro comuns
            if "ImportError" in error:
                analysis += "   • ❌ Erro de importação - módulo não encontrado\n"
                analysis += "   • 🔧 Verificar se todos os arquivos existem\n"
            
            if "AttributeError" in error:
                analysis += "   • ❌ Erro de atributo - método/propriedade não existe\n"
                analysis += "   • 🔧 Verificar nomes de métodos e classes\n"
            
            if "AssertionError" in error:
                analysis += "   • ❌ Falha em assertion - resultado não esperado\n"
                analysis += "   • 🔧 Verificar lógica do teste e dados\n"
            
            if "sqlite3" in error:
                analysis += "   • ❌ Erro de banco de dados\n"
                analysis += "   • 🔧 Verificar conexão e schema do banco\n"
            
            if "ResourceWarning" in error:
                analysis += "   • ⚠️ Aviso de recurso não fechado\n"
                analysis += "   • 🔧 Verificar fechamento de arquivos/conexões\n"
                
        elif status == "error":
            analysis += "⚠️ RESULTADO: Erro na execução\n\n"
            analysis += "🔍 PROBLEMAS IDENTIFICADOS:\n"
            
            if "Timeout" in error:
                analysis += "   • ⏰ Teste excedeu tempo limite\n"
                analysis += "   • 🔧 Otimizar performance ou aumentar timeout\n"
            else:
                analysis += "   • ❌ Erro interno no executor de testes\n"
                analysis += "   • 🔧 Verificar sintaxe e estrutura do arquivo\n"
        
        # Estatísticas de saída
        if output:
            lines = len(output.splitlines())
            analysis += f"\n📊 ESTATÍSTICAS DA SAÍDA:\n"
            analysis += f"   • Linhas de saída: {lines}\n"
            analysis += f"   • Tamanho: {len(output)} caracteres\n"
        
        if error:
            error_lines = len(error.splitlines())
            analysis += f"\n📊 ESTATÍSTICAS DE ERRO:\n"
            analysis += f"   • Linhas de erro: {error_lines}\n"
            analysis += f"   • Tamanho: {len(error)} caracteres\n"
        
        return analysis

class TestListWidget(QTreeWidget):
    """Widget de árvore para listar testes com status"""
    
    test_selected = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.results = {}
        
    def setup_ui(self):
        self.setHeaderLabels(["📋 Teste", "🎯 Status", "⏱️ Tempo", "📊 Resultado"])
        self.setRootIsDecorated(False)
        self.setAlternatingRowColors(True)
        
        # Configurar colunas
        header = self.header()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        
        self.itemClicked.connect(self._on_item_clicked)
        
    def _on_item_clicked(self, item, column):
        """Emite sinal quando teste é selecionado"""
        test_name = item.text(0).split(' - ')[0]
        self.test_selected.emit(test_name)
        
    def add_test(self, test_name: str):
        """Adiciona teste à lista"""
        item = QTreeWidgetItem([test_name, "⏳ Pendente", "0.0s", "0/0"])
        item.setForeground(1, QColor(128, 128, 128))
        self.addTopLevelItem(item)
        
    def update_test_status(self, test_name: str, result_dict: dict):
        """Atualiza status visual do teste"""
        status = result_dict.get('status', 'pending')
        duration = result_dict.get('duration', 0)
        test_count = result_dict.get('test_count', 0)
        passed_count = result_dict.get('passed_count', 0)
        
        status_display = {
            "pending": "⏳ Pendente",
            "running": "🔄 Executando",
            "passed": "✅ Passou",
            "failed": "❌ Falhou", 
            "error": "⚠️ Erro"
        }
        
        colors = {
            "pending": QColor(128, 128, 128),
            "running": QColor(0, 0, 255),
            "passed": QColor(0, 128, 0),
            "failed": QColor(255, 0, 0),
            "error": QColor(255, 165, 0)
        }
        
        # Encontrar item e atualizar
        for i in range(self.topLevelItemCount()):
            item = self.topLevelItem(i)
            if item.text(0) == test_name:
                item.setText(1, status_display.get(status, "❓ Desconhecido"))
                item.setText(2, f"{duration:.2f}s")
                item.setText(3, f"{passed_count}/{test_count}")
                
                # Colorir baseado no status
                color = colors.get(status, QColor(0, 0, 0))
                for col in range(4):
                    item.setForeground(col, color)
                break

class ExecutadorTestes(QMainWindow):
    """Janela principal do executador de testes"""
    
    def __init__(self):
        super().__init__()
        self.test_thread = None
        self.results = {}
        self.test_files = [
            "test_sistema_completo.py",
            "test_clientes.py", 
            "test_fornecedores.py",
            "test_estoque.py",
            "test_contas_pagar.py",
            "test_contas_receber.py",
            "test_dashboard.py",
            "test_contabilidade.py",
            "test_bancos.py",
            "test_conciliacao_bancaria.py", 
            "test_relatorios_financeiros.py",
            "test_error_handler.py",
            "test_validations.py",
            "test_database_robustness.py"
        ]
        
        self.setup_ui()
        self.setup_connections()
        self.populate_test_list()
        
    def setup_ui(self):
        """Configura interface do usuário"""
        self.setWindowTitle("🧪 Executador de Testes - Mini ERP")
        self.setGeometry(100, 100, 1600, 1000)
        
        # Menu bar
        self.create_menu_bar()
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Pronto para executar testes")
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QHBoxLayout(central_widget)
        
        # Painel esquerdo - controles e lista
        left_panel = self.create_left_panel()
        
        # Painel direito - detalhes
        right_panel = self.create_right_panel()
        
        # Splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([500, 1100])
        
        main_layout.addWidget(splitter)
        
    def create_menu_bar(self):
        """Cria barra de menu"""
        menubar = self.menuBar()
        
        # Menu Arquivo
        file_menu = menubar.addMenu("📁 Arquivo")
        
        refresh_action = QAction("🔄 Atualizar Lista", self)
        refresh_action.triggered.connect(self.refresh_test_list)
        file_menu.addAction(refresh_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("🚪 Sair", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Menu Testes
        test_menu = menubar.addMenu("🧪 Testes")
        
        run_all_action = QAction("▶️ Executar Todos", self)
        run_all_action.triggered.connect(self.run_all_tests)
        test_menu.addAction(run_all_action)
        
        stop_action = QAction("⏹️ Parar", self)
        stop_action.triggered.connect(self.stop_tests)
        test_menu.addAction(stop_action)
        
        # Menu Ajuda
        help_menu = menubar.addMenu("❓ Ajuda")
        
        about_action = QAction("ℹ️ Sobre", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
    def create_left_panel(self) -> QWidget:
        """Cria painel esquerdo"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Título
        title = QLabel("🧪 Executador de Testes")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #2c3e50; margin: 10px;")
        layout.addWidget(title)
        
        # Controles
        controls_group = QGroupBox("⚙️ Controles")
        controls_layout = QVBoxLayout(controls_group)
        
        # Botões principais
        btn_layout = QHBoxLayout()
        
        self.run_all_btn = QPushButton("▶️ Executar Todos")
        self.run_all_btn.setMinimumHeight(40)
        self.run_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        btn_layout.addWidget(self.run_all_btn)
        
        self.run_selected_btn = QPushButton("🎯 Executar Selecionado")
        self.run_selected_btn.setMinimumHeight(40)
        self.run_selected_btn.setEnabled(False)
        self.run_selected_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        btn_layout.addWidget(self.run_selected_btn)
        
        controls_layout.addLayout(btn_layout)
        
        self.stop_btn = QPushButton("⏹️ Parar Execução")
        self.stop_btn.setMinimumHeight(35)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        controls_layout.addWidget(self.stop_btn)
        
        # Configurações
        config_frame = QFrame()
        config_layout = QGridLayout(config_frame)
        
        config_layout.addWidget(QLabel("⏱️ Timeout (s):"), 0, 0)
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(30, 600)
        self.timeout_spin.setValue(120)
        config_layout.addWidget(self.timeout_spin, 0, 1)
        
        controls_layout.addWidget(config_frame)
        layout.addWidget(controls_group)
        
        # Progresso
        progress_group = QGroupBox("📊 Progresso")
        progress_layout = QVBoxLayout(progress_group)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimumHeight(30)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                text-align: center;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background-color: #27ae60;
                border-radius: 6px;
            }
        """)
        progress_layout.addWidget(self.progress_bar)
        
        self.progress_label = QLabel("Aguardando execução...")
        self.progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        progress_layout.addWidget(self.progress_label)
        
        layout.addWidget(progress_group)
        
        # Lista de testes
        tests_group = QGroupBox("📋 Lista de Testes")
        tests_layout = QVBoxLayout(tests_group)
        
        self.test_list = TestListWidget()
        tests_layout.addWidget(self.test_list)
        
        layout.addWidget(tests_group)
        
        # Estatísticas
        stats_group = QGroupBox("📈 Estatísticas")
        stats_layout = QVBoxLayout(stats_group)
        
        self.stats_label = QLabel("Aguardando execução...")
        self.stats_label.setWordWrap(True)
        stats_layout.addWidget(self.stats_label)
        
        layout.addWidget(stats_group)
        
        return panel
        
    def create_right_panel(self) -> QWidget:
        """Cria painel direito"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Título
        title = QLabel("📋 Detalhes e Diagnóstico")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #2c3e50; margin: 10px;")
        layout.addWidget(title)
        
        # Widget de detalhes
        self.detail_widget = TestDetailWidget()
        layout.addWidget(self.detail_widget)
        
        return panel
        
    def setup_connections(self):
        """Configura conexões de sinais"""
        self.run_all_btn.clicked.connect(self.run_all_tests)
        self.run_selected_btn.clicked.connect(self.run_selected_test)
        self.stop_btn.clicked.connect(self.stop_tests)
        self.test_list.test_selected.connect(self.on_test_selected)
        
    def populate_test_list(self):
        """Popula lista de testes"""
        for test_file in self.test_files:
            self.test_list.add_test(test_file)
            
    def refresh_test_list(self):
        """Atualiza lista de testes"""
        self.test_list.clear()
        self.populate_test_list()
        self.status_bar.showMessage("Lista de testes atualizada")
        
    def run_all_tests(self):
        """Executa todos os testes"""
        if self.test_thread and self.test_thread.isRunning():
            QMessageBox.warning(self, "Aviso", "Testes já estão sendo executados!")
            return
            
        self._start_test_execution(False)
        
    def run_selected_test(self):
        """Executa teste selecionado"""
        selected_items = self.test_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Aviso", "Selecione um teste para executar!")
            return
            
        selected_test = selected_items[0].text(0)
        self._start_test_execution(True, selected_test)
        
    def _start_test_execution(self, individual: bool = False, selected_test: str = ""):
        """Inicia execução dos testes"""
        # Resetar interface
        self.results = {}
        if not individual:
            self.progress_bar.setValue(0)
            self.progress_bar.setMaximum(len(self.test_files))
        else:
            self.progress_bar.setValue(0)
            self.progress_bar.setMaximum(1)
        
        # Configurar botões
        self.run_all_btn.setEnabled(False)
        self.run_selected_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
        # Criar thread
        timeout = self.timeout_spin.value()
        self.test_thread = TestExecutorThread(
            self.test_files, 
            timeout, 
            individual, 
            selected_test
        )
        
        # Conectar sinais
        self.test_thread.test_started.connect(self.on_test_started)
        self.test_thread.test_finished.connect(self.on_test_finished)
        self.test_thread.progress_updated.connect(self.on_progress_updated)
        self.test_thread.all_finished.connect(self.on_all_finished)
        
        self.test_thread.start()
        
    def stop_tests(self):
        """Para execução dos testes"""
        if self.test_thread and self.test_thread.isRunning():
            self.test_thread.stop()
            self.test_thread.wait(5000)
            
        self._reset_ui()
        self.status_bar.showMessage("Execução interrompida pelo usuário")
        
    def _reset_ui(self):
        """Reseta interface após execução"""
        self.run_all_btn.setEnabled(True)
        self.run_selected_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        
    def on_test_started(self, test_name: str):
        """Chamado quando teste inicia"""
        # Criar resultado temporário
        temp_result = {"status": "running", "duration": 0, "test_count": 0, "passed_count": 0}
        self.test_list.update_test_status(test_name, temp_result)
        self.status_bar.showMessage(f"Executando: {test_name}")
        
    def on_test_finished(self, test_name: str, result_dict: dict):
        """Chamado quando teste termina"""
        self.results[test_name] = result_dict
        self.test_list.update_test_status(test_name, result_dict)
        
        status = result_dict.get('status', 'unknown')
        self.status_bar.showMessage(f"Concluído: {test_name} - {status}")
        
    def on_progress_updated(self, current: int, total: int, status: str):
        """Atualiza progresso"""
        self.progress_bar.setValue(current)
        percentage = (current / total * 100) if total > 0 else 0
        self.progress_label.setText(f"{status} - {current}/{total} ({percentage:.1f}%)")
        
    def on_all_finished(self, results: dict):
        """Chamado quando todos os testes terminam"""
        self.results = results
        self._reset_ui()
        
        # Calcular estatísticas
        total = len(results)
        passed = sum(1 for r in results.values() if r.get('status') == 'passed')
        failed = sum(1 for r in results.values() if r.get('status') == 'failed')
        errors = sum(1 for r in results.values() if r.get('status') == 'error')
        
        # Atualizar estatísticas
        stats_text = f"""📊 ESTATÍSTICAS FINAIS:

✅ Passou: {passed} testes
❌ Falhou: {failed} testes  
⚠️ Erro: {errors} testes
📈 Taxa de sucesso: {(passed/total*100):.1f}%

🎯 Total executado: {total}"""
        
        self.stats_label.setText(stats_text)
        
        # Mostrar resumo
        self.status_bar.showMessage(f"✅ Concluído! {passed}/{total} testes passaram ({(passed/total*100):.1f}%)")
        
        # Popup com resultado
        QMessageBox.information(
            self, 
            "Execução Concluída",
            f"🎉 Testes finalizados!\n\n"
            f"✅ {passed} passaram\n"
            f"❌ {failed} falharam\n"
            f"⚠️ {errors} com erro\n\n"
            f"📈 Taxa de sucesso: {(passed/total*100):.1f}%"
        )
        
    def on_test_selected(self, test_name: str):
        """Chamado quando teste é selecionado"""
        self.run_selected_btn.setEnabled(True)
        
        if test_name in self.results:
            self.detail_widget.update_details(self.results[test_name])
        else:
            # Resultado vazio para teste não executado
            empty_result = {
                'name': test_name,
                'status': 'pending',
                'duration': 0,
                'output': '',
                'error': '',
                'test_count': 0,
                'passed_count': 0,
                'failed_count': 0,
                'error_count': 0,
                'details': 'Teste não executado ainda'
            }
            self.detail_widget.update_details(empty_result)
            
    def show_about(self):
        """Mostra diálogo sobre"""
        QMessageBox.about(
            self,
            "Sobre o Executador de Testes",
            """🧪 <b>Executador de Testes - Mini ERP</b><br><br>
            
            <b>Versão:</b> 1.0<br>
            <b>Descrição:</b> Interface gráfica completa para executar e diagnosticar testes do sistema Mini ERP<br><br>
            
            <b>Funcionalidades:</b><br>
            • Execução de todos os testes ou individuais<br>
            • Análise detalhada de erros e saídas<br>
            • Estatísticas completas de execução<br>
            • Interface intuitiva e responsiva<br><br>
            
            <b>Desenvolvido para:</b> Sistema Mini ERP<br>
            <b>Tecnologia:</b> Python 3.11+ com PySide6
            """
        )
        
    def closeEvent(self, event):
        """Trata fechamento da janela"""
        if self.test_thread and self.test_thread.isRunning():
            reply = QMessageBox.question(
                self, 
                "Confirmar Fechamento",
                "Testes estão sendo executados. Deseja parar e fechar?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.stop_tests()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

def main():
    """Função principal"""
    app = QApplication(sys.argv)
    
    # Configurar aplicação
    app.setApplicationName("Executador de Testes - Mini ERP")
    app.setApplicationVersion("1.0")
    
    # Estilo da aplicação
    app.setStyleSheet("""
        QMainWindow {
            background-color: #ecf0f1;
        }
        QGroupBox {
            font-weight: bold;
            border: 2px solid #bdc3c7;
            border-radius: 8px;
            margin-top: 10px;
            padding-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }
    """)
    
    # Criar e mostrar janela
    window = ExecutadorTestes()
    window.show()
    
    # Executar aplicação
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
