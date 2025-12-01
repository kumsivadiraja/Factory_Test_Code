# Quick Start Guide - Factory Test Suite

This guide will help you get the Factory Test Suite running quickly on both Windows and Mac systems.

## Prerequisites

Before starting, ensure you have:
- Python 3.7 or higher installed
- Required hardware devices connected
- Administrative privileges (for hardware driver installation)

## Windows Quick Start

### Step 1: Install Python Dependencies

1. Open Command Prompt as Administrator
2. Navigate to the Factory_Test_Suite directory:
   ```cmd
   cd "C:\path\to\Factory_Test_Suite"
   ```
3. Install required packages:
   ```cmd
   pip install -r requirements.txt
   ```

### Step 2: Install Hardware Drivers

1. **NI-DAQmx Driver**:
   - Download from National Instruments website
   - Install NI-DAQmx Base or NI-DAQmx
   - Verify installation in Device Manager

2. **VISA Runtime**:
   - Install Keysight IO Libraries Suite
   - This enables communication with DMM6500

### Step 3: Hardware Connection

1. **Connect DMM6500**:
   - Connect via USB to computer
   - Note the VISA resource string (e.g., `USB0::0x05E6::0x6500::04424117::INSTR`)

2. **Connect NI-6002**:
   - Connect via USB
   - Device should appear as "Dev1" in NI-MAX

3. **Connect Relay Board**:
   - Connect to COM3 (or configure in SetUp.ini)
   - Set baud rate to 9600

4. **Connect LED Analyzer**:
   - Connect to COM13 (or configure in SetUp.ini)
   - Set baud rate to 19200

### Step 4: Configure Hardware Settings

1. Edit `src/models/SetUp.ini`:
   ```ini
   [SET]
   station = PT
   station_no = PT01
   visa_ip = USB0::0x05E6::0x6500::04424117::INSTR
   mes_ip = 10.33.20.134
   port = 8033
   
   [RELAYBOARD]
   com=COM3
   baudrate=9600
   
   [LEDANALYZER]
   com=COM13
   baudrate=19200
   ```

### Step 5: Run the Application

1. Open Command Prompt
2. Navigate to the Factory_Test_Suite directory
3. Run the application:
   ```cmd
   python simple_sequence_runner.py
   ```

## Mac Quick Start

### Step 1: Install Python Dependencies

1. Open Terminal
2. Navigate to the Factory_Test_Suite directory:
   ```bash
   cd "/path/to/Factory_Test_Suite"
   ```
3. Install required packages:
   ```bash
   pip3 install -r requirements.txt
   ```

### Step 2: Install Hardware Drivers

1. **NI-DAQmx Driver** (if supported on your Mac):
   - Download from National Instruments website
   - Install NI-DAQmx Base
   - Note: Some NI devices may not be fully supported on Mac

2. **VISA Runtime**:
   - Install Keysight IO Libraries Suite for Mac
   - This enables communication with DMM6500

### Step 3: Hardware Connection

1. **Connect DMM6500**:
   - Connect via USB to computer
   - Note the VISA resource string

2. **Connect NI-6002** (if supported):
   - Connect via USB
   - Device should appear in NI-MAX

3. **Connect Relay Board**:
   - Connect to appropriate serial port
   - Configure in SetUp.ini

4. **Connect LED Analyzer**:
   - Connect to appropriate serial port
   - Configure in SetUp.ini

### Step 4: Configure Hardware Settings

1. Edit `src/models/SetUp.ini` with Mac-specific settings:
   ```ini
   [SET]
   station = PT
   station_no = PT01
   visa_ip = USB0::0x05E6::0x6500::04424117::INSTR
   mes_ip = 10.33.20.134
   port = 8033
   
   [RELAYBOARD]
   com=/dev/tty.usbserial-XXXX
   baudrate=9600
   
   [LEDANALYZER]
   com=/dev/tty.usbserial-YYYY
   baudrate=19200
   ```

### Step 5: Run the Application

1. Open Terminal
2. Navigate to the Factory_Test_Suite directory
3. Run the application:
   ```bash
   python3 simple_sequence_runner.py
   ```

## First Run

### 1. Launch the Application

When you first run the application, you'll see the main GUI window with:
- **Current Sequence**: Shows "No sequence selected"
- **DUT Serial Number**: Input field for device serial number
- **Run Test Sequence**: Button (disabled until sequence is loaded)
- **Test Sequence Table**: Shows test steps and results

### 2. Load a Test Sequence

1. Click **Settings** → **Select Test Sequence**
2. Choose a test sequence from the dialog (e.g., "PCBA_Test")
3. The sequence will load and display all test steps
4. The "Run Test Sequence" button will become enabled

### 3. Run a Test

1. Enter a DUT (Device Under Test) serial number
2. Click **Run Test Sequence**
3. Watch the test progress in real-time
4. View results in the table (PASS/FAIL status)

## Common Issues and Solutions

### Windows Issues

**Issue**: "No module named 'PyQt5'"
- **Solution**: Install PyQt5: `pip install PyQt5`

**Issue**: "VISA resource not found"
- **Solution**: Check DMM6500 connection and VISA resource string in SetUp.ini

**Issue**: "NI-DAQmx not found"
- **Solution**: Install NI-DAQmx drivers and verify device in NI-MAX

**Issue**: "Serial port access denied"
- **Solution**: Run as Administrator or check COM port permissions

### Mac Issues

**Issue**: "No module named 'PyQt5'"
- **Solution**: Install PyQt5: `pip3 install PyQt5`

**Issue**: "VISA resource not found"
- **Solution**: Install Keysight IO Libraries Suite and check VISA resource string

**Issue**: "Serial port not found"
- **Solution**: Check serial port path in SetUp.ini (e.g., `/dev/tty.usbserial-XXXX`)

**Issue**: "Permission denied for serial port"
- **Solution**: Add user to dialout group: `sudo usermod -a -G dialout $USER`

### General Issues

**Issue**: "Test sequence not found"
- **Solution**: Ensure JSON files are in the `sequences/` directory

**Issue**: "Hardware initialization failed"
- **Solution**: Check hardware connections and driver installation

**Issue**: "MES connection failed"
- **Solution**: Check network connectivity and MES server settings

## Next Steps

After successful setup:
1. Review the [Installation Guide](INSTALLATION.md) for detailed configuration
2. Read the [Usage Documentation](USAGE.md) for advanced features
3. Configure MES integration for production use
4. Set up database connectivity for test result storage

## Getting Help

If you encounter issues:
1. Check the console output for error messages
2. Verify hardware connections
3. Ensure all drivers are properly installed
4. Check configuration files for correct settings
5. Review the [Installation Guide](INSTALLATION.md) for detailed troubleshooting

---

**Note**: This is a production testing system. Ensure proper training and safety procedures are followed when operating test equipment.
