"""
Device interface implementation for factory testing
"""
import os
import time
import logging
from typing import Dict, Any, Optional, Union

# Import the DeviceController class
from src.models.device_controller import DeviceController

logger = logging.getLogger(__name__)

class DeviceResponse:
    """Standardized response format for device commands"""
    def __init__(self, value=None, status="UNKNOWN", raw_data=None):
        self.value = value
        self.status = status
        self.raw_data = raw_data

class DeviceManager:
    """Manages connection to devices for factory testing"""
    
    _instance = None
    
    @classmethod
    def get_instance(cls):
        """Singleton pattern to ensure only one device manager exists"""
        if cls._instance is None:
            cls._instance = DeviceManager()
        return cls._instance
    
    def __init__(self):
        """Initialize the device manager"""
        self.device = None
        self.connected = False
        self.dut_index = {}  # Maps DUT IDs to their indices
    
    def initialize(self, **kwargs):
        """Initialize the device connection"""
        try:
            debug_mode = kwargs.get('debug', True)
            
            # Only proceed with initialization if there's not an active connection
            if self.device is None or not self.connected:
                logger.info("Initializing device")
                logger.info("Searching for devices...")
                
                # Create DeviceController instance
                self.device = DeviceController(debug=debug_mode)
                
                # Find connected devices
                self.device._find_device_ports()
                
                # Initialize device interfaces
                self.device._initialize_device_interfaces()
                
                # Check connections
                logger.info("Checking connections...")
                connection_status = self.device._is_connected()
                
                # Log connection status for each device
                self.connected = False  # Reset connection status
                for port, status in connection_status.items():
                    if status is True:
                        logger.info(f"Device on port {port} connected successfully")
                        self.connected = True
                    else:
                        logger.warning(f"Device on port {port} connection failed: {status}")
                
                # Map DUT IDs to indices
                self._map_duts_to_indices()
            else:
                logger.info("Device already initialized and connected")
                
            return self.connected
            
        except Exception as e:
            logger.error(f"Error initializing device: {e}")
            self.connected = False
            return False
    
    def _map_duts_to_indices(self):
        """Map DUT IDs to their indices in the device interface"""
        if not self.device or not hasattr(self.device, 'interface_devices'):
            return
        
        # Clear existing mappings
        self.dut_index = {}
        
        # Create mappings from DUT IDs to indices
        for i, port in enumerate(self.device.interface_devices.keys()):
            dut_id = f"DUT{i+1}"
            self.dut_index[dut_id] = i
            logger.info(f"Mapped {dut_id} to index {i} (port {port})")
    
    def is_connected(self):
        """Check if at least one device is connected"""
        return self.connected and self.device is not None
    
    def get_num_devices(self):
        """Get the number of connected devices"""
        if not self.is_connected():
            return 0
        return len(self.device.interface_devices)
    
    def get_device_ports(self):
        """Get the ports of connected devices"""
        if not self.is_connected():
            return []
        return list(self.device.interface_devices.keys())
    

    def execute_command(self, dut_id, command, *args):
        """Execute a command on a specific DUT"""
        if not self.is_connected():
            return DeviceResponse(None, "FAIL", "Device not connected")
        
        try:
            # Convert DUT ID to index
            if dut_id in self.dut_index:
                index = self.dut_index[dut_id]
            else:
                # Try to convert DUT1 to 0, DUT2 to 1, etc.
                try:
                    index = int(dut_id.replace("DUT", "")) - 1
                except:
                    return DeviceResponse(None, "FAIL", f"Invalid DUT ID: {dut_id}")
            
            # Execute the command
            if hasattr(self.device, command):
                # Command is a method on the DeviceController class
                if args:
                    result = self.device.send_command_to_index(f"{command} {' '.join(map(str, args))}", index)
                else:
                    method = getattr(self.device, command)
                    result = method()
                    
                    # If the result is for all devices, extract just the one we want
                    if isinstance(result, dict) and len(result) > 1:
                        # Get the key for this index
                        port = list(self.device.interface_devices.keys())[index]
                        if port in result:
                            result = result[port]
            else:
                # Send raw command
                result = self.device.send_command_to_index(command, index)
                print(f"Command sent: {command}")
                print(f"Result: {result}")
            # Process the result
            return self._process_response(result, command)
            
        except Exception as e:
            logger.error(f"Error executing command {command} on {dut_id}: {e}")
            return DeviceResponse(None, "FAIL", str(e))
    
    def find_command(self, dut_id, search_string, command=None, *args, timeout=10.0):
        """Find a specific string in the response from a DUT, optionally after sending a command."""
        if not self.is_connected():
            return DeviceResponse(None, "FAIL", "Device not connected")
        
        try:
            # Convert DUT ID to index
            if dut_id in self.dut_index:
                index = self.dut_index[dut_id]
            else:
                # Try to convert DUT1 to 0, DUT2 to 1, etc.
                try:
                    index = int(dut_id.replace("DUT", "")) - 1
                except:
                    return DeviceResponse(None, "FAIL", f"Invalid DUT ID: {dut_id}")

            responses = self.device.find_response_with_timeout(search_string, index)
            time.sleep(0.1)  # small delay to let the DUT respond
            if responses and any(search_string in line for line in responses):
                print(f"Found '{search_string}' in response")
                return DeviceResponse(responses, "PASS", f"Found '{search_string}'")
            else:
                print(f"'{search_string}' not found in response")
                return DeviceResponse(responses, "FAIL", f"'{search_string}' not found in response")

        except Exception as e:
            logger.error(f"Error in find_command on {dut_id} for '{search_string}': {e}")
            return DeviceResponse(None, "FAIL", str(e))

    def _process_response(self, result, command):
        """Process the response from the device"""
        try:
            # Handle different response formats
            if isinstance(result, dict):
                # First port's result
                if len(result) > 0:
                    port = list(result.keys())[0]
                    result = result[port]
            
            # Extract value and status
            value = None
            status = "FAIL"
            raw_data = str(result)
            
            # Try to get the value from the result
            if hasattr(result, 'data') and isinstance(result.data, dict):
                # DeviceData response
                if 'value' in result.data:
                    value = result.data['value']
                    status = "PASS" if value is not None else "FAIL"
            elif isinstance(result, dict):
                # Dictionary response
                if 'value' in result:
                    value = result['value']
                    status = "PASS" if value is not None else "FAIL"
            elif isinstance(result, str):
                # String response
                value = result.strip()
                status = "PASS" if value else "FAIL"
                
                # Special cases for specific commands
                if command == "pbat" and "%" in value:
                    try:
                        battery_match = result.find("%")
                        if battery_match >= 0:
                            # Extract the number before %
                            start = max(0, battery_match - 3)
                            battery_str = result[start:battery_match].strip()
                            # Keep only digits
                            battery_str = ''.join(c for c in battery_str if c.isdigit())
                            value = int(battery_str)
                            status = "PASS"
                    except:
                        pass
                elif command == "i2c":
                    # Special case for I2C scan
                    try:
                        found_devices = []
                        
                        # Parse I2C addresses from response
                        for line in result.split('\n'):
                            if "0x" in line:
                                # Extract the hex address
                                hex_idx = line.find("0x")
                                if hex_idx >= 0:
                                    end_idx = min(hex_idx + 4, len(line))
                                    addr = line[hex_idx:end_idx]
                                    found_devices.append(addr)
                        
                        if found_devices:
                            status = "PASS"
                            value = f"Found: {', '.join(found_devices)}"
                        else:
                            status = "FAIL"
                            value = "No I2C devices found"
                    except:
                        pass
            
            return DeviceResponse(value, status, raw_data)
            
        except Exception as e:
            logger.error(f"Error processing response: {e}")
            return DeviceResponse(None, "FAIL", str(e))
    
    def cleanup(self):
        """Clean up device connections"""
        if self.device:
            try:
                self.device.cleanup()
                logger.info("Device connections closed")
            except Exception as e:
                logger.error(f"Error cleaning up device: {e}")
            finally:
                self.device = None
                self.connected = False
