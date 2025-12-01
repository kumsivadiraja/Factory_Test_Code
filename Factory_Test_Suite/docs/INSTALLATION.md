# Installation Guide - Factory Test Suite

This comprehensive installation guide covers setting up the Factory Test Suite on both Windows and Mac systems.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Windows Installation](#windows-installation)
3. [Mac Installation](#mac-installation)
4. [Hardware Setup](#hardware-setup)
5. [Configuration](#configuration)
6. [Verification](#verification)
7. [Troubleshooting](#troubleshooting)

## System Requirements

### Minimum System Requirements

**Windows:**
- Windows 10 or later (64-bit)
- 4 GB RAM minimum, 8 GB recommended
- 2 GB free disk space
- USB 2.0 or 3.0 ports
- Administrative privileges

**Mac:**
- macOS 10.14 (Mojave) or later
- 4 GB RAM minimum, 8 GB recommended
- 2 GB free disk space
- USB 2.0 or 3.0 ports
- Administrative privileges

### Required Hardware

- **DMM6500**: Keithley DMM6500 Digital Multimeter
- **NI-6002/6003**: National Instruments USB-6002 or USB-6003
- **Relay Board**: Custom relay control board
- **LED Analyzer**: LED testing device
- **Test Fixture**: PCBA test fixture

## Windows Installation

### Step 1: Install Python

1. **Download Python 3.7+**:
   - Go to [python.org](https://www.python.org/downloads/)
   - Download Python 3.7 or later
   - **Important**: Check "Add Python to PATH" during installation

2. **Verify Python Installation**:
   ```cmd
   python --version
   pip --version
   ```

### Step 2: Install Python Dependencies

1. **Open Command Prompt as Administrator**
2. **Navigate to the Factory_Test_Suite directory**:
   ```cmd
   cd "C:\path\to\Factory_Test_Suite"
   ```

3. **Install required packages**:
   ```cmd
   pip install -r requirements.txt
   ```

4. **Install additional packages if needed**:
   ```cmd
   pip install PyQt5 pyvisa numpy requests PyYAML
   ```

### Step 3: Install Hardware Drivers

#### NI-DAQmx Driver Installation

1. **Download NI-DAQmx**:
   - Go to [National Instruments](https://www.ni.com/en-us/support/downloads/drivers/download.ni-daqmx.html)
   - Download NI-DAQmx Base or NI-DAQmx
   - Choose the appropriate version for your system

2. **Install NI-DAQmx**:
   - Run the installer as Administrator
   - Follow the installation wizard
   - Restart the computer after installation

3. **Verify Installation**:
   - Open NI-MAX (Measurement & Automation Explorer)
   - Check if your device appears under "Devices and Interfaces"
   - Device should show as "Dev1" or similar

#### VISA Runtime Installation

1. **Download Keysight IO Libraries Suite**:
   - Go to [Keysight IO Libraries Suite](https://www.keysight.com/us/en/lib/software-detail/computer-software/io-libraries-suite-downloads-2175637.html)
   - Download the latest version

2. **Install VISA Runtime**:
   - Run the installer as Administrator
   - Follow the installation wizard
   - Restart the computer after installation

3. **Verify Installation**:
   - Open Keysight IO Libraries Suite
   - Check if your DMM6500 appears in the device list
   - Note the VISA resource string

### Step 4: Hardware Connection

#### DMM6500 Connection

1. **Connect DMM6500**:
   - Connect USB cable to computer
   - Power on the DMM6500
   - Wait for Windows to recognize the device

2. **Verify Connection**:
   - Open Keysight IO Libraries Suite
   - Look for device with resource string like: `USB0::0x05E6::0x6500::04424117::INSTR`
   - Note this resource string for configuration

#### NI-6002 Connection

1. **Connect NI-6002**:
   - Connect USB cable to computer
   - Wait for Windows to recognize the device

2. **Verify Connection**:
   - Open NI-MAX
   - Look for device under "Devices and Interfaces"
   - Device should show as "Dev1" or similar

#### Relay Board Connection

1. **Connect Relay Board**:
   - Connect to COM3 (or available COM port)
   - Set baud rate to 9600
   - Note the COM port number

2. **Verify Connection**:
   - Open Device Manager
   - Look for "Ports (COM & LPT)"
   - Note the COM port number

#### LED Analyzer Connection

1. **Connect LED Analyzer**:
   - Connect to available COM port
   - Set baud rate to 19200
   - Note the COM port number

2. **Verify Connection**:
   - Open Device Manager
   - Look for "Ports (COM & LPT)"
   - Note the COM port number

### Step 5: Configuration

1. **Edit SetUp.ini**:
   ```ini
   [SET]
   station = PT
   station_no = PT01
   isuploadtoserver = 1
   debug = 1
   visa_ip = USB0::0x05E6::0x6500::04424117::INSTR
   timeout = 250
   mes_ip = 10.33.20.134
   port = 8033
   
   [RELAYBOARD]
   com=COM3
   baudrate=9600
   
   [LEDANALYZER]
   com=COM13
   baudrate=19200
   ```

2. **Configure MES Settings** (if applicable):
   - Update `mes_ip` with your MES server IP
   - Update `port` with your MES server port
   - Update `station` and `station_no` with your station information

## Mac Installation

### Step 1: Install Python

1. **Install Python 3.7+**:
   ```bash
   # Using Homebrew (recommended)
   brew install python3
   
   # Or download from python.org
   # Go to https://www.python.org/downloads/
   # Download Python 3.7 or later
   ```

2. **Verify Python Installation**:
   ```bash
   python3 --version
   pip3 --version
   ```

### Step 2: Install Python Dependencies

1. **Open Terminal**
2. **Navigate to the Factory_Test_Suite directory**:
   ```bash
   cd "/path/to/Factory_Test_Suite"
   ```

3. **Install required packages**:
   ```bash
   pip3 install -r requirements.txt
   ```

4. **Install additional packages if needed**:
   ```bash
   pip3 install PyQt5 pyvisa numpy requests PyYAML
   ```

### Step 3: Install Hardware Drivers

#### NI-DAQmx Driver Installation (Limited Mac Support)

1. **Check Compatibility**:
   - NI-DAQmx has limited Mac support
   - Check [National Instruments Mac Support](https://www.ni.com/en-us/support/downloads/drivers/download.ni-daqmx.html)
   - Consider using NI-DAQmx Base if available

2. **Install NI-DAQmx Base** (if available):
   - Download from National Instruments
   - Follow installation instructions
   - Note: Some features may not be available on Mac

#### VISA Runtime Installation

1. **Download Keysight IO Libraries Suite for Mac**:
   - Go to [Keysight IO Libraries Suite](https://www.keysight.com/us/en/lib/software-detail/computer-software/io-libraries-suite-downloads-2175637.html)
   - Download the Mac version

2. **Install VISA Runtime**:
   - Run the installer
   - Follow the installation wizard
   - Restart the computer after installation

3. **Verify Installation**:
   - Open Keysight IO Libraries Suite
   - Check if your DMM6500 appears in the device list
   - Note the VISA resource string

### Step 4: Hardware Connection

#### DMM6500 Connection

1. **Connect DMM6500**:
   - Connect USB cable to computer
   - Power on the DMM6500
   - Wait for macOS to recognize the device

2. **Verify Connection**:
   - Open Keysight IO Libraries Suite
   - Look for device with resource string like: `USB0::0x05E6::0x6500::04424117::INSTR`
   - Note this resource string for configuration

#### NI-6002 Connection (if supported)

1. **Connect NI-6002**:
   - Connect USB cable to computer
   - Wait for macOS to recognize the device

2. **Verify Connection**:
   - Open NI-MAX (if available)
   - Look for device under "Devices and Interfaces"
   - Device should show as "Dev1" or similar

#### Relay Board Connection

1. **Connect Relay Board**:
   - Connect to USB-to-serial adapter
   - Note the device path (e.g., `/dev/tty.usbserial-XXXX`)

2. **Verify Connection**:
   ```bash
   ls /dev/tty.usb*
   # Note the device path
   ```

#### LED Analyzer Connection

1. **Connect LED Analyzer**:
   - Connect to USB-to-serial adapter
   - Note the device path (e.g., `/dev/tty.usbserial-YYYY`)

2. **Verify Connection**:
   ```bash
   ls /dev/tty.usb*
   # Note the device path
   ```

### Step 5: Configuration

1. **Edit SetUp.ini**:
   ```ini
   [SET]
   station = PT
   station_no = PT01
   isuploadtoserver = 1
   debug = 1
   visa_ip = USB0::0x05E6::0x6500::04424117::INSTR
   timeout = 250
   mes_ip = 10.33.20.134
   port = 8033
   
   [RELAYBOARD]
   com=/dev/tty.usbserial-XXXX
   baudrate=9600
   
   [LEDANALYZER]
   com=/dev/tty.usbserial-YYYY
   baudrate=19200
   ```

2. **Set Serial Port Permissions**:
   ```bash
   sudo chmod 666 /dev/tty.usbserial-XXXX
   sudo chmod 666 /dev/tty.usbserial-YYYY
   ```

3. **Configure MES Settings** (if applicable):
   - Update `mes_ip` with your MES server IP
   - Update `port` with your MES server port
   - Update `station` and `station_no` with your station information

## Hardware Setup

### Test Fixture Setup

1. **Connect PCBA to Test Fixture**:
   - Ensure proper alignment
   - Check all connections are secure
   - Verify power connections

2. **Connect Test Fixture to Hardware**:
   - Connect voltage measurement points to NI-6002
   - Connect current measurement points to DMM6500
   - Connect control signals to relay board
   - Connect LED outputs to LED analyzer

### Power Supply Setup

1. **Configure Power Supplies**:
   - Set voltage levels according to test requirements
   - Enable current limiting
   - Verify output voltage and current

2. **Connect Power to PCBA**:
   - Connect main power supply
   - Connect battery (if applicable)
   - Verify power sequencing

## Configuration

### Test Sequence Configuration

1. **Edit Test Sequences**:
   - Open `sequences/PCBA_Test.json`
   - Modify test parameters as needed
   - Add or remove test steps

2. **Configure Test Limits**:
   - Set voltage limits for each rail
   - Set current limits for standby and sleep
   - Set timing parameters

### MES Integration Configuration

1. **Configure MES Settings**:
   - Update server IP and port
   - Configure station identification
   - Set up test result routing

2. **Configure Database Settings**:
   - Set up database connection
   - Configure result storage
   - Set up data retention policies

## Verification

### Step 1: Hardware Verification

1. **Test DMM6500 Connection**:
   ```python
   from src.models.Test_Dmm import DMM6500
   dmm = DMM6500()
   dmm.connect()
   print("DMM6500 connected successfully")
   ```

2. **Test NI-6002 Connection**:
   ```python
   from src.models.NI_6002 import NI6002Driver
   daq = NI6002Driver()
   print("NI-6002 driver loaded successfully")
   ```

3. **Test Serial Connections**:
   - Check COM port availability
   - Verify baud rate settings
   - Test communication

### Step 2: Software Verification

1. **Run Basic Test**:
   ```bash
   python simple_sequence_runner.py
   ```

2. **Load Test Sequence**:
   - Select a test sequence
   - Verify all tests are loaded
   - Check test parameters

3. **Run Test Sequence**:
   - Enter test serial number
   - Run test sequence
   - Verify results

### Step 3: Integration Verification

1. **Test MES Connection**:
   - Verify network connectivity
   - Test MES server communication
   - Check result upload

2. **Test Database Connection**:
   - Verify database connectivity
   - Test result storage
   - Check data retrieval

## Troubleshooting

### Common Windows Issues

**Issue**: "No module named 'PyQt5'"
- **Solution**: `pip install PyQt5`

**Issue**: "VISA resource not found"
- **Solution**: Check DMM6500 connection and VISA resource string

**Issue**: "NI-DAQmx not found"
- **Solution**: Install NI-DAQmx drivers and verify device in NI-MAX

**Issue**: "Serial port access denied"
- **Solution**: Run as Administrator or check COM port permissions

**Issue**: "Permission denied for COM port"
- **Solution**: Check device permissions in Device Manager

### Common Mac Issues

**Issue**: "No module named 'PyQt5'"
- **Solution**: `pip3 install PyQt5`

**Issue**: "VISA resource not found"
- **Solution**: Install Keysight IO Libraries Suite and check VISA resource string

**Issue**: "Serial port not found"
- **Solution**: Check serial port path in SetUp.ini

**Issue**: "Permission denied for serial port"
- **Solution**: `sudo chmod 666 /dev/tty.usbserial-XXXX`

**Issue**: "NI-DAQmx not supported"
- **Solution**: Use NI-DAQmx Base or consider alternative hardware

### General Issues

**Issue**: "Test sequence not found"
- **Solution**: Ensure JSON files are in the `sequences/` directory

**Issue**: "Hardware initialization failed"
- **Solution**: Check hardware connections and driver installation

**Issue**: "MES connection failed"
- **Solution**: Check network connectivity and MES server settings

**Issue**: "Database connection failed"
- **Solution**: Check database server connectivity and credentials

### Advanced Troubleshooting

1. **Check Log Files**:
   - Review console output for error messages
   - Check system logs for hardware issues
   - Verify driver installation

2. **Hardware Diagnostics**:
   - Test each hardware component individually
   - Verify power supply outputs
   - Check signal integrity

3. **Network Diagnostics**:
   - Test network connectivity
   - Verify MES server accessibility
   - Check firewall settings

4. **Software Diagnostics**:
   - Verify Python installation
   - Check package versions
   - Test individual modules

## Support

For additional support:
1. Check the [Quick Start Guide](QUICKSTART.md)
2. Review the [Usage Documentation](USAGE.md)
3. Contact technical support
4. Check hardware documentation

---

**Note**: This installation guide assumes you have the necessary hardware and administrative privileges. Some steps may require additional configuration based on your specific setup.
