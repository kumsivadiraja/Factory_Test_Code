"""
Basic hardware tests framework

This module provides the core test framework functions that can be configured
via the test sequence JSON files. Device-specific tests should be added
in separate modules or configured dynamically.
"""
import time
import re
import json
import logging
import threading
from queue import Queue, Empty
from src.test_framework.simple_test import test, TestRegistry
from src.models.device import DeviceManager

logger = logging.getLogger(__name__)


@test(name="initialize_hardware", description="Initialize hardware connection")
def initialize_hardware(**kwargs):
    """Initialize hardware and establish connection to devices."""
    logger.info("Initializing hardware connection...")

    device_manager = DeviceManager.get_instance()
    serial_number = kwargs.get('serial_number', 'UNKNOWN')

    # Only initialize if serial number is provided (means we're running the test)
    if serial_number and serial_number != 'UNKNOWN':
        success = device_manager.initialize(debug=True)

        if success:
            num_devices = device_manager.get_num_devices()
            ports = device_manager.get_device_ports()
            logger.info(f"Successfully connected to {num_devices} device(s) on ports: {', '.join(ports)}")
            
            dut_id = kwargs.get('dut_id', 'DUT1')
            device_serial = None
            
            # Retry to get device serial number
            retry_count = 3
            for attempt in range(retry_count):
                response = device_manager.execute_command(dut_id, "mwid")
                logger.info(f"Attempt {attempt+1}: Response for mwid: {response.value}")
                if response.value:
                    device_serial = response.value
                    break
                time.sleep(1)
                
            if device_serial is None:
                logger.error("Failed to get serial number from device after retries")
                return {"value": "Failed to get serial number", "status": "FAIL"}

            return {"value": f"{device_serial}", "status": "PASS"}
        else:
            logger.error("Failed to initialize hardware connection")
            return {"value": "Failed to connect", "status": "FAIL"}
    else:
        # Don't try to connect during load/preview
        logger.info("Hardware initialization deferred until test execution")
        return {"value": "Connection deferred", "status": "PASS"}


