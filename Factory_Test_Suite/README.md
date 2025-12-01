# Factory Test Suite for PCBA

A comprehensive factory test software suite designed for PCBA (Printed Circuit Board Assembly) testing with GUI interface, hardware integration, and MES connectivity.

## Overview

The Factory Test Suite is a production testing application that provides:

- **GUI Interface**: PyQt5-based graphical user interface for easy operation
- **Hardware Integration**: Support for DMM6500, NI-6002, NIDAQ devices
- **Test Sequences**: JSON-configurable test sequences
- **MES Integration**: Manufacturing Execution System connectivity
- **Database Integration**: Test result storage and tracking
- **Screenshot Capture**: Automatic test result documentation

## Features

### Core Functionality
- **Test Sequence Management**: Load and execute test sequences from JSON configuration files
- **Hardware Initialization**: Automatic connection to test equipment (DMM6500, NI-6002, NIDAQ)
- **Real-time Testing**: Live test execution with progress tracking
- **Result Management**: Pass/fail determination with detailed logging
- **Manual Verification**: Support for manual test verification steps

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

### Integration Features
- **MES Connectivity**: Manufacturing Execution System integration
- **Database Storage**: Test result storage and retrieval
- **Report Generation**: JSON-based test reports
- **Screenshot Capture**: Automatic test documentation
- **Configurable Sequences**: JSON-based test sequence configuration

## System Requirements

### Hardware Requirements
- **DMM6500**: Keithley DMM6500 Digital Multimeter
- **NI-6002**: National Instruments USB-6002/6003 Data Acquisition Device
- **Relay Board**: Custom relay control board (COM3, 9600 baud)
- **LED Analyzer**: LED testing device (COM13, 19200 baud)
- **Test Fixture**: Custom PCBA test fixture

### Software Requirements
- **Python 3.7+**: Python runtime environment
- **PyQt5**: GUI framework
- **PyVISA**: VISA communication library
- **NI-DAQmx**: National Instruments DAQ driver
- **NumPy**: Numerical computing library
- **Requests**: HTTP communication library
- **PyYAML**: YAML configuration support

## Quick Start

### Windows
1. Install Python 3.7+ and required dependencies
2. Install NI-DAQmx drivers
3. Connect hardware devices
4. Run: `python simple_sequence_runner.py`

### Mac
1. Install Python 3.7+ and required dependencies
2. Install NI-DAQmx drivers (if supported)
3. Connect hardware devices
4. Run: `python simple_sequence_runner.py`

## Installation

See [Installation Guide](docs/INSTALLATION.md) for detailed setup instructions.

## Usage

See [Quick Start Guide](docs/QUICKSTART.md) for usage instructions.

## Configuration

### Test Sequences
Test sequences are defined in JSON files in the `sequences/` directory:
- `PCBA_Test.json`: Main PCBA test sequence
- Custom sequences can be created following the JSON format

### Hardware Configuration
Hardware settings are configured in `src/models/SetUp.ini`:
- Serial port configurations
- VISA resource strings
- MES server settings
- Database connections

### MES Integration
MES settings are configured in the test sequence JSON:
- Server URL and port
- Station identification
- Test result routing

## File Structure

```
Factory_Test_Suite/
├── sequences/                 # Test sequence JSON files
├── src/
│   ├── models/               # Hardware interface modules
│   ├── tests/                # Test implementation modules
│   ├── test_framework/       # Test framework core
│   └── utils/                # Utility modules
├── test_results/             # Test result output directory
├── simple_sequence_runner.py # Main GUI application
└── requirements.txt          # Python dependencies
```

## Support

For technical support and documentation:
- See [Usage Documentation](docs/USAGE.md) for detailed usage instructions
- Check [Installation Guide](docs/INSTALLATION.md) for setup issues
- Review [Quick Start Guide](docs/QUICKSTART.md) for getting started

## License

This software is proprietary and intended for internal use only.

---

**Version**: 1.0  
**Last Updated**: 2024  
**Platform**: Windows, Mac