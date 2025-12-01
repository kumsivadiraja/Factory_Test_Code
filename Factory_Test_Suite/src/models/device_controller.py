"""
Device Controller Class for Factory Testing
"""
import sys
import re
import time
import inspect
from src.models.device_interface import DeviceInterface
from serial.tools import list_ports
import threading
import queue
import shlex
import logging

logger = logging.getLogger(__name__)

_DEFAULT_SERIAL_SHORT_TIMEOUT = 0.02  # 150ms fast timeout
_DEFAULT_SERIAL_DELAY = 0.001  # Reduced to 1ms for faster execution
_DEFAULT_SERIAL_LONG_TIMEOUT = 0.5

class DeviceData:
    """Data structure for device responses"""
    
    def __init__(self, command: str, data: dict):
        self.command = command
        self.timestamp = time.time()  # Automatically capture timestamp
        self.data = data

    def get_param(self, name: str):
        """Get parameter from data dictionary"""
        # No alternate_names used in this implementation
        return self.data.get(name)

class DeviceController:
    """Device control class for factory testing"""
    
    def __init__(self, **kwargs):
        """Initialize the device controller"""
        self.debug = kwargs.get('debug', False)
        self.serial_number = kwargs.get('serial_number')
        self.skip_check = kwargs.get('skip_check', False)

        # Ensure device_port is always a list
        port_input = kwargs.get('device_port') or kwargs.get('wand_port')
        self.device_ports = port_input if isinstance(port_input, list) else [port_input] if port_input else []

        # Initialize device interfaces for multiple devices
        self.interface_devices = {}  # Dictionary to store multiple interfaces
        if self.device_ports:
            self._initialize_device_interfaces()

    def _initialize_device_interfaces(self):
        """Initializes device interfaces for multiple devices."""
        for port in self.device_ports:
            try:
                logger.info(f"Initializing DeviceInterface on port {port}")
                self.interface_devices[port] = DeviceInterface(port)
                logger.info(f"Initialized DeviceInterface on {port}")
            except Exception as e:
                logger.error(f"Failed to initialize DeviceInterface on {port}: {e}")

    def _find_device_ports(self, retries=5, retry_interval=5):
        """Attempts to find all available device ports with a retry mechanism."""
        self.device_ports = []

        for attempt in range(retries):
            found_ports = []

            for port in list_ports.comports():
                try:
                    logger.info(f"Checking port {port.device}")
                    # Parse hwid string to extract VID:PID
                    items = port.hwid.split()
                    parsed_info = {}
                    for item in items:
                        if '=' in item:
                            k, v = item.split('=')
                            parsed_info[k] = v

                    if parsed_info.get('VID:PID') == '303A:1001':
                        logger.info(f'Valid device found: {port.device}')
                        found_ports.append(port.device)

                except Exception as e:
                    if self.debug:
                        logger.error(f"Error processing port {port}: {e}")

            if found_ports:
                self.device_ports = found_ports  # Store all found device ports
                self._initialize_device_interfaces()  # Reinitialize interfaces
                return

            if attempt < retries - 1:
                logger.info(f"Retrying in {retry_interval} seconds... (Attempt {attempt + 2}/{retries})")
                time.sleep(retry_interval)

        logger.warning("Device not detected after multiple attempts.")

    # Backwards compatibility aliases
    @property
    def wand_ports(self):
        return self.device_ports
    
    @wand_ports.setter
    def wand_ports(self, value):
        self.device_ports = value

    @property
    def interface_wands(self):
        return self.interface_devices
    
    @interface_wands.setter
    def interface_wands(self, value):
        self.interface_devices = value

    def _find_wand_ports(self, retries=5, retry_interval=5):
        """Backwards compatibility alias for _find_device_ports"""
        return self._find_device_ports(retries, retry_interval)

    def checkConnection(self):
        """Checks and reinitializes the connection for all devices."""
        for port in self.device_ports:
            try:
                if port not in self.interface_devices:
                    self.interface_devices[port] = DeviceInterface(port)
            except Exception as e:
                if self.debug:
                    logger.error(f"Error during connection check on {port}: {e}")

    def _is_connected(self):
        """Checks if all devices are connected."""
        results = {}
        for port, interface in self.interface_devices.items():
            try:
                results[port] = interface.connected()
                logger.info(f"Connection status on {port}: {results[port]}")
            except Exception as e:
                results[port] = f"Error checking connection: {e}"

        return results

    def cleanup(self):
        """Closes all device ports safely."""
        for port, interface in self.interface_devices.items():
            try:
                interface.close_port()
                logger.info(f"Closed port {port}")
            except Exception as e:
                logger.error(f"Error closing port {port}: {e}")

    def send_command_to_all(self, command):
        """Sends a command to all connected devices and returns their responses."""
        results = {}
        for port, interface in self.interface_devices.items():
            try:
                results[port] = interface.send_command(command)
            except Exception as e:
                results[port] = f"Error: {e}"

        return results
    
    
    def find_response_with_timeout(self,search_string,index):
        """Waits for a response from the device with a timeout."""
        print(f"Waiting for response with search string: {search_string}")
        timeout = 10
        try:
            # Convert to list to index properly
            ports = list(self.interface_devices.keys())
            if index < 0 or index >= len(ports):
                return {"Error": f"Index {index} out of range."}
                
            port = ports[index]
            start_time = time.time()
            while time.time() - start_time < timeout:
                response = self.interface_devices[port].read_until_match(search_string)
                print(response)
                if response:
                    return response
        except IndexError:
            return {"Error": f"Index {index} out of range."}
        except Exception as e:
            return {port: f"Error: {e}"}
        return None
    


    def send_command_to_index(self, command, index):
        """Sends a command to the device at the specified index and returns the response."""
        try:
            # Convert to list to index properly
            ports = list(self.interface_devices.keys())
            if index < 0 or index >= len(ports):
                return {"Error": f"Index {index} out of range."}
                
            port = ports[index]
            interface = self.interface_devices[port]
            result = interface.send_command(command)
            return {port: result}
        except IndexError:
            return {"Error": f"Index {index} out of range."}
        except Exception as e:
            return {port: f"Error: {e}"}

    # Device command methods
    def i2c_scan(self):
        return self.send_command_to_all('i2c')

    def get_version(self):
        return self.send_command_to_all('version')

    def get_vbatt(self):
        return self.send_command_to_all('vbat')

    def get_pbatt(self):
        return self.send_command_to_all('pbat')

    def get_mac(self):
        return self.send_command_to_all('mac')

    def mwid(self):
        return self.send_command_to_all('mwid')

    def ip(self):
        return self.send_command_to_all('ip')

    def play_audio(self):
        return self.send_command_to_all('play')

    def play_mic(self):
        return self.send_command_to_all('mic 5')

    def set_pointer(self, pwm):
        return self.send_command_to_all(f'pointer {pwm}')

    def set_light(self, pwm):
        return self.send_command_to_all(f'light {pwm}')

    def record_audio(self, rc_time):
        return self.send_command_to_all(f'record {rc_time}')

    def playback_audio(self, index=0):
        return self.send_command_to_index('play', index)

    def wifi(self, ssid, pw):
        return self.send_command_to_all(f'wifi {ssid} {pw}')

    def sleep_device(self, seconds):
        return self.send_command_to_all(f'sleep {seconds}')

    def motionstart(self):
        return self.send_command_to_all('motionstart')

    def motionstop(self):
        return self.send_command_to_all('motionstop')
    
    def button(self):
        return self.send_command_to_all('bbutton')

    def imu(self):
        return self.send_command_to_all('imu')

    def micstop(self):
        return self.send_command_to_all('micstop')

    def play(self, filename, path):
        return self.send_command_to_all(f'play {filename} {path}')

    def reboot(self):
        return self.send_command_to_all('reboot -t activity')

    def chargestat(self):
        return self.send_command_to_all('chargestat')
    
    def time(self):
        return self.send_command_to_all('time')
    
    def rssi(self):
        return self.send_command_to_all('rssi')
    
    def setled(self, num, r, g, b):
        return self.send_command_to_all(f'setled {num} {r} {g} {b}')

    def ledtest(self):
        return self.send_command_to_all('ledtest')
    
    def sleep(self):
        return self.send_command_to_all('sleep')


# Backwards compatibility alias
Kibeam = DeviceController
KinooData = DeviceData