@test(name="dynamic_command", description="Execute a dynamic command defined in test config")
def dynamic_command(**kwargs):
    """
    Execute a device command defined in the test configuration.
    This is a generic test that can execute any command on the device.
    
    Expected kwargs:
    - command: The device command to execute
    - regex_pattern: Optional regex pattern to extract the value from response
    - expected_value: Optional expected value to compare against
    - limits: Optional dictionary with LSL and USL limits
    - operator: Optional operator for limit comparison (>=, <=, between, etc.)
    - manual_verification: Optional flag for manual verification
    - verification_instructions: Instructions for manual verification
    - verification_question: Question for manual verification
    """
    logger.info(f"Running dynamic command test with parameters: {kwargs}")
    
    device_manager = DeviceManager.get_instance()
    if not device_manager.is_connected():
        logger.error("Device not connected")
        return {"value": None, "status": "FAIL", "message": "Device not connected"}
    
    # Get parameters from kwargs
    command = kwargs.get('command')
    if not command:
        logger.error("No command specified for dynamic_command test")
        return {"value": None, "status": "FAIL", "message": "No command specified"}
    
    regex_pattern = kwargs.get('regex_pattern')
    expected_value = kwargs.get('expected_value')
    limits = kwargs.get('limits', {})
    operator = kwargs.get('operator', '==')
    dut_id = kwargs.get('dut_id', 'DUT1')
    
    # Check if this is a manual verification test
    manual_verification = kwargs.get('manual_verification', False)
    verification_instructions = kwargs.get('verification_instructions', 'Please verify this test.')
    verification_question = kwargs.get('verification_question', 'Is this acceptable?')
    
    response = device_manager.execute_command(dut_id, command)
    
    # Process the response
    if response.status != "PASS" and response.value is None:
        logger.error(f"Command {command} failed: {response.raw_data}")
        return {"value": None, "status": "FAIL", "message": f"Command failed: {response.raw_data}"}
    
    # Extract value using regex if pattern is provided
    extracted_value = response.value
    if regex_pattern and isinstance(response.value, str):
        try:
            match = re.search(regex_pattern, response.value)
            if match:
                # Get the first group if it exists, otherwise use the whole match
                extracted_value = match.group(1) if match.groups() else match.group(0)
                
                # Try to convert to appropriate type (int, float)
                try:
                    if '.' in extracted_value:
                        extracted_value = float(extracted_value)
                    else:
                        extracted_value = int(extracted_value)
                except ValueError:
                    # Keep as string if conversion fails
                    pass
            else:
                logger.warning(f"Regex pattern '{regex_pattern}' did not match in '{response.value}'")
                return {
                    "value": extracted_value, 
                    "status": "FAIL", 
                    "message": f"Pattern not matched in response"
                }
        except Exception as e:
            logger.error(f"Error applying regex pattern: {e}")
    
    # Compare with expected value
    if expected_value is not None:
        if extracted_value == expected_value:
            logger.info(f"Value {extracted_value} matches expected {expected_value}")
            return {"value": extracted_value, "status": "PASS"}
        else:
            logger.error(f"Value {extracted_value} does not match expected {expected_value}")
            return {
                "value": extracted_value, 
                "status": "FAIL", 
                "message": f"Expected {expected_value}, got {extracted_value}"
            }
    
    # Check against limits
    if limits:
        lsl = limits.get("LSL")
        usl = limits.get("USL")
        
        # Convert to numeric if needed
        try:
            if isinstance(extracted_value, str):
                if '.' in extracted_value:
                    extracted_value = float(extracted_value)
                else:
                    extracted_value = int(extracted_value)
        except ValueError:
            logger.warning(f"Cannot convert '{extracted_value}' to numeric for limit comparison")
        
        # Perform the limit check based on the operator
        if operator == ">=":
            if lsl is not None and extracted_value >= lsl:
                return {"value": extracted_value, "status": "PASS"}
            else:
                return {
                    "value": extracted_value, 
                    "status": "FAIL", 
                    "message": f"Value {extracted_value} is below LSL {lsl}"
                }
        elif operator == "<=":
            if usl is not None and extracted_value <= usl:
                return {"value": extracted_value, "status": "PASS"}
            else:
                return {
                    "value": extracted_value, 
                    "status": "FAIL", 
                    "message": f"Value {extracted_value} is above USL {usl}"
                }
        elif operator == "between":
            if (lsl is None or extracted_value >= lsl) and (usl is None or extracted_value <= usl):
                return {"value": extracted_value, "status": "PASS"}
            else:
                return {
                    "value": extracted_value, 
                    "status": "FAIL", 
                    "message": f"Value {extracted_value} is outside limits [{lsl}, {usl}]"
                }
    
    # Check if this test requires manual verification
    if manual_verification:
        logger.info("Manual verification required for this test")
        return {
            "value": extracted_value, 
            "status": "MANUAL_VERIFY",
            "verification_instructions": verification_instructions,
            "verification_question": verification_question
        }
    
    # Default case: return the value with PASS status
    return {"value": extracted_value, "status": "PASS"}


