#!/usr/bin/env python3
"""
Factory Test Sequence Runner

A simplified UI focused on running test sequences for production testing.
Features:
- Load test sequences from JSON files
- Scan DUT serial numbers
- Run complete sequences
- Display pass/fail results
"""
import sys
import os
import json
import logging
import glob
import time
import threading
from datetime import datetime
from src.tests.basic_tests import cleanup
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
    QHeaderView, QFileDialog, QMessageBox, QComboBox, QAction, QMenu,
    QDialog, QListWidget, QDialogButtonBox
)
from PyQt5.QtCore import Qt, pyqtSignal, QThread, QTimer
from PyQt5.QtGui import QColor
from src.models.data_uploader import CloudConnector

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import the test framework
from src.test_framework.simple_test import TestRegistry, TestRunner
# Import all test modules (this automatically registers the tests)
from src.tests.basic_tests import *
from src.models.HttpRequest import HttpRequest
# Extend TestRunner to get test info
class EnhancedTestRunner(TestRunner):
    """Enhanced test runner with additional capabilities"""
    
    def __init__(self):
        """Initialize the test runner"""
        super().__init__()
        # Dictionary to store test registry is inherited from TestRunner
        
    def run_test(self, test_name, **kwargs):
        """Run a single test"""
        if test_name not in self.tests:
            return {
                'name': test_name,
                'status': 'ERROR',
                'value': f"Test '{test_name}' not found",
                'error': f"Test '{test_name}' not found in registry"
            }
        
        # Get the test function (handle both 'function' and 'func' keys)
        if 'function' in self.tests[test_name]:
            test_func = self.tests[test_name]['function']
        elif 'func' in self.tests[test_name]:
            test_func = self.tests[test_name]['func']
        else:
            return {
                'name': test_name,
                'status': 'ERROR',
                'value': "Test function not found",
                'error': f"Test '{test_name}' missing both 'func' and 'function' keys"
            }
        
        # Run the test
        try:
            start_time = time.time()
            result = test_func(**kwargs)
            duration = time.time() - start_time
            
            # Add additional info to the result
            result['name'] = test_name
            # result['duration'] = duration
            # result['description'] = self.tests[test_name]['description']
            # result['error'] = None
            
            # Log test completion
            logger.info(f"Test '{test_name}' completed with status: {result['status']}")
            
            return result
        except Exception as e:
            logger.error(f"Error running test '{test_name}': {e}")
            return {
                'name': test_name,
                'status': 'ERROR',
                'value': str(e),
                'error': str(e)
            }
    
    def run_sequence(self, sequence, **kwargs):
        """Run a sequence of tests"""
        results = {}
        for test_name in sequence:
            result = self.run_test(test_name, **kwargs)
            results[test_name] = result
            print("#######################################################################################################################")
            print(f"Test '{test_name}' result: {result}")
            if result.get('test_name') == 'initialize_hardware':
                logger.error(f"Test '{test_name}' {result['value']}")
        return results
    
    def get_test_info(self, test_name):
        """Get information about a test"""
        if test_name not in self.tests:
            return None
        
        # Get the test function for inspection
        test_func = self.tests[test_name]['function']
        description = self.tests[test_name]['description']
        
        # Don't try to run tests when loading sequences, just get info
        default_limits = {}
        
        return {
            'name': test_name,
            'description': description,
            'default_limits': default_limits
        }

