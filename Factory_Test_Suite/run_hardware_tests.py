#!/usr/bin/env python3
"""
Factory Test Runner

A simplified UI for running hardware tests on devices.
"""
import os
import sys
import time
import json
import logging
import glob
from datetime import datetime
from typing import Dict, List, Any, Optional

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QPushButton, QLabel, QLineEdit,
    QFileDialog, QMenuBar, QMenu, QAction, QMessageBox, QDialog,
    QListWidget, QListWidgetItem, QHeaderView, QStatusBar
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal

from src.test_framework.simple_test import TestRegistry, TestRunner
from src.tests.basic_tests import *

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HardwareTestRunner(TestRunner):
    """Enhanced test runner for hardware tests"""
    
    def __init__(self):
        """Initialize the test runner"""
        super().__init__()
    
    def run_test(self, test_name: str, **kwargs):
        """Run a single test with proper error handling"""
        if test_name not in self.tests:
            return {"value": None, "status": "FAIL", "message": f"Test '{test_name}' not found"}
        
        test_info = self.tests[test_name]
        test_func = test_info['function']  # Use the correct key
        
        start_time = time.time()
        try:
            result = test_func(**kwargs)
            if not isinstance(result, dict):
                result = {"value": result, "status": "PASS"}
            
            # Add execution time
            result['execution_time'] = time.time() - start_time
            
            # Handle verification needed
            if test_info.get('manual_verification') and result.get('status') != 'MANUAL_VERIFY':
                if 'verification_instructions' not in result:
                    result['verification_instructions'] = f"Verify {test_info.get('description', test_name)}"
                if 'verification_question' not in result:
                    result['verification_question'] = "Is the test result acceptable?"
                result['status'] = 'MANUAL_VERIFY'
            
            return result
        except Exception as e:
            logger.exception(f"Error running test {test_name}: {e}")
            return {
                "value": None, 
                "status": "FAIL", 
                "message": f"Error: {str(e)}",
                "execution_time": time.time() - start_time
            }
    
    def get_test_info(self, test_name: str):
        """Get information about a test"""
        if test_name not in self.tests:
            return None
        
        test_info = self.tests[test_name]
        
        # Extract limits and other metadata
        limits = test_info.get('limits', {})
        operator = test_info.get('operator', '==')
        description = test_info.get('description', test_name)
        
        return {
            'name': test_name,
            'description': description,
            'limits': limits,
            'operator': operator
        }

class TestWorker(QThread):
    """Worker thread for running test sequences"""
    progress_signal = pyqtSignal(str, dict)
    completed_signal = pyqtSignal(dict)
    error_signal = pyqtSignal(str)
    
    def __init__(self, sequence=None, serial_number=None):
        super().__init__()
        self.sequence = sequence
        self.serial_number = serial_number
        self.runner = HardwareTestRunner()
    
    def run(self):
        """Run the test sequence"""
        if not self.sequence:
            self.error_signal.emit("No test sequence specified")
            return
        
        try:
            # Run each test in the sequence
            results = {}
            for test_name in self.sequence:
                # Pass the serial number to each test
                result = self.runner.run_test(test_name, 
                                             serial_number=self.serial_number,
                                             dut_id='DUT1')  # Default to first device
                
                results[test_name] = result
                self.progress_signal.emit(test_name, result)
                
                # Pause for manual verification if needed
                if result.get('status') == 'MANUAL_VERIFY':
                    # The UI will handle this and resume when ready
                    time.sleep(0.1)  # Small delay
                    
            self.completed_signal.emit(results)
        except Exception as e:
            logger.exception(f"Error running test sequence: {e}")
            self.error_signal.emit(str(e))

class SequenceDialog(QDialog):
    """Dialog for selecting a test sequence"""
    def __init__(self, available_sequences, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Test Sequence")
        self.resize(400, 300)
        
        self.available_sequences = available_sequences
        self.selected_sequence = None
        
        # Create layout
        layout = QVBoxLayout()
        
        # Create list widget for sequences
        self.sequence_list = QListWidget()
        for sequence_name in sorted(available_sequences.keys()):
            item = QListWidgetItem(sequence_name)
            self.sequence_list.addItem(item)
        
        layout.addWidget(QLabel("Available Test Sequences:"))
        layout.addWidget(self.sequence_list)
        
        # Create buttons
        button_layout = QHBoxLayout()
        select_button = QPushButton("Select")
        cancel_button = QPushButton("Cancel")
        
        select_button.clicked.connect(self.accept)
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(select_button)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def accept(self):
        """Handle dialog acceptance"""
        current_item = self.sequence_list.currentItem()
        if current_item:
            self.selected_sequence = current_item.text()
            super().accept()
        else:
            QMessageBox.warning(self, "Warning", "Please select a sequence")

class FactoryTestApp(QMainWindow):
    """Main window for the Factory Test application"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Factory Test Runner")
        self.resize(1000, 700)
        
        # Current test sequence and results
        self.current_sequence = None
        self.current_sequence_name = None
        self.sequence_path = None
        self.current_results = {}
        self.available_sequences = {}
        
        # Create the UI
        self.setup_ui()
        self.load_available_sequences()
        
        logger.info("Factory Test Runner initialized")
    
    def setup_ui(self):
        """Set up the user interface"""
        # Create central widget and main layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        
        # Create menu bar
        self.menu_bar = QMenuBar()
        self.setMenuBar(self.menu_bar)
        
        # Create Settings menu
        self.settings_menu = self.menu_bar.addMenu("Settings")
        self.select_sequence_action = QAction("Select Test Sequence", self)
        self.select_sequence_action.triggered.connect(self.show_sequence_dialog)
        self.settings_menu.addAction(self.select_sequence_action)
        
        # Create header section
        header_layout = QHBoxLayout()
        
        # Add sequence information
        self.sequence_label = QLabel("No sequence selected")
        header_layout.addWidget(self.sequence_label)
        
        header_layout.addStretch(1)
        
        # Create serial number input
        serial_layout = QHBoxLayout()
        serial_layout.addWidget(QLabel("DUT Serial Number:"))
        self.serial_input = QLineEdit()
        self.serial_input.setPlaceholderText("Enter serial number")
        serial_layout.addWidget(self.serial_input)
        
        # Create Run button
        self.start_button = QPushButton("Run Test Sequence")
        self.start_button.clicked.connect(self.start_test_sequence)
        serial_layout.addWidget(self.start_button)
        
        header_layout.addLayout(serial_layout)
        self.main_layout.addLayout(header_layout)
        
        # Create the table for displaying test status
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(3)
        self.results_table.setHorizontalHeaderLabels(["Test", "Value", "Status"])
        self.results_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.results_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.main_layout.addWidget(self.results_table)
        
        # Add status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_label = QLabel("Ready")
        self.status_bar.addWidget(self.status_label)
    
    def load_available_sequences(self):
        """Load available test sequences from the sequences directory"""
        sequence_files = glob.glob("sequences/*.json")
        
        if not sequence_files:
            self.status_label.setText("No test sequences found in sequences/ directory")
            return
        
        for file_path in sequence_files:
            try:
                with open(file_path, 'r') as f:
                    sequence_data = json.load(f)
                sequence_name = os.path.basename(file_path).replace('.json', '')
                self.available_sequences[sequence_name] = sequence_data
            except Exception as e:
                logger.error(f"Error loading sequence {file_path}: {e}")
        
        self.status_label.setText(f"Loaded {len(self.available_sequences)} test sequences")
    
    def show_sequence_dialog(self):
        """Show the sequence selection dialog"""
        dialog = SequenceDialog(self.available_sequences, self)
        if dialog.exec_():
            sequence_name = dialog.selected_sequence
            self.load_selected_sequence(sequence_name)
    
    def load_selected_sequence(self, sequence_name):
        """Load the selected test sequence"""
        if not sequence_name:
            QMessageBox.warning(self, "Warning", "Please select a sequence")
            return
        
        if sequence_name in self.available_sequences:
            self.current_sequence = self.available_sequences[sequence_name]
            self.current_sequence_name = sequence_name
            self.sequence_path = f"sequences/{sequence_name}.json"
            self.current_results = {}
            
            # Create test runner to get test info
            runner = HardwareTestRunner()
            
            # Update sequence info display
            self.sequence_label.setText(f"Sequence: {sequence_name}")
            
            # Populate the results table
            self.results_table.setRowCount(len(self.current_sequence))
            
            for i, test_name in enumerate(self.current_sequence):
                # Test name
                name_item = QTableWidgetItem(test_name)
                self.results_table.setItem(i, 0, name_item)
                
                # Get test info
                test_info = runner.get_test_info(test_name)
                description = test_info.get('description', '') if test_info else ''
                limits = test_info.get('limits', {}) if test_info else {}
                
                # Add test info to tooltip
                tooltip = f"Description: {description}\n"
                if limits:
                    tooltip += f"Limits: LSL={limits.get('LSL', 'N/A')}, USL={limits.get('USL', 'N/A')}"
                name_item.setToolTip(tooltip)
                
                # Initial value and status
                self.results_table.setItem(i, 1, QTableWidgetItem(""))
                status_item = QTableWidgetItem("Not run")
                self.results_table.setItem(i, 2, status_item)
            
            self.status_label.setText(f"Loaded sequence: {sequence_name}")
        else:
            QMessageBox.warning(self, "Warning", f"Sequence '{sequence_name}' not found")
    
    def start_test_sequence(self):
        """Start running the test sequence"""
        if not self.current_sequence:
            QMessageBox.warning(self, "Warning", "Please load a test sequence first")
            return
        
        serial_number = self.serial_input.text()
        if not serial_number:
            QMessageBox.warning(self, "Warning", "Please enter a DUT serial number")
            return
        
        # Disable UI elements during test
        self.start_button.setEnabled(False)
        self.serial_input.setEnabled(False)
        
        # Clear previous results
        self.current_results = {}
        self.update_results_table()
        
        # Create and start worker thread
        self.status_label.setText(f"Running test sequence for DUT: {serial_number}")
        self.worker = TestWorker(sequence=self.current_sequence, serial_number=serial_number)
        self.worker.progress_signal.connect(self.update_test_progress)
        self.worker.completed_signal.connect(self.test_sequence_completed)
        self.worker.error_signal.connect(self.handle_test_error)
        self.worker.start()
    
    def update_test_progress(self, test_name, result):
        """Update progress as tests are completed"""
        self.current_results[test_name] = result
        self.update_results_table()
        
        status = result.get('status', 'UNKNOWN')
        if status == 'MANUAL_VERIFY':
            # Show verification dialog
            instructions = result.get('verification_instructions', '')
            question = result.get('verification_question', 'Is this acceptable?')
            
            verification_dialog = QMessageBox(self)
            verification_dialog.setWindowTitle("Manual Verification Required")
            verification_dialog.setText(instructions)
            verification_dialog.setInformativeText(question)
            verification_dialog.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
            verification_dialog.setDefaultButton(QMessageBox.Yes)
            
            if verification_dialog.exec_() == QMessageBox.Yes:
                # Update the result
                result['status'] = 'PASS'
                result['manual_verification'] = True
            else:
                result['status'] = 'FAIL'
                result['manual_verification'] = False
                result['message'] = "Verification failed"
            
            # Update the display
            self.update_results_table()
    
    def test_sequence_completed(self, results):
        """Handle test sequence completion"""
        self.current_results.update(results)
        self.update_results_table()
        
        # Count passes and fails
        passes = sum(1 for result in results.values() if result.get('status') == 'PASS')
        fails = sum(1 for result in results.values() if result.get('status') == 'FAIL')
        
        # Update status and re-enable UI
        self.status_label.setText(f"Test sequence completed: {passes} passed, {fails} failed")
        self.start_button.setEnabled(True)
        self.serial_input.setEnabled(True)
        self.serial_input.clear()
        
        # Generate report file
        self.save_test_report(results)
    
    def handle_test_error(self, error_msg):
        """Handle errors during test execution"""
        QMessageBox.critical(self, "Error", f"Test sequence error: {error_msg}")
        
        # Re-enable UI
        self.start_button.setEnabled(True)
        self.serial_input.setEnabled(True)
        
        self.status_label.setText(f"Error: {error_msg}")
    
    def update_results_table(self):
        """Update the results table with current results"""
        self.results_table.setRowCount(len(self.current_results))
        
        for row, (test_name, result) in enumerate(self.current_results.items()):
            # Test name
            name_item = QTableWidgetItem(test_name)
            self.results_table.setItem(row, 0, name_item)
            
            # Value - could be complex, so convert to string
            value = result.get('value', 'N/A')
            if isinstance(value, dict):
                if 'summary' in value:
                    value = value['summary']
                else:
                    value = str(value)
            elif isinstance(value, list):
                value = ', '.join(map(str, value))
            
            value_item = QTableWidgetItem(str(value))
            self.results_table.setItem(row, 1, value_item)
            
            # Status with color coding
            status = result.get('status', 'UNKNOWN')
            status_item = QTableWidgetItem(status)
            
            if status == 'PASS':
                status_item.setBackground(Qt.green)
            elif status == 'FAIL':
                status_item.setBackground(Qt.red)
            elif status == 'WARNING':
                status_item.setBackground(Qt.yellow)
            self.results_table.setItem(row, 2, status_item)
    
    def save_test_report(self, results):
        """Save test results to a report file"""
        serial_number = self.serial_input.text()
        sequence_name = os.path.basename(self.sequence_path).replace('.json', '') if self.sequence_path else "Unknown_Sequence"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create test_results directory if it doesn't exist
        os.makedirs("test_results", exist_ok=True)
        
        # Create report filename
        report_file = f"test_results/{sequence_name}_{serial_number}_{timestamp}.json"
        
        # Prepare report data
        report_data = {
            "serial_number": serial_number,
            "sequence_name": sequence_name,
            "timestamp": timestamp,
            "results": results
        }
        
        # Save to file
        try:
            with open(report_file, 'w') as f:
                json.dump(report_data, f, indent=2)
            self.status_label.setText(f"Results saved to {report_file}")
        except Exception as e:
            logger.error(f"Error saving report: {e}")
            self.status_label.setText(f"Error saving report: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FactoryTestApp()
    window.show()
    sys.exit(app.exec_())