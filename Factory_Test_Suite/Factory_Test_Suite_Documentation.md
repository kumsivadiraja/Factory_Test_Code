# Factory Test Suite - Complete Documentation

**Version**: 1.0  
**Date**: 2024  
**Platform**: Windows, Mac  
**Purpose**: PCBA Factory Testing Software

---

## Table of Contents

1. [Overview](#overview)
2. [System Requirements](#system-requirements)
3. [Installation Guide](#installation-guide)
4. [Quick Start Guide](#quick-start-guide)
5. [Usage Documentation](#usage-documentation)
6. [Hardware Configuration](#hardware-configuration)
7. [Test Sequences](#test-sequences)
8. [MES Integration](#mes-integration)
9. [Troubleshooting](#troubleshooting)
10. [Appendices](#appendices)

---

## Overview

The Factory Test Suite is a comprehensive production testing application designed for PCBA (Printed Circuit Board Assembly) testing. It provides a GUI interface, hardware integration, and MES connectivity for automated factory testing.

### Key Features

- **GUI Interface**: PyQt5-based graphical user interface for easy operation
- **Hardware Integration**: Support for DMM6500, NI-6002, NIDAQ devices
- **Test Sequences**: JSON-configurable test sequences
- **MES Integration**: Manufacturing Execution System connectivity
- **Database Integration**: Test result storage and tracking
- **Screenshot Capture**: Automatic test result documentation

### Hardware Support

- **DMM6500**: Digital multimeter for voltage and current measurements
- **NI-6002**: National Instruments data acquisition device
- **NIDAQ**: National Instruments DAQ for analog/digital I/O
- **Relay Board**: Control board for test fixture switching
- **LED Analyzer**: LED testing and verification
- **Serial Communication**: Device communication via serial ports

### Test Capabilities

- **Voltage Testing**: Multiple voltage rail testing (V1p8, V4p5, V3V3, V1p5, V2p7)
- **Current Testing**: Standby and sleep current measurements
- **Battery Testing**: Battery percentage and voltage verification
- **Firmware Testing**: Version and hardware verification
- **I2C Testing**: I2C device detection and scanning
- **eMMC Testing**: Storage verification and file system checks
- **LED Testing**: LED sequence and color verification
- **Button Testing**: Physical button press verification
- **Audio Testing**: Audio output measurement and verification
- **USB Testing**: USB host functionality verification

---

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

### Software Requirements

- **Python 3.7+**: Python runtime environment
- **PyQt5**: GUI framework
- **PyVISA**: VISA communication library
- **NI-DAQmx**: National Instruments DAQ driver
- **NumPy**: Numerical computing library
- **Requests**: HTTP communication library
- **PyYAML**: YAML configuration support

---

## Installation Guide

### Windows Installation

#### Step 1: Install Python

1. **Download Python 3.7+**:
   - Go to [python.org](https://www.python.org/downloads/)
   - Download Python 3.7 or later
   - **Important**: Check "Add Python to PATH" during installation

2. **Verify Python Installation**:
   ```cmd
   python --version
   pip --version
   ```

#### Step 2: Install Python Dependencies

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

#### Step 3: Install Hardware Drivers

**NI-DAQmx Driver Installation:**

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

**VISA Runtime Installation:**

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

#### Step 4: Hardware Connection

**DMM6500 Connection:**
1. Connect USB cable to computer
2. Power on the DMM6500
3. Wait for Windows to recognize the device
4. Note the VISA resource string (e.g., `USB0::0x05E6::0x6500::04424117::INSTR`)

**NI-6002 Connection:**
1. Connect USB cable to computer
2. Wait for Windows to recognize the device
3. Verify in NI-MAX as "Dev1" or similar

**Relay Board Connection:**
1. Connect to COM3 (or available COM port)
2. Set baud rate to 9600
3. Note the COM port number

**LED Analyzer Connection:**
1. Connect to available COM port
2. Set baud rate to 19200
3. Note the COM port number

#### Step 5: Configuration

Edit `src/models/SetUp.ini`:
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

### Mac Installation

#### Step 1: Install Python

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

#### Step 2: Install Python Dependencies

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

#### Step 3: Install Hardware Drivers

**NI-DAQmx Driver Installation (Limited Mac Support):**

1. **Check Compatibility**:
   - NI-DAQmx has limited Mac support
   - Check [National Instruments Mac Support](https://www.ni.com/en-us/support/downloads/drivers/download.ni-daqmx.html)
   - Consider using NI-DAQmx Base if available

2. **Install NI-DAQmx Base** (if available):
   - Download from National Instruments
   - Follow installation instructions
   - Note: Some features may not be available on Mac

**VISA Runtime Installation:**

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

#### Step 4: Hardware Connection

**DMM6500 Connection:**
1. Connect USB cable to computer
2. Power on the DMM6500
3. Wait for macOS to recognize the device
4. Note the VISA resource string

**NI-6002 Connection (if supported):**
1. Connect USB cable to computer
2. Wait for macOS to recognize the device
3. Verify in NI-MAX (if available)

**Relay Board Connection:**
1. Connect to USB-to-serial adapter
2. Note the device path (e.g., `/dev/tty.usbserial-XXXX`)

**LED Analyzer Connection:**
1. Connect to USB-to-serial adapter
2. Note the device path (e.g., `/dev/tty.usbserial-YYYY`)

#### Step 5: Configuration

Edit `src/models/SetUp.ini` with Mac-specific settings:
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

Set Serial Port Permissions:
```bash
sudo chmod 666 /dev/tty.usbserial-XXXX
sudo chmod 666 /dev/tty.usbserial-YYYY
```

---

## Quick Start Guide

### Launching the Application

**Windows:**
```cmd
cd "C:\path\to\Factory_Test_Suite"
python simple_sequence_runner.py
```

**Mac:**
```bash
cd "/path/to/Factory_Test_Suite"
python3 simple_sequence_runner.py
```

### First Run

#### 1. Launch the Application

When you first run the application, you'll see the main GUI window with:
- **Current Sequence**: Shows "No sequence selected"
- **DUT Serial Number**: Input field for device serial number
- **Run Test Sequence**: Button (disabled until sequence is loaded)
- **Test Sequence Table**: Shows test steps and results

#### 2. Load a Test Sequence

1. Click **Settings** → **Select Test Sequence**
2. Choose a test sequence from the dialog (e.g., "PCBA_Test")
3. The sequence will load and display all test steps
4. The "Run Test Sequence" button will become enabled

#### 3. Run a Test

1. Enter a DUT (Device Under Test) serial number
2. Click **Run Test Sequence**
3. Watch the test progress in real-time
4. View results in the table (PASS/FAIL status)

### Common Issues and Solutions

#### Windows Issues

**Issue**: "No module named 'PyQt5'"
- **Solution**: Install PyQt5: `pip install PyQt5`

**Issue**: "VISA resource not found"
- **Solution**: Check DMM6500 connection and VISA resource string in SetUp.ini

**Issue**: "NI-DAQmx not found"
- **Solution**: Install NI-DAQmx drivers and verify device in NI-MAX

**Issue**: "Serial port access denied"
- **Solution**: Run as Administrator or check COM port permissions

#### Mac Issues

**Issue**: "No module named 'PyQt5'"
- **Solution**: Install PyQt5: `pip3 install PyQt5`

**Issue**: "VISA resource not found"
- **Solution**: Install Keysight IO Libraries Suite and check VISA resource string

**Issue**: "Serial port not found"
- **Solution**: Check serial port path in SetUp.ini (e.g., `/dev/tty.usbserial-XXXX`)

**Issue**: "Permission denied for serial port"
- **Solution**: Add user to dialout group: `sudo usermod -a -G dialout $USER`

#### General Issues

**Issue**: "Test sequence not found"
- **Solution**: Ensure JSON files are in the `sequences/` directory

**Issue**: "Hardware initialization failed"
- **Solution**: Check hardware connections and driver installation

**Issue**: "MES connection failed"
- **Solution**: Check network connectivity and MES server settings

---

## Usage Documentation

### User Interface

#### Main Window Components

The main window consists of several key components:

1. **Menu Bar**
   - **Settings Menu**: Contains sequence selection and configuration options
   - **Help Menu**: Access to documentation and support

2. **Header Section**
   - **Current Sequence**: Shows the currently loaded test sequence
   - **Sequence Info**: Displays number of tests in the sequence

3. **Input Section**
   - **DUT Serial Number**: Input field for device serial number
   - **Run Test Sequence**: Button to start test execution

4. **Results Table**
   - **Test Description**: Name and description of each test
   - **Value**: Measured or expected value
   - **Status**: PASS/FAIL/WARNING status

5. **Status Section**
   - **Status Label**: Current operation status
   - **Progress Information**: Real-time test progress

#### Navigation

**Loading a Test Sequence:**
1. Click **Settings** → **Select Test Sequence**
2. Choose a test sequence from the dialog
3. Click **OK** to load the sequence
4. Verify loading in the header section

**Running a Test:**
1. Enter or scan the DUT serial number
2. Click **Run Test Sequence** button
3. Monitor progress in the status section
4. View results in the results table

### Test Sequences

#### Understanding Test Sequences

Test sequences are defined in JSON files and contain:
- **Test Steps**: Individual test operations
- **Parameters**: Test-specific configuration
- **Limits**: Pass/fail criteria
- **Dependencies**: Test execution order

#### Available Test Types

1. **Hardware Initialization Tests**
   - `initialize_pcba_hardware`: Initialize all test hardware
   - `initialize_hardware`: Initialize MES and database connections

2. **Voltage Tests**
   - `read_voltage`: Measure voltage rails (V1p8, V4p5, V3V3, V1p5, V2p7)
   - Voltage Limits: Configurable min/max values
   - Measurement Accuracy: High-precision voltage measurement

3. **Current Tests**
   - `measure_currents`: Measure standby and sleep currents
   - Current Types: Standby, sleep, and operational currents
   - Current Limits: Configurable current thresholds

4. **Battery Tests**
   - `battery_percentage`: Check battery charge level
   - `battery_voltage`: Measure battery voltage
   - Battery Limits: Configurable battery thresholds

5. **Firmware Tests**
   - `firmware_version`: Verify firmware version
   - Version Checking: Compare against expected versions
   - Hardware Version: Verify hardware revision

6. **Communication Tests**
   - `i2c_scan`: Scan I2C devices
   - Device Detection: Verify I2C device presence
   - Address Verification: Check device addresses

7. **Storage Tests**
   - `emmc_check`: Verify eMMC storage
   - File System: Check file system integrity
   - Storage Verification: Verify storage functionality

8. **LED Tests**
   - `led_sequence_auto`: Automated LED testing
   - Color Verification: Check LED colors and brightness
   - Sequence Testing: Verify LED patterns

9. **Button Tests**
   - `command_verification`: Manual button press verification
   - Button Types: Big button, small button, volume button, power button
   - Manual Verification: User interaction required

10. **Audio Tests**
    - `measure_audio`: Audio output measurement
    - Audio Types: Headphone and speaker testing
    - Audio Verification: Verify audio output quality

11. **USB Tests**
    - `usb_host`: USB host functionality verification
    - USB Voltage: Check USB voltage levels
    - USB Functionality: Verify USB operations

#### Creating Custom Test Sequences

**JSON Structure:**
```json
[
  {
    "name": "test_name",
    "description": "Test description",
    "limits": {
      "min": 1.0,
      "max": 5.0
    },
    "operator": "between"
  }
]
```

**Test Parameters:**
- `name`: Test function name
- `description`: Human-readable description
- `limits`: Pass/fail criteria
- `operator`: Comparison operator
- `timeout`: Test timeout value
- `retries`: Number of retry attempts

**Example Custom Sequence:**
```json
[
  {
    "name": "read_voltage",
    "description": "V1p8 Voltage Test",
    "voltage_name": "V1p8",
    "limits": {
      "voltages": {
        "V1p8": { "min": 1.62, "max": 1.98 }
      }
    }
  },
  {
    "name": "battery_percentage",
    "description": "Battery Level Test",
    "limits": {
      "LSL": 30,
      "USL": 100
    },
    "operator": ">="
  }
]
```

### Hardware Operations

#### Hardware Initialization

**DMM6500 Setup:**
- Connection: USB connection to computer
- Configuration: VISA resource string setup
- Calibration: Verify measurement accuracy
- Range Setting: Configure measurement ranges

**NI-6002 Setup:**
- Connection: USB connection to computer
- Device Recognition: Verify device in NI-MAX
- Channel Configuration: Set up analog input channels
- Timing Configuration: Configure sampling rates

**Relay Board Setup:**
- Serial Connection: COM port configuration
- Baud Rate: 9600 baud rate setting
- Relay Control: Test relay switching
- Power Control: Verify power switching

**LED Analyzer Setup:**
- Serial Connection: COM port configuration
- Baud Rate: 19200 baud rate setting
- Color Measurement: Verify color measurement
- Brightness Testing: Test brightness measurement

#### Hardware Verification

**Connection Testing:**
- DMM6500: Test voltage measurement
- NI-6002: Test analog input
- Relay Board: Test relay switching
- LED Analyzer: Test color measurement

**Calibration Verification:**
- Voltage Accuracy: Verify voltage measurements
- Current Accuracy: Verify current measurements
- Timing Accuracy: Verify timing measurements
- Signal Integrity: Check signal quality

### Test Execution

#### Test Sequence Execution

**Pre-Test Setup:**
- Hardware Initialization: Initialize all hardware
- Fixture Setup: Prepare test fixture
- DUT Placement: Place device under test
- Power On: Apply power to DUT

**Test Execution:**
- Sequential Testing: Execute tests in order
- Real-time Monitoring: Monitor test progress
- Error Handling: Handle test failures
- Manual Verification: Handle manual tests

**Post-Test Cleanup:**
- Hardware Cleanup: Reset hardware state
- Fixture Cleanup: Reset test fixture
- DUT Removal: Remove device under test
- Power Off: Turn off power supplies

#### Test Result Processing

**Result Collection:**
- Measurement Values: Collect measured values
- Status Determination: Determine pass/fail status
- Error Handling: Handle test errors
- Manual Verification: Process manual verifications

**Result Validation:**
- Limit Checking: Compare against limits
- Status Assignment: Assign pass/fail status
- Error Reporting: Report test errors
- Result Logging: Log test results

**Result Storage:**
- Local Storage: Save results locally
- Database Storage: Store in database
- MES Upload: Upload to MES system
- Report Generation: Generate test reports

### Results Management

#### Test Result Types

**Pass Results:**
- Status: PASS
- Value: Measured value
- Message: Success message
- Timestamp: Test completion time

**Fail Results:**
- Status: FAIL
- Value: Measured value
- Message: Failure message
- Error Code: Error identification

**Warning Results:**
- Status: WARNING
- Value: Measured value
- Message: Warning message
- Recommendation: Suggested action

**Manual Verification Results:**
- Status: MANUAL_VERIFY
- Value: Verification result
- Message: Verification message
- User Input: User verification

#### Result Storage

**Local Storage:**
- JSON Files: Test results in JSON format
- File Naming: Serial number and timestamp
- Directory Structure: Organized by date
- Backup: Regular backup of results

**Database Storage:**
- Database Connection: Connect to database
- Table Structure: Organized data storage
- Data Integrity: Ensure data consistency
- Query Support: Support for data queries

**MES Integration:**
- MES Upload: Upload results to MES
- Status Reporting: Report test status
- Error Handling: Handle upload errors
- Retry Logic: Retry failed uploads

#### Report Generation

**Test Reports:**
- JSON Format: Machine-readable format
- Human Readable: Formatted for operators
- Summary Information: Test summary
- Detailed Results: Individual test results

**Screenshot Capture:**
- Automatic Capture: Capture test screenshots
- Manual Capture: Manual screenshot capture
- Image Storage: Store screenshot images
- Image Annotation: Annotate images

**Data Export:**
- CSV Export: Export to CSV format
- Excel Export: Export to Excel format
- PDF Export: Export to PDF format
- Custom Formats: Support custom formats

---

## Hardware Configuration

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

### Configuration Files

#### SetUp.ini Configuration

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
logserveripandpath = \\10.33.23.11\LogData\Nokia\Nokia_NK44
logserverloginuser = log_admin
logserverpwd = LuxShare202#()!!
serverlogpath = Z:
testlogpath = C:\Backup

[RELAYBOARD]
com=COM3
baudrate=9600

[LEDANALYZER]
com=COM13
baudrate=19200

[COUNT]
testpass_num = 0
testfail_num = 21
date = 2025-04-26
```

#### Test Sequence Configuration

Test sequences are configured in JSON files in the `sequences/` directory:

**PCBA_Test.json Structure:**
```json
[
  {
    "name": "initialize_pcba_hardware",
    "description": "Initialize hardware connection for all test Hardware"
  },
  {
    "name": "initialize_hardware",
    "station": "PCBA FT02",
    "url": "10.33.20.134",
    "port": "8033",
    "mes_enable": true,
    "db_enable": true,
    "db_label": "PCBA",
    "description": "Initialize hardware connection"
  },
  {
    "name": "read_voltage",
    "description": "V1p8 Voltage Test",
    "voltage_name": "V1p8",
    "limits": {
      "voltages": {
        "V1p8": { "min": 1.62, "max": 1.98 }
      }
    }
  }
]
```

---

## Test Sequences

### Standard Test Sequence (PCBA_Test.json)

The standard PCBA test sequence includes the following tests:

1. **Hardware Initialization**
   - Initialize PCBA hardware
   - Initialize MES and database connections

2. **Voltage Tests**
   - V1p8 Voltage Test (1.62V - 1.98V)
   - V4p5 Voltage Test (4.05V - 4.95V)
   - V3V3 Voltage Test (2.97V - 3.63V)
   - V1p5 Voltage Test (1.45V - 1.68V)
   - V2p7 Voltage Test (2.43V - 2.97V)

3. **Battery Tests**
   - Battery Level Test (30% - 100%)
   - Battery Voltage Test (3.5V - 4.8V)

4. **Firmware Tests**
   - Firmware Version Test
   - Hardware Version Test

5. **Communication Tests**
   - I2C Device Detection
   - Expected devices: 0x8, 0x1A, 0x33, 0x3C, 0x43, 0x47, 0x55

6. **Storage Tests**
   - eMMC Check
   - File system verification
   - SHA-1 hash verification

7. **Current Tests**
   - Standby Current Test (0.1mA - 0.5mA)
   - Sleep Current Test (0.00001mA - 0.0005mA)

8. **LED Tests**
   - LED sequence auto test
   - Color verification for 5 LEDs

9. **Button Tests**
   - Big Button Press Test
   - Small Button Press Test
   - Volume Button Press Test
   - Power Button Press Test

10. **Audio Tests**
    - Headphone Audio Measurement
    - Speaker output verification

11. **USB Tests**
    - USB Host Functionality
    - USB voltage verification (2V - 5.2V)

### Creating Custom Test Sequences

#### JSON Structure

```json
[
  {
    "name": "test_name",
    "description": "Test description",
    "limits": {
      "min": 1.0,
      "max": 5.0
    },
    "operator": "between"
  }
]
```

#### Test Parameters

- `name`: Test function name
- `description`: Human-readable description
- `limits`: Pass/fail criteria
- `operator`: Comparison operator
- `timeout`: Test timeout value
- `retries`: Number of retry attempts

#### Example Custom Sequence

```json
[
  {
    "name": "read_voltage",
    "description": "V1p8 Voltage Test",
    "voltage_name": "V1p8",
    "limits": {
      "voltages": {
        "V1p8": { "min": 1.62, "max": 1.98 }
      }
    }
  },
  {
    "name": "battery_percentage",
    "description": "Battery Level Test",
    "limits": {
      "LSL": 30,
      "USL": 100
    },
    "operator": ">="
  }
]
```

---

## MES Integration

### MES Configuration

#### Server Settings
- **Server IP**: MES server IP address
- **Port Number**: MES server port
- **Protocol**: HTTP/HTTPS protocol
- **Authentication**: Server authentication

#### Station Configuration
- **Station ID**: Unique station identifier
- **Station Name**: Human-readable station name
- **Location**: Physical location
- **Operator**: Operator identification

#### Test Configuration
- **Test Types**: Supported test types
- **Test Limits**: Test limit configuration
- **Test Sequences**: Available test sequences
- **Test Parameters**: Test parameter configuration

### MES Operations

#### Connection Testing
- **Network Connectivity**: Test network connection
- **Server Accessibility**: Verify server access
- **Authentication**: Test authentication
- **Response Time**: Measure response time

#### Data Upload
- **Test Results**: Upload test results
- **Status Updates**: Update test status
- **Error Reporting**: Report test errors
- **Retry Logic**: Retry failed uploads

#### Data Synchronization
- **Real-time Sync**: Real-time data sync
- **Batch Sync**: Batch data synchronization
- **Conflict Resolution**: Handle data conflicts
- **Data Validation**: Validate uploaded data

### MES Error Handling

#### Connection Errors
- **Network Issues**: Handle network problems
- **Server Errors**: Handle server errors
- **Timeout Handling**: Handle timeouts
- **Retry Logic**: Implement retry logic

#### Data Errors
- **Validation Errors**: Handle validation errors
- **Format Errors**: Handle format errors
- **Missing Data**: Handle missing data
- **Corruption**: Handle data corruption

#### Authentication Errors
- **Login Failures**: Handle login failures
- **Permission Errors**: Handle permission errors
- **Session Expiry**: Handle session expiry
- **Re-authentication**: Implement re-authentication

---

## Troubleshooting

### Common Issues

#### Hardware Issues
- **Connection Problems**: Hardware connection issues
- **Driver Issues**: Hardware driver problems
- **Calibration Issues**: Hardware calibration problems
- **Power Issues**: Power supply problems

#### Software Issues
- **Installation Problems**: Software installation issues
- **Configuration Issues**: Configuration problems
- **Permission Issues**: Permission problems
- **Compatibility Issues**: Compatibility problems

#### Network Issues
- **Connectivity Problems**: Network connectivity issues
- **Server Issues**: Server connection problems
- **Firewall Issues**: Firewall configuration problems
- **DNS Issues**: DNS resolution problems

### Troubleshooting Steps

#### Hardware Troubleshooting
- **Check Connections**: Verify hardware connections
- **Test Hardware**: Test individual hardware components
- **Check Drivers**: Verify hardware drivers
- **Check Power**: Verify power supplies

#### Software Troubleshooting
- **Check Installation**: Verify software installation
- **Check Configuration**: Verify configuration files
- **Check Permissions**: Verify file permissions
- **Check Dependencies**: Verify software dependencies

#### Network Troubleshooting
- **Test Connectivity**: Test network connectivity
- **Check Firewall**: Check firewall settings
- **Check DNS**: Check DNS resolution
- **Check Server**: Check server status

### Error Resolution

#### Hardware Errors
- **Connection Errors**: Fix connection problems
- **Driver Errors**: Fix driver problems
- **Calibration Errors**: Fix calibration problems
- **Power Errors**: Fix power problems

#### Software Errors
- **Installation Errors**: Fix installation problems
- **Configuration Errors**: Fix configuration problems
- **Permission Errors**: Fix permission problems
- **Compatibility Errors**: Fix compatibility problems

#### Network Errors
- **Connectivity Errors**: Fix connectivity problems
- **Server Errors**: Fix server problems
- **Firewall Errors**: Fix firewall problems
- **DNS Errors**: Fix DNS problems

---

## Appendices

### Appendix A: File Structure

```
Factory_Test_Suite/
├── sequences/                 # Test sequence JSON files
│   ├── PCBA_Test.json        # Main PCBA test sequence
│   └── Untitled-1            # Additional test sequences
├── src/
│   ├── models/               # Hardware interface modules
│   │   ├── device_interface.py
│   │   ├── device.py
│   │   ├── HttpRequest.py
│   │   ├── data_uploader.py
│   │   ├── myserial_config.py
│   │   ├── NI_6002.py
│   │   ├── Nidaq.py
│   │   ├── Test_Dmm.py
│   │   └── SetUp.ini
│   ├── tests/                # Test implementation modules
│   │   └── basic_tests.py
│   ├── test_framework/       # Test framework core
│   │   └── simple_test.py
│   └── utils/                # Utility modules
├── test_results/             # Test result output directory
├── docs/                     # Documentation
│   ├── QUICKSTART.md
│   ├── INSTALLATION.md
│   ├── USAGE.md
│   └── dynamic_test_configuration.md
├── simple_sequence_runner.py # Main GUI application
├── requirements.txt          # Python dependencies
└── README.md                 # Main documentation
```

### Appendix B: Hardware Specifications

#### DMM6500 Specifications
- **Model**: Keithley DMM6500
- **Connection**: USB
- **VISA Resource**: USB0::0x05E6::0x6500::04424117::INSTR
- **Voltage Range**: 0V - 1000V
- **Current Range**: 0A - 10A
- **Accuracy**: ±0.0025% of reading

#### NI-6002 Specifications
- **Model**: National Instruments USB-6002
- **Connection**: USB
- **Device Name**: Dev1
- **Analog Inputs**: 8 channels
- **Digital I/O**: 8 lines
- **Sampling Rate**: Up to 50 kS/s

#### Relay Board Specifications
- **Connection**: Serial (COM3)
- **Baud Rate**: 9600
- **Relays**: Multiple relay control
- **Power Control**: 5V and battery control

#### LED Analyzer Specifications
- **Connection**: Serial (COM13)
- **Baud Rate**: 19200
- **Color Measurement**: RGB color measurement
- **Brightness Range**: 0-255

### Appendix C: Test Limits

#### Voltage Test Limits
- **V1p8**: 1.62V - 1.98V
- **V4p5**: 4.05V - 4.95V
- **V3V3**: 2.97V - 3.63V
- **V1p5**: 1.45V - 1.68V
- **V2p7**: 2.43V - 2.97V

#### Current Test Limits
- **Standby Current**: 0.1mA - 0.5mA
- **Sleep Current**: 0.00001mA - 0.0005mA

#### Battery Test Limits
- **Battery Percentage**: 30% - 100%
- **Battery Voltage**: 3.5V - 4.8V

#### USB Test Limits
- **USB Voltage**: 2V - 5.2V

### Appendix D: Error Codes

#### Hardware Error Codes
- **H001**: DMM6500 connection failed
- **H002**: NI-6002 connection failed
- **H003**: Relay board connection failed
- **H004**: LED analyzer connection failed

#### Software Error Codes
- **S001**: Python module not found
- **S002**: Configuration file error
- **S003**: Test sequence not found
- **S004**: Hardware initialization failed

#### Network Error Codes
- **N001**: MES server connection failed
- **N002**: Database connection failed
- **N003**: Network timeout
- **N004**: Authentication failed

### Appendix E: Contact Information

#### Technical Support
- **Email**: support@company.com
- **Phone**: +1-800-XXX-XXXX
- **Hours**: Monday-Friday, 8AM-5PM EST

#### Documentation
- **Online**: https://docs.company.com
- **PDF**: Available for download
- **Updates**: Regular updates available

#### Training
- **Operator Training**: Available on-site
- **Technical Training**: Available on-site
- **Certification**: Available for operators

---

**Document Version**: 1.0  
**Last Updated**: 2024  
**Prepared By**: Technical Documentation Team  
**Approved By**: Engineering Manager  

---

*This document contains proprietary and confidential information. Distribution is restricted to authorized personnel only.*