class TestSequenceWorker(QThread):
    """Worker thread for running test sequences in the background"""
    progress_signal = pyqtSignal(str, dict)
    completed_signal = pyqtSignal(dict)
    error_signal = pyqtSignal(str)
    manual_verify_signal = pyqtSignal(str, dict)
    
    def __init__(self, sequence=None, serial_number=None):
        super().__init__()
        self.sequence = sequence
        self.serial_number = serial_number
        self.runner = EnhancedTestRunner()
        self.waiting_for_verification = False
        self.verification_result = None
        self.current_test_key = None
        
    def set_verification_result(self, test_key, result):
        """Set the result of manual verification"""
        logger.info(f"Received verification result for {test_key}: {result['status']}")
        self.verification_result = result
        self.waiting_for_verification = False
        self.current_test_key = None
    
    def cleanup_on_fail(self):
        logger.info("Running cleanup after test failure...")
        # Add your cleanup logic here (e.g., disconnect devices, reset hardware, etc.)

    def run(self):
        """Run the test sequence in a separate thread"""
        if not self.sequence:
            self.error_signal.emit("No test sequence specified")
            return
        
        try:
            results = {}
            for test_item in self.sequence:
                # Check if this is a simple string test name or a dictionary with parameters
                if isinstance(test_item, str):
                    test_name = test_item
                    test_params = {}
                elif isinstance(test_item, dict):
                    # Extract test name and parameters from the dictionary
                    test_name = test_item.get('name')
                    if not test_name:
                        self.error_signal.emit("Test item missing 'name' field")
                        continue
                    
                    # Extract all other keys as parameters
                    test_params = {k: v for k, v in test_item.items() if k != 'name'}
                else:
                    self.error_signal.emit(f"Invalid test item format: {test_item}")
                    continue
                
                # Add serial number to parameters
                test_params['serial_number'] = self.serial_number
                
                # Run the test with all parameters
                result = self.runner.run_test(test_name, **test_params)
                
                # Add display name info to the result
                # if 'description' in test_params:
                    # result['display_name'] = test_params['description']
                    # result['description'] = test_params['description']
                
                # For all tests, use a unique key that includes description when available
                # This ensures each test appears separately in the results
                if 'description' in test_params:
                    # Create a unique key with test name and description
                    result_key = f"{test_name}_{test_params['description']}"
                    logger.info(f"Using unique key: '{result_key}' for test: {test_name}")
                else:
                    #Include an index to make it unique if description not available
                    result_key = f"{test_name}_{len(results)}"
                
                # Check if this test needs manual verification
                if result.get('status') == 'MANUAL_VERIFY':
                    logger.info(f"Test {result_key} requires manual verification")
                    # Set waiting flag
                    self.waiting_for_verification = True
                    self.current_test_key = result_key
                    
                    # Emit signal to request verification
                    self.manual_verify_signal.emit(result_key, result)
                    
                    # Wait for verification to complete
                    while self.waiting_for_verification:
                        self.msleep(100)  # Sleep for 100ms to avoid high CPU usage
                    
                    # Update result with verification outcome
                    if self.verification_result:
                        result = self.verification_result
                        
                        # Check if there's a post-verification test to run
                        if result.get('status') == 'PASS' and 'post_verification' in result:
                            post_test = result.get('post_verification')
                            logger.info(f"Running post-verification test: {post_test}")
                            
                            # Prepare parameters for the post-verification test
                            post_params = {k: v for k, v in test_params.items()}
                            for key in ['command', 'expected_string', 'timeout']:
                                if key in result:
                                    post_params[key] = result[key]
                            
                            # Run the post-verification test
                            post_result = self.runner.run_test(post_test, **post_params)
                            
                            # Update the result
                            result = post_result
                
                # Store the result and emit the signal
                results[result_key] = result
                self.progress_signal.emit(result_key, result)

                if result.get('status') == 'FAIL':
                    # Run cleanup on fail
                    cleanup()
                    break
                    
            # Emit signal with all results
            self.completed_signal.emit(results)
            
        except Exception as e:
            logger.error(f"Error running test sequence: {e}")
            self.error_signal.emit(str(e))


