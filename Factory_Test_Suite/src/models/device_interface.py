"""
Device Interface for Serial Communication
"""
import sys
import dataclasses
import serial
import threading
import time
import re
import logging
from typing import Dict, Any, List, Optional
from serial.tools import list_ports

logger = logging.getLogger(__name__)

_DEFAULT_SERIAL_SHORT_TIMEOUT = 0.1
_DEFAULT_SERIAL_LONG_TIMEOUT = 1.0

class KinooData:
    """Data structure for device responses"""
    
    def __init__(self, command: str, data: dict):
        self.command = command
        self.timestamp = time.time()  # Automatically capture timestamp
        self.data = data

class DeviceInterface:
    """Serial interface for device communication"""
    
    def __init__(self, port=None, retries=10):
        """Initialize a device interface for serial communication"""
        self._retries = retries
        self._port = port
        self.error_cnt = 0
        self.mutex = threading.Lock()
        self.debug_mode = False
        self._connection = None
        self._stop_connection_thread = threading.Event()
        self.wand_port = None
        self.wand_ports = []
        
        logger.info(f"Device Interface initialized with port: {self._port}")
        try:
            self._connect(self._port)
            self._start_connection_thread()
        except Exception as e:
            self._connection = None
            logger.error(f"Error initializing device interface: {e}")
            raise e

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self._stop_connection_thread.set()
        if hasattr(self, '_connection_thread') and self._connection_thread is not None:
            self._connection_thread.join()
        self.close_port()

    def _connect(self, port):
        """Connect to a serial port"""
        with self.mutex:
            try:
                self._connection = serial.Serial(port, baudrate=115200, timeout=1, exclusive=True)
                logger.info(f"Connected to port {port}")
                return self.connected()
            except Exception as e:
                self._connection = None
                logger.error(f"Connection failed: {e}")
                raise e

    def _start_connection_thread(self):
        """Start a thread to maintain the connection"""
        self._connection_thread = threading.Thread(target=self._maintain_connection)
        self._connection_thread.daemon = True
        self._connection_thread.start()

    def _maintain_connection(self):
        """Thread function to maintain the connection"""
        while not self._stop_connection_thread.is_set():
            if not self.connected():
                logger.warning("Device disconnected. Attempting to reconnect...")
                try:
                    while not self.serial_port_available(self._port):
                        time.sleep(0.05)
                    self._connect(self._port)
                    logger.info("Reconnected!")
                except Exception as e:
                    self.close_port()
                    self._port = None
                    logger.error(f"Reconnection failed: {e}")
                    time.sleep(5)
            else:
                time.sleep(5)

    def serial_port_available(self, port):
        """Check if a serial port is available"""
        try:
            s = serial.Serial(port)
            s.close()
            return True
        except serial.SerialException:
            return False

    def close_port(self):
        """Close the serial port"""
        logger.info(f"Closing port: {self._port}")
        try:
            self._stop_connection_thread.set()
            if self._connection:
                self._connection.close()
                self._connection = None
        except Exception as e:
            logger.error(f"Error closing port: {e}")

    def connected(self):
        """Check if the device is connected"""
        return self._connection is not None and self._connection.is_open

    def clear_errors(self):
        """Clear error counter"""
        self.error_cnt = 0

    def send_command(self, command: str, **kwargs):
        """Send a command to the device and get the response"""
        if not self.connected() or not self.mutex.acquire(blocking=False):
            logger.error(f"Cannot send command. Device not connected: {self._port}")
            return KinooData(command, {})
        
        try:
            timeout = kwargs.get("timeout", _DEFAULT_SERIAL_SHORT_TIMEOUT)
            if self._connection:
                self._connection.timeout = timeout
            command = command.strip() + "\r\n"
            find_string = kwargs.get("find_string")
            
            # Some commands should wait for "OK" response
            wait_for_ok = any(substring in command for substring in [
                "wificlear", "motionstop", "pointer", "light", "imu", 
                "playtest", "mic", "play", "play test","usbhost on","usbhost off","setled"
            ])
            
            logger.info(f"Sending Command: {command.strip()}")
            response = self._write_and_read_with_retries(command, wait_for_ok, find_string)
            return response
        finally:
            self.mutex.release()

    def _write_and_read_with_retries(self, command, wait_for_ok, find_string):
        """Write a command and read the response, with retries"""
        data = KinooData(command, {})
        if not self.connected():
            return data

        for _ in range(self._retries):
            packet = self._write_and_check_echo(command, wait_for_response=True, wait_for_ok=wait_for_ok, find_command=find_string)
            print(f"Packet received: {packet}")
            if packet and "Unrecognized command" not in packet:
                return self._handle_packets(packet, command.strip(), find_string)

        return data

    def _write_and_check_echo(self, command, wait_for_response=True, wait_for_ok=False, find_command=None, **kwargs):
        """Write a command and check for echo response"""
        print(f"Finding command: {find_command} Sending a command: {command.strip()}, wait_for_response: {wait_for_response}, wait_for_ok: {wait_for_ok}")
        try:
            # if command.strip() == "sleep":
            #     if self.connected():
            #         logger.info("Sending sleep command and gracefully shutting down connection.")
            #         if self._connection:
            #             self._connection.write(command.encode())
            #         time.sleep(1.05)
            #         self._stop_connection_thread.set()
            #         if self._connection:
            #             self._connection.close()
            #         self._connection = None
            #         print("Break: Exiting after sending sleep command")
            #         return ["sleep sent"]
            #     else:
            #         logger.warning("Device not connected while trying to send sleep.")
            #         print("Break: Exiting because device not connected for sleep")
            #         return ["not connected"]

            if self._connection:
                self._connection.write(command.encode())
            time.sleep(0.05)
            responses, empty_line_count, ok_received = [], 0, False
            match_found = False

            if wait_for_response and self._connection:
                start_time = time.time()
                if 'shipit' in command:
                    timeout = 20.0
                elif 'reboot' in command:
                    timeout = 100.0
                elif 'usbhost' in command:
                    timeout = 5.0
                elif 'sleep' in command:
                    timeout = 10.0
                else:
                    timeout = 2.0  # 2 seconds timeout for waiting for response
                while True:
                    if time.time() - start_time > timeout:
                        logger.info("Timeout reached while waiting for response in _write_and_check_echo.")
                        print("Break: Exiting due to timeout")
                        break

                    response = self._connection.readline().decode().strip()
                    time.sleep(0.01)
                    if "OK" in response:
                        ok_received = True

                    # if 'usbhost' in command:
                    #     self._connection.write(command.encode())

                    if not response:
                        empty_line_count += 1
                        if empty_line_count >= 50:
                            if self._connection:
                                self._connection.write(b"\r\n")
                            if not wait_for_ok or find_command:
                                print("Break: Exiting due to empty_line_count >= 5 and not wait_for_ok or find_command")
                                break
                    else:
                        empty_line_count = 0
                        # If find_command is provided, use regex to find in response
                        if find_command:
                            match = re.search(find_command, response)
                            if match:
                                match_str = match.group(0)
                                responses.append(match_str)
                                match_found = True
                        else:
                            responses.append(response)

                        # Stop reading if match is found
                        if match_found:
                            print(f"Break: Exiting because match found for command '{command}': {match.group(0)}")
                            break

                    if ok_received and wait_for_ok:
                        print("Break: Exiting because OK received and wait_for_ok is True")
                        break

            return self.clean_strings(responses)

        except serial.SerialException:
            logger.error("Device disconnected or communication error occurred.")
            self.close_port()
            self._start_connection_thread()
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
        return None
        """Write a command and check for echo response"""
        # try:
        #     if command.strip() == "sleep":
        #         if self.connected():
        #             logger.info("Sending sleep command and gracefully shutting down connection.")
        #             if self._connection:
        #                 self._connection.write(command.encode())
        #             time.sleep(1.05)
        #             self._stop_connection_thread.set()
        #             if self._connection:
        #                 self._connection.close()
        #             self._connection = None
        #             return ["sleep sent"]
        #         else:
        #             logger.warning("Device not connected while trying to send sleep.")
        #             return ["not connected"]

        #     if self._connection:
        #         self._connection.write(command.encode())
        #     time.sleep(0.05)
        #     responses, empty_line_count, ok_received = [], 0, False

        #     if wait_for_response and self._connection:
        #         start_time = time.time()
        #         if 'shipit' in command:
        #             timeout = 5.0
        #         elif 'reboot' in command:
        #             timeout = 60.0
        #         else:
        #             timeout = 2.0  # 1 second timeout for waiting for response
        #         while True:
        #             if time.time() - start_time > timeout:
        #                 logger.info("Timeout reached while waiting for response in _write_and_check_echo.")
        #                 break

        #             response = self._connection.readline().decode().strip()
        #             time.sleep(0.05)
        #             if "OK" in response:
        #                 ok_received = True

        #             if 'usbhost' in command:
        #                 self._connection.write(command.encode())

        #             if not response:
        #                 empty_line_count += 1
        #                 if empty_line_count >= 2:
        #                     if self._connection:
        #                         self._connection.write(b"\r\n")
        #                     if not wait_for_ok:
        #                         break
        #             else:
        #                 empty_line_count = 0
        #                 responses.append(response)

        #             if ok_received and wait_for_ok:
        #                 break

        #     return self.clean_strings(responses)

        # except serial.SerialException:
        #     logger.error("Device disconnected or communication error occurred.")
        #     self.close_port()
        #     self._start_connection_thread()
        # except Exception as e:
        #     logger.error(f"Unexpected error: {e}")
        # return None
    def read_until_match(self, search_string, timeout=2.0, max_empty_lines=2):
        """
        Read from the serial port and look for a specific string in the responses.

        Args:
            search_string (str): The string to look for in the incoming data.
            timeout (float): Maximum time in seconds to keep reading.
            max_empty_lines (int): Number of empty lines to tolerate before exiting.

        Returns:
            list: All the responses read, cleaned.
        """
        try:
            if not self._connection or not self.connected():
                logger.warning("Connection not available for reading.")
                return ["not connected"]

            responses = []
            empty_line_count = 0
            start_time = time.time()

            while True:
                if time.time() - start_time > timeout:
                    logger.info("Timeout reached while waiting for match.")
                    break

                response = self._connection.readline().decode().strip()
                print(f'Response for read_until_match: {response}')
                time.sleep(0.05)

                if not response:
                    empty_line_count += 1
                    if empty_line_count >= max_empty_lines:
                        break
                else:
                    empty_line_count = 0
                    responses.append(response)
                    if search_string in response:
                        logger.info(f"PASS Matched target string: {search_string}")
                        break
            return self.clean_strings(responses)

        except serial.SerialException:
            logger.error("Device disconnected or communication error occurred.")
            self.close_port()
            self._start_connection_thread()
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
        return None



    def clean_strings(self, strings):
        """Clean ANSI codes and newlines from strings"""
        if not strings:
            return []
        return [re.sub(r'\x1b\[.*?m', '', s).replace('\r', '').replace('\n', '') for s in strings]

    def _handle_packets(self, response_list, command, find_string):
        """Handle different response packet formats"""
        if not response_list:
            return KinooData(command, {})
            
        result_dict = {'Command': command}
        
        if command == 'mac':
            if len(response_list) > 2:
                result_dict['value'] = response_list[2]
        else:
            try:
                for response in response_list:
                    if not isinstance(response, str):
                        continue
                        
                    # Custom regex search
                    if find_string:
                        try:
                            match = re.search(find_string, response)
                            if match:
                                for group_name in match.groupdict():
                                    result_dict[group_name] = match.group(group_name)
                                if not match.groupdict():
                                    result_dict['Match'] = match.group(0)
                        except Exception as e:
                            logger.error(f"Error handling custom find_string: {e}")

                    # Command-specific handlers
                    if command == 'pbat':
                        try:
                            match = re.search(r'(\d+)%', response)
                            if match:
                                result_dict['value'] = int(match.group(1))
                        except Exception as e:
                            logger.error(f"Error handling 'pbat' command: {e}")

                    elif command == 'mwid':
                        try:
                            match = re.search(r'Device ID: (.+)$', response)
                            if match:
                                result_dict['value'] = match.group(1)
                        except Exception as e:
                            logger.error(f"Error handling 'mwid' command: {e}")
                            
                    elif command == 'mac':
                        result_dict['value'] = response

                    elif command in ['bbutton', 'sbutton']:
                        if len(response_list) > 1:
                            result_dict['value'] = response_list[1]

                    elif command == 'ip':
                        try:
                            ip_pattern = r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
                            match = re.search(ip_pattern, response)
                            if match:
                                result_dict['value'] = match.group(0)
                        except Exception as e:
                            logger.error(f"Error handling 'ip' command: {e}")

                    elif command == 'wifi':
                        if len(response_list) > 1 and 'WiFi Connected' in response_list[1]:
                            result_dict['value'] = 'WiFi Connected'
                    
                    elif command == 'rssi':
                        rssi_value = next((item for item in response_list if re.match(r"^-?\d+$", item)), None)
                        if rssi_value:
                            result_dict['value'] = int(rssi_value)
                            
                    # For I2C scan
                    elif command == 'i2c scan':
                        i2c_devices = []
                        for line in response_list:
                            if '0x' in line:
                                addr_match = re.search(r'(0x[0-9A-Fa-f]{1,2})', line)
                                if addr_match:
                                    i2c_devices.append(addr_match.group(1))
                        if i2c_devices:
                            result_dict['value'] = i2c_devices
                            
                    # For version
                    elif command == 'version':
                        result_dict['value'] = []  # Initialize as a list to store all matches

                        for line in response_list:
                            if 'Firmware:' in line:
                                version_match = re.search(r'Firmware:\s+(.+)', line)
                                if version_match:
                                    result_dict['value'].append(f"Firmware: {version_match.group(1)}")
                            elif 'Test:' in line:
                                version_match = re.search(r'Test:\s+(.+)', line)
                                if version_match:
                                    result_dict['value'].append(f"Test: {version_match.group(1)}")
                            elif 'Hardware:' in line:
                                version_match = re.search(r'Hardware:\s+(.+)', line)
                                if version_match:
                                    result_dict['value'].append(f"Hardware: {version_match.group(1)}")

                        # Optionally, join the list into a single string if needed
                        result_dict['value'] = '\n'.join(result_dict['value'])
                    # Default case - store the full response
                    else:
                        if 'value' not in result_dict:
                            result_dict['value'] = '\n'.join(response_list)
                            
            except Exception as e:
                logger.error(f"Error processing response: {e}")
                
        return KinooData(command, result_dict)