@test(name="command_verification", description="Command + Manual Action + Response Check")
def command_verification(**kwargs):
    """
    Monitor command output after showing user instructions.
    Pass if expected string is detected in the output within timeout.
    
    This is a generic verification test that can work with any device command.

    Expected kwargs:
    - command: device command to execute/monitor
    - expected_string: string to search for in the response
    - verification_instructions: user prompt
    - timeout: seconds to wait for a match
    - gui_mode: True for GUI dialog, False for CLI mode
    """
    logger.info(f"Running command_verification with kwargs: {kwargs}")
    device_manager = DeviceManager.get_instance()

    if not device_manager.is_connected():
        return {"value": "Device not connected", "status": "FAIL"}

    dut_id = kwargs.get("dut_id", "DUT1")
    command = kwargs.get("command")
    expected_string = kwargs.get("expected_string")
    verification_instructions = kwargs.get("verification_instructions", "Please perform the required action.")
    timeout = kwargs.get("timeout", 10)

    if not command:
        return {
            "value": "Missing command",
            "status": "FAIL",
            "message": "The 'command' parameter is required"
        }

    if not expected_string:
        return {
            "value": "Missing expected_string",
            "status": "FAIL",
            "message": "The 'expected_string' parameter is required"
        }

    result_queue = Queue()
    stop_event = threading.Event()

    def monitor_command():
        logger.info(f"Monitoring output for expected string: '{expected_string}'")
        start_time = time.time()

        while not stop_event.is_set() and (time.time() - start_time) < timeout:
            try:
                response = device_manager.find_command(dut_id, expected_string)
                logger.info(f"Response in command verification: {response}")

                if response.status == "PASS" and response.value:
                    response_text = "\n".join(response.value) if isinstance(response.value, list) else str(response.value)
                    logger.info(f"Response text: {response_text}")

                    if expected_string in response_text:
                        result = {
                            "value": response_text,
                            "status": "PASS",
                            "message": f"Found expected string: '{expected_string}'"
                        }
                        logger.info(f"Monitor detected result: {result}")
                        result_queue.put(result)
                        stop_event.set()
                        return
                time.sleep(0.2)

            except Exception as e:
                logger.error(f"Exception during monitoring: {e}")
                result_queue.put({
                    "value": None,
                    "status": "FAIL",
                    "message": f"Error during command execution: {e}"
                })
                stop_event.set()
                return

        # Timeout fallback if not already stopped
        if not stop_event.is_set():
            result_queue.put({
                "value": None,
                "status": "FAIL",
                "message": f"Timeout reached. Expected string '{expected_string}' not found."
            })
            stop_event.set()

    # Create GUI mode or CLI mode handling
    gui_mode = kwargs.get("gui_mode", True)
    
    if not gui_mode:
        # Direct mode - run the command and return the result
        monitor_thread = threading.Thread(target=monitor_command, daemon=True)
        monitor_thread.start()

        logger.info(
            f"{verification_instructions}\nWaiting for: '{expected_string}'\nTimeout: {timeout} seconds..."
        )

        try:
            result = result_queue.get(timeout=timeout + 1)
            return result
        except Empty:
            stop_event.set()
            return {
                "value": None,
                "status": "FAIL",
                "message": f"Timeout: No result received for '{expected_string}'"
            }
    else:
        # GUI mode - return MANUAL_VERIFY status to display dialog
        monitor_thread = threading.Thread(target=monitor_command)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        result = {
            "value": command,
            "status": "MANUAL_VERIFY",
            "verification_instructions": verification_instructions + f"\n\nWaiting for: '{expected_string}'\nTimeout: {timeout} seconds\n\nThis dialog will automatically close when the action is detected.",
            "expected_string": expected_string,
            "command": command,
            "timeout": timeout,
            "is_command_verification": True
        }
        
        # Add non-serializable objects for GUI handling
        result["_monitor_thread"] = monitor_thread
        result["_result_queue"] = result_queue
        result["_stop_event"] = stop_event
        
        return result


@test(name="manual_verification", description="Manual verification test")
def manual_verification(**kwargs):
    """
    A generic manual verification test that prompts the user.
    
    Expected kwargs:
    - verification_instructions: Instructions for the operator
    - verification_question: Question to ask the operator
    """
    verification_instructions = kwargs.get('verification_instructions', 'Please verify this test.')
    verification_question = kwargs.get('verification_question', 'Is this acceptable?')
    
    logger.info("Manual verification required")
    return {
        "value": "Awaiting verification", 
        "status": "MANUAL_VERIFY",
        "verification_instructions": verification_instructions,
        "verification_question": verification_question
    }


@test(name="cleanup", description="Clean up hardware resources")
def cleanup(**kwargs):
    """Clean up resources and close connections."""
    logger.info("Cleaning up hardware resources...")
    
    device_manager = DeviceManager.get_instance()
    device_manager.cleanup()
    
    return {"value": "Cleanup complete", "status": "PASS"}