class SequenceSettingsDialog(QDialog):
    """Dialog for selecting a test sequence"""
    def __init__(self, available_sequences, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Test Sequence Settings")
        self.setMinimumWidth(200)
        
        self.available_sequences = available_sequences
        self.selected_sequence = None
        
        # Set up UI
        layout = QVBoxLayout(self)
        
        # Sequence selection
        layout.addWidget(QLabel("Select Test Sequence:"))
        self.sequence_list = QListWidget()
        for name in self.available_sequences.keys():
            self.sequence_list.addItem(name)
        layout.addWidget(self.sequence_list)
        
        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
    
    def accept(self):
        """Handle dialog acceptance"""
        if self.sequence_list.currentItem():
            self.selected_sequence = self.sequence_list.currentItem().text()
            super().accept()
        else:
            QMessageBox.warning(self, "Warning", "Please select a sequence")


class FactoryTestRunner(QMainWindow):
    """Main window for the Factory Test Runner application"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Factory Test Sequence Runner")
        self.setMinimumSize(1000, 700)
        self.url = None
        self.port = None
        self.station = None
        self.mes_enable = False
        self.db_enable = False
        self.db_label = None
        # Current sequence and results
        self.current_sequence = None
        self.current_sequence_name = None
        self.sequence_path = None
        self.current_results = {}
        self.available_sequences = {}
        self.start_time = None
        # Set up the UI
        self.setup_ui()
        self.load_available_sequences()
        
        logger.info("Factory Test Runner initialized")
        
    def setup_ui(self):
        """Set up the user interface"""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Menu bar
        menu_bar = self.menuBar()
        settings_menu = menu_bar.addMenu("Settings")
        
        # Actions
        sequence_action = QAction("Select Test Sequence", self)
        sequence_action.triggered.connect(self.show_sequence_dialog)
        settings_menu.addAction(sequence_action)
        
        # Header section
        header_layout = QHBoxLayout()
        
        # Current sequence info
        self.sequence_label = QLabel("No sequence selected")
        self.sequence_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        header_layout.addWidget(self.sequence_label, 1)
        
        main_layout.addLayout(header_layout)
        
        # Serial number input
        serial_layout = QHBoxLayout()
        serial_layout.addWidget(QLabel("DUT Serial Number:"))
        self.serial_input = QLineEdit()
        self.serial_input.setPlaceholderText("Scan or enter DUT serial number")
        serial_layout.addWidget(self.serial_input)
        main_layout.addLayout(serial_layout)
        
        # Start button
        self.start_button = QPushButton("Run Test Sequence")
        self.start_button.setEnabled(False)  # Disabled until sequence is loaded
        self.start_button.setMinimumHeight(40)
        self.start_button.setStyleSheet("font-weight: bold; font-size: 14px;")
        main_layout.addWidget(self.start_button)
        
        # Results table
        main_layout.addWidget(QLabel("Test Sequence:"))
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(3)
        self.results_table.setHorizontalHeaderLabels(["Test Description", "Value", "Status"])
        self.results_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.results_table.setMinimumHeight(400)
        main_layout.addWidget(self.results_table)
        
        # Status label
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("font-weight: bold;")
        main_layout.addWidget(self.status_label)
        
        # Connect signals
        self.start_button.clicked.connect(self.start_test_sequence)
        self.serial_input.returnPressed.connect(self.start_test_sequence)
        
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
        dialog = SequenceSettingsDialog(self.available_sequences, self)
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
            
            # Create an EnhancedTestRunner to get test info
            runner = EnhancedTestRunner()
            
            # Update sequence info display
            self.sequence_label.setText(f"Current Sequence: {sequence_name} ({len(self.current_sequence)} tests)")
            
            # Display all tests in the sequence with their limits
            self.results_table.setRowCount(len(self.current_sequence))
            
            for row, test_item in enumerate(self.current_sequence):
                # Extract test name and parameters based on type
                if isinstance(test_item, str):
                    test_name = test_item
                    test_params = {}
                elif isinstance(test_item, dict):
                    test_name = test_item.get('name', 'Unknown')
                    test_params = {k: v for k, v in test_item.items() if k != 'name'}
                else:
                    test_name = f"Invalid item {row}"
                    test_params = {}
                
                # Get base test information
                test_info = runner.get_test_info(test_name)
                
                # Merge test_params with test_info
                if test_info and test_params:
                    # Update limits from params if present
                    if 'limits' in test_params:
                        test_info['default_limits'] = test_params['limits']
                    # Update operator from params if present
                    if 'operator' in test_params:
                        test_info['operator'] = test_params['operator']
                
                # Test description (use description if available, otherwise use name)
                description = ""
                if test_info:
                    description = test_info.get('description', test_name)
                else:
                    description = test_name
                    
                # For dynamic commands, include command in the description
                if test_name == "dynamic_command" and test_params and 'command' in test_params:
                    command = test_params['command']
                    description = f"{description}: {command}"
                
                if(test_name=='initialize_hardware'):
                    # Get MES connection details
                    try:
                        print(f'dictionary test_params: {test_params}')
                        self.station = test_params['station']
                        self.url = test_params['url']
                        self.port = test_params['port']
                        self.mes_enable = test_params['mes_enable']
                        self.db_enable = test_params['db_enable']
                        self.db_label = test_params['db_label']
                        print(f'Station: {self.station}, URL: {self.url}, Port: {self.port}')
                    except:
                        print(f'MES Items not available')
                        continue


                
                name_item = QTableWidgetItem(description)
                self.results_table.setItem(row, 0, name_item)
                
                # Value (empty initially)
                value_item = QTableWidgetItem("Pending")
                self.results_table.setItem(row, 1, value_item)
                
                # Status (empty initially)
                status_item = QTableWidgetItem("Not run")
                self.results_table.setItem(row, 2, status_item)
            
            self.start_button.setEnabled(True)
            self.status_label.setText(f"Loaded sequence: {sequence_name} with {len(self.current_sequence)} tests")
        else:
            QMessageBox.warning(self, "Warning", f"Sequence {sequence_name} not found")
    
    def get_limits_string(self, test_info):
        """Get a string representation of test limits"""
        if not test_info or 'default_limits' not in test_info:
            return "N/A"
        
        limits = test_info['default_limits']
        if not limits:
            return "N/A"
            
        # Use standardized field names (LSL/USL)
        if 'LSL' in limits and 'USL' in limits:
            return f"LSL: {limits['LSL']}, USL: {limits['USL']}"
        elif 'LSL' in limits:
            return f"LSL: {limits['LSL']}"
        elif 'USL' in limits:
            return f"USL: {limits['USL']}"
        # Fallback to lowercase keys
        elif 'lsl' in limits and 'usl' in limits:
            return f"LSL: {limits['lsl']}, USL: {limits['usl']}"
        elif 'lsl' in limits:
            return f"LSL: {limits['lsl']}"
        elif 'usl' in limits:
            return f"USL: {limits['usl']}"
        # Check for expected value
        elif 'expected' in limits:
            return f"Expected: {limits['expected']}"
        elif 'expected_value' in limits:
            return f"Expected: {limits['expected_value']}"
        else:
            return "N/A"
    
    def get_operator_string(self, test_info):
        """Get a string representation of the operator"""
        if not test_info:
            return "N/A"
        
        # Check for operator directly in test_info (from dynamic command params)
        operator = test_info.get('operator', None)
        
        # If not found directly, check in limits
        if not operator and 'default_limits' in test_info:
            limits = test_info['default_limits']
            operator = limits.get('operator', None)
        
        if not operator:
            return "N/A"
        
        # Make operator more readable
        operator_map = {
            '==': 'Equal to',
            '!=': 'Not equal to',
            '>': 'Greater than',
            '<': 'Less than',
            '>=': 'Greater than or equal to',
            '<=': 'Less than or equal to',
            'between': 'Between LSL and USL',
            'all_pass': 'All components pass',
            'required_present': 'Required components present',
            'manual_verify': 'Manual verification'
        }
        
        return operator_map.get(operator, operator)
    
    def start_test_sequence(self):
        """Start running the test sequence"""
        self.start_time = time.strftime("%Y%m%d_%H%M%S")
        if not self.current_sequence:
            QMessageBox.warning(self, "Warning", "Please load a test sequence first")
            return
        
        self.serial_number = self.serial_input.text()
        if not self.serial_number:
            QMessageBox.warning(self, "Warning", "Please enter a DUT serial number")
            return
        
        # Disable UI elements during test
        self.start_button.setEnabled(False)
        self.serial_input.setEnabled(False)

        # Clear previous results
        self.current_results = {}
        self.update_results_table()
        
        # Create and start worker thread
        self.status_label.setText(f"Running test sequence for DUT: {self.serial_number}")
        self.worker = TestSequenceWorker(sequence=self.current_sequence, serial_number=self.serial_number)
        self.worker.progress_signal.connect(self.update_test_progress)
        self.worker.completed_signal.connect(self.test_sequence_completed)
        self.worker.error_signal.connect(self.handle_test_error)
        self.worker.manual_verify_signal.connect(self.handle_manual_verification)
        self.worker.start()
    
    def handle_manual_verification(self, test_key, result):
        """Handle manual verification request from worker thread"""
        # Get verification instructions and question
        instructions = result.get('verification_instructions', 'Please verify this test.')
        question = result.get('verification_question', 'Is this acceptable?')
        
        # Check if this is a command_verification test with monitoring
        if (test_key.startswith("command_verification") or result.get('is_command_verification')) and '_result_queue' in result:
            logger.info(f"Handling command verification with monitoring for {test_key}")
            
            result_queue = result.get('_result_queue')
            stop_event = result.get('_stop_event')
            monitor_thread = result.get('_monitor_thread')
            
            # Use a simple approach with QTimer for monitoring
            dialog = QMessageBox(self)
            dialog.setWindowTitle("Action Required")
            dialog.setText(instructions)
            dialog.setStandardButtons(QMessageBox.Cancel)
            dialog.button(QMessageBox.Cancel).setText("Cancel Test")
            
            # Create timer to check the queue
            timer = QTimer()
            dialog_closed = [False]  # Use a list to allow modification inside closure
            poll_result = [None]
            timeout_value = float(result.get('timeout', 10))
            start_time = time.time()
            
            # Define function to check queue
            def check_queue():
                # Check if timeout reached
                if time.time() - start_time > timeout_value:
                    timer.stop()
                    if not dialog_closed[0]:
                        dialog_closed[0] = True
                        dialog.accept()
                    return
                    
                # Check if there's a result in the queue
                if not result_queue.empty():
                    try:
                        # Get the result
                        poll_result[0] = result_queue.get(block=False)
                        logger.info(f"Monitor detected result: {poll_result[0]}")
                        
                        # Close the dialog if it's still open
                        timer.stop()
                        if not dialog_closed[0]:
                            dialog_closed[0] = True
                            dialog.accept()
                    except Exception as e:
                        logger.error(f"Error getting result from queue: {e}")
            
            # Set up timer and start it
            timer.timeout.connect(check_queue)
            timer.start(100)  # Check every 100ms
            
            # Run the dialog
            dialog_result = dialog.exec_()
            
            # Clean up
            timer.stop()
            
            # Also make sure we stop the monitoring thread
            stop_event.set()
            
            # Check if dialog was cancelled by user
            if dialog_result == QMessageBox.Cancel:
                # User cancelled - stop the monitoring thread
                logger.info("User cancelled command verification")
                stop_event.set()
                
                result['status'] = 'FAIL'
                # result['message'] = "Verification cancelled by user"
            elif poll_result[0] is not None:
                # We got a result from the monitoring thread!
                logger.info(f"Using poll result: {poll_result[0]}")
                
                # Update the result with the poll result
                result.update(poll_result[0])
                
                # Make sure status is properly set
                if result.get('status') != 'FAIL':
                    result['status'] = 'PASS'
            else:
                # Timeout or some other issue
                result['status'] = 'FAIL'
                # result['message'] = "No result from monitoring thread or timeout reached"
            
            # Ensure the thread is stopped
            stop_event.set()
            if monitor_thread.is_alive():
                monitor_thread.join(1.0) # Wait up to 1 second for the thread to finish
            
            # Mark as manual verification
            result['manual_verification'] = True
            
            # Remove non-serializable objects from the result to avoid JSON serialization errors
            for key in ['_monitor_thread', '_result_queue', '_stop_event']:
                if key in result:
                    del result[key]
                    
            # Log the final result
            logger.info(f"Final verification result: {result}")
            
        else:
            # Standard manual verification
            # Create and show verification dialog
            verification_dialog = QMessageBox(self)
            verification_dialog.setWindowTitle("Manual Verification Required")
            verification_dialog.setText(instructions)
            verification_dialog.setInformativeText(question)
            verification_dialog.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
            verification_dialog.setDefaultButton(QMessageBox.Yes)
            
            # Process user's response
            if verification_dialog.exec_() == QMessageBox.Yes:
                result['status'] = 'PASS'
                result['message'] = "Manual verification passed"
            else:
                result['status'] = 'FAIL'
                result['manual_verification'] = False
                result['message'] = "Manual verification failed"
            
            result['manual_verification'] = True
        
        # Send the verification result back to worker thread
        self.worker.set_verification_result(test_key, result)
    
    def update_test_progress(self, test_name, result):
        """Update progress as tests are completed"""
        # Store the result
        self.current_results[test_name] = result
        print(f"Test '{test_name}' result: {result}")
        if(self.current_results[test_name]=='initialize_hardware'):
            # Get MES connection details
            self.station = result.get('station')
            self.url = result.get('url')
            self.port = result.get('port')
            print(f'Station: {self.station}, URL: {self.url}, Port: {self.port}')
            if (self.current_results[test_name]['value'] != None):
                self.serial_number = self.current_results[test_name]['value']
                print(f"Serial Number Updated: {self.serial_number}")
        
        # Update UI
        
        self.update_results_table()
        
        # Show a more user-friendly description in status if available
        display_name = result.get('display_name', test_name)
        self.status_label.setText(f"Running: {display_name} - {result['status']}")
    
    def test_sequence_completed(self, results):
        """Handle test sequence completion"""
        # Get serial number and sequence name
        serial_number = self.serial_number
        sequence_name = os.path.basename(self.sequence_path).replace('.json', '') if self.sequence_path else "Unknown_Sequence"
        
        # Add serial number and sequence name to each result
        for test_name, result in results.items():
            # result['serial_number'] = serial_number
            result['sequence_name'] = sequence_name
            
        self.current_results = results
        self.update_results_table()
        
        # Count passes and fails
        passes = sum(1 for result in results.values() if result.get('status') == 'PASS')
        fails = sum(1 for result in results.values() if result.get('status') == 'FAIL')
        
        # Update status and re-enable UI
        self.status_label.setText(f"Test sequence completed: {passes} passed, {fails} failed")
        if fails > 0:

            self.status_label.setStyleSheet("color: red; font-weight: bold;")
        else:
            self.status_label.setStyleSheet("color: green; font-weight: bold;")

        self.start_button.setEnabled(True)
        self.serial_input.setEnabled(True)
        self.serial_input.clear()
        self.serial_input.setFocus()
        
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
            # Get display name from result or description, fall back to test_name
            display_name = result.get('display_name', None)
            if not display_name:
                display_name = result.get('description', test_name)
            
            # Test name - use display name if available
            name_item = QTableWidgetItem(display_name)
            self.results_table.setItem(row, 0, name_item)
            
            # Value - could be complex, so convert to string
            value = result.get('value', 'N/A')
            if isinstance(value, dict):
                if 'summary' in value:
                    value = value['summary']
                else:
                    value = str(value)
            value_item = QTableWidgetItem(str(value))
            self.results_table.setItem(row, 1, value_item)
            
            # Status
            status = result.get('status', 'N/A')
            status_item = QTableWidgetItem(status)
            
            # Use QColor for better compatibility across Qt versions
            if status == 'PASS':
                status_item.setBackground(QColor(0, 255, 0))  # Green
            elif status == 'FAIL':
                status_item.setBackground(QColor(255, 0, 0))  # Red
            elif status == 'WARNING':
                status_item.setBackground(QColor(255, 255, 0))  # Yellow
            elif status == 'MANUAL_VERIFY':
                status_item.setBackground(QColor(0, 255, 255))  # Cyan
            
            self.results_table.setItem(row, 2, status_item)
    
    def save_test_report(self, results):
        """Save test results to a report file"""
        serial_number = self.serial_number
        print(f"Serial Number: {serial_number}")
        sequence_name = os.path.basename(self.sequence_path).replace('.json', '') if self.sequence_path else "Unknown_Sequence"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create test_results directory if it doesn't exist
        os.makedirs("test_results", exist_ok=True)
        
        # Create report filename
        report_file = f"test_results/{serial_number}_{sequence_name}_{timestamp}.json"
        
        # Prepare report data
        report_data = {
            "serial_number": serial_number,
            "sequence_name": sequence_name,
            "timestamp": timestamp,
            "results": results
        }
        
        # Write report file
        try:
            with open(report_file, 'w') as f:
                json.dump(report_data, f, indent=2)
                logger.info(f"Test report saved to {report_file}")
        except Exception as e:
            logger.error(f"Error saving test report: {e}")
            QMessageBox.warning(self, "Warning", f"Could not save test report: {e}")
        try:
            self.push_results_to_db(serial_number,report_file)
            self.push_results_to_mes(serial_number,report_file)
        except Exception as e:
            logger.error(f"Error pushing results to database or MES: {e}")
            QMessageBox.warning(self, "Warning", f"Could not push results to database or MES: {e}")
        
    
    def push_results_to_db(self, mwid, json_log_path):
        print(f"Serial Number: {mwid} and json_log_path: {json_log_path}")

        if not self.db_enable:
            logger.info("DB integration is disabled, skipping push to DB")
            return None

        # Clean MAC address
        conn = CloudConnector(device_id=mwid)
        with open(json_log_path, "r") as f:
            oqc_data = json.load(f)
            serial_number = oqc_data["results"]["initialize_hardware_Initialize hardware connection"]["value"]
            conn = CloudConnector(device_id=serial_number)
            all_results = oqc_data["results"].values()
            sequence_status = True if all(result["status"] == "PASS" for result in all_results) else False
            conn.mwid = serial_number
            # Prepare metadata - flatten the necessary info
            metadata = {
                "serial_number": serial_number,
                "sequence_name": oqc_data["sequence_name"],
                "timestamp": oqc_data["timestamp"],
                "results_summary": {
                    k: {
                        "status": v["status"],
                        "value": v.get("value"),
                        "message": v.get("message", "")
                    }
                    for k, v in oqc_data["results"].items()
                }
            }
            print(f"Metadata: {metadata}")

        # Choose the correct result upload method based on db_label
        db_label = (self.db_label or "OQC").strip().lower()
        if db_label == "oqc":
            result_code = conn.oqc_result(sequence_status, metadata)
        elif db_label == "pcba":
            result_code = conn.pcba_result(sequence_status, metadata)
        elif db_label == "acoustic":
            result_code = conn.audio_result(sequence_status, metadata)
        elif db_label == "camera":
            result_code = conn.cam_result(sequence_status, metadata)
        elif db_label == "smiley":
            result_code = conn.beam_result(sequence_status, metadata)
        else:
            logger.warning(f"Unknown db_label '{db_label}', defaulting to oqc_result")
            result_code = conn.oqc_result(sequence_status, metadata)

        if result_code == 200 or result_code == 0:
            logger.info("Test results uploaded successfully")
        else:
            logger.error("Failed to upload test results")

        # Upload artifact
        conn.upload_artifacts(filepath=json_log_path, labels=[db_label.upper(), "json"])

        return result_code
    
    def push_results_to_mes(self,mwid, json_log_path):
        try:
            if(self.mes_enable):
                mes_setup = HttpRequest()
                mes_setup.url = self.url
                mes_setup.port = self.port
                mes_setup.SN = mwid
                mes_setup.station_no = self.station
                mes_setup.start_time = self.start_time
                print(f'Pushing results to MES with URL: {mes_setup.url}, Port: {mes_setup.port}, Serial Number: {mes_setup.SN}, Station No: {mes_setup.station_no}')
                with open(json_log_path, "r") as f:
                    oqc_data = json.load(f)
                    all_results = oqc_data["results"].values()
                    sequence_status = True if all(result["status"] == "PASS" for result in all_results) else False
                mes_setup.url_res =  'passed'if sequence_status == True else "failed"
                mes_setup.uploadmes()
                logger.info("Test results pushed to MES successfully")
            else:
                logger.info("MES integration is disabled, skipping push to MES")
        except Exception as e:
            logger.error(f"Error pushing results to MES: {e}")
            QMessageBox.warning(self, "Warning", f"Could not push results to MES: {e}")


def main():
    """Main entry point"""
    # Print diagnostics for debugging
    logger.info("Python version: %s", sys.version)
    logger.info("Platform: %s", sys.platform)
    logger.info("PyQt Environment:")
    for key, value in os.environ.items():
        if "QT" in key or "DISPLAY" in key:
            logger.info("  %s = %s", key, value)
    
    # Determine if we're in a headless environment
    # headless = False
    # if os.environ.get('REPLIT_DB_URL') or ('DISPLAY' not in os.environ and not sys.platform.startswith('win')):
    #     headless = True
    #     os.environ["QT_QPA_PLATFORM"] = "offscreen"
    #     logger.info("Setting QT_QPA_PLATFORM=offscreen for headless environment")
    
    # For Mac
    if sys.platform == 'darwin' and 'QT_QPA_PLATFORM' not in os.environ:
        # Force platform to avoid compatibility issues on some Mac environments
        os.environ["QT_MAC_WANTS_LAYER"] = "1"
    
    # Create and show the app
    app = QApplication(sys.argv)
    window = FactoryTestRunner()
    window.show()
    
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
