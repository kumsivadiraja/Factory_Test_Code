# Usage Documentation - Factory Test Suite

This comprehensive usage guide covers all aspects of operating the Factory Test Suite, from basic operations to advanced features.

## Table of Contents

1. [Getting Started](#getting-started)
2. [User Interface](#user-interface)
3. [Test Sequences](#test-sequences)
4. [Hardware Operations](#hardware-operations)
5. [Test Execution](#test-execution)
6. [Results Management](#results-management)
7. [MES Integration](#mes-integration)
8. [Database Operations](#database-operations)
9. [Advanced Features](#advanced-features)
10. [Troubleshooting](#troubleshooting)

## Getting Started

### Launching the Application

1. **Windows**:
   ```cmd
   cd "C:\path\to\Factory_Test_Suite"
   python simple_sequence_runner.py
   ```

2. **Mac**:
   ```bash
   cd "/path/to/Factory_Test_Suite"
   python3 simple_sequence_runner.py
   ```

### Initial Setup

1. **Hardware Connection**:
   - Ensure all hardware devices are connected
   - Verify power supplies are on
   - Check test fixture connections

2. **Software Configuration**:
   - Verify `SetUp.ini` configuration
   - Check MES server settings
   - Confirm database connectivity

## User Interface

### Main Window Components

The main window consists of several key components:

#### 1. Menu Bar
- **Settings Menu**: Contains sequence selection and configuration options
- **Help Menu**: Access to documentation and support

#### 2. Header Section
- **Current Sequence**: Shows the currently loaded test sequence
- **Sequence Info**: Displays number of tests in the sequence

#### 3. Input Section
- **DUT Serial Number**: Input field for device serial number
- **Run Test Sequence**: Button to start test execution

#### 4. Results Table
- **Test Description**: Name and description of each test
- **Value**: Measured or expected value
- **Status**: PASS/FAIL/WARNING status

#### 5. Status Section
- **Status Label**: Current operation status
- **Progress Information**: Real-time test progress

### Navigation

#### Loading a Test Sequence

1. **Access Settings Menu**:
   - Click **Settings** → **Select Test Sequence**

2. **Choose Sequence**:
   - Select from available test sequences
   - Click **OK** to load the sequence

3. **Verify Loading**:
   - Check that the sequence name appears in the header
   - Verify all tests are listed in the results table
   - Confirm the "Run Test Sequence" button is enabled

#### Running a Test

1. **Enter Serial Number**:
   - Type or scan the DUT serial number
   - Press Enter or click the input field

2. **Start Test Sequence**:
   - Click **Run Test Sequence** button
   - Monitor progress in the status section

3. **Monitor Results**:
   - Watch real-time test execution
   - View results in the results table
   - Check status indicators

## Test Sequences

### Understanding Test Sequences

Test sequences are defined in JSON files and contain:

- **Test Steps**: Individual test operations
- **Parameters**: Test-specific configuration
- **Limits**: Pass/fail criteria
- **Dependencies**: Test execution order

### Available Test Types

#### 1. Hardware Initialization Tests
- **initialize_pcba_hardware**: Initialize all test hardware
- **initialize_hardware**: Initialize MES and database connections

#### 2. Voltage Tests
- **read_voltage**: Measure voltage rails (V1p8, V4p5, V3V3, V1p5, V2p7)
- **Voltage Limits**: Configurable min/max values
- **Measurement Accuracy**: High-precision voltage measurement

#### 3. Current Tests
- **measure_currents**: Measure standby and sleep currents
- **Current Types**: Standby, sleep, and operational currents
- **Current Limits**: Configurable current thresholds

#### 4. Battery Tests
- **battery_percentage**: Check battery charge level
- **battery_voltage**: Measure battery voltage
- **Battery Limits**: Configurable battery thresholds

#### 5. Firmware Tests
- **firmware_version**: Verify firmware version
- **Version Checking**: Compare against expected versions
- **Hardware Version**: Verify hardware revision

#### 6. Communication Tests
- **i2c_scan**: Scan I2C devices
- **Device Detection**: Verify I2C device presence
- **Address Verification**: Check device addresses

#### 7. Storage Tests
- **emmc_check**: Verify eMMC storage
- **File System**: Check file system integrity
- **Storage Verification**: Verify storage functionality

#### 8. LED Tests
- **led_sequence_auto**: Automated LED testing
- **Color Verification**: Check LED colors and brightness
- **Sequence Testing**: Verify LED patterns

#### 9. Button Tests
- **command_verification**: Manual button press verification
- **Button Types**: Big button, small button, volume button, power button
- **Manual Verification**: User interaction required

#### 10. Audio Tests
- **measure_audio**: Audio output measurement
- **Audio Types**: Headphone and speaker testing
- **Audio Verification**: Verify audio output quality

#### 11. USB Tests
- **usb_host**: USB host functionality verification
- **USB Voltage**: Check USB voltage levels
- **USB Functionality**: Verify USB operations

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

- **name**: Test function name
- **description**: Human-readable description
- **limits**: Pass/fail criteria
- **operator**: Comparison operator
- **timeout**: Test timeout value
- **retries**: Number of retry attempts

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

## Hardware Operations

### Hardware Initialization

#### 1. DMM6500 Setup
- **Connection**: USB connection to computer
- **Configuration**: VISA resource string setup
- **Calibration**: Verify measurement accuracy
- **Range Setting**: Configure measurement ranges

#### 2. NI-6002 Setup
- **Connection**: USB connection to computer
- **Device Recognition**: Verify device in NI-MAX
- **Channel Configuration**: Set up analog input channels
- **Timing Configuration**: Configure sampling rates

#### 3. Relay Board Setup
- **Serial Connection**: COM port configuration
- **Baud Rate**: 9600 baud rate setting
- **Relay Control**: Test relay switching
- **Power Control**: Verify power switching

#### 4. LED Analyzer Setup
- **Serial Connection**: COM port configuration
- **Baud Rate**: 19200 baud rate setting
- **Color Measurement**: Verify color measurement
- **Brightness Testing**: Test brightness measurement

### Hardware Verification

#### 1. Connection Testing
- **DMM6500**: Test voltage measurement
- **NI-6002**: Test analog input
- **Relay Board**: Test relay switching
- **LED Analyzer**: Test color measurement

#### 2. Calibration Verification
- **Voltage Accuracy**: Verify voltage measurements
- **Current Accuracy**: Verify current measurements
- **Timing Accuracy**: Verify timing measurements
- **Signal Integrity**: Check signal quality

## Test Execution

### Test Sequence Execution

#### 1. Pre-Test Setup
- **Hardware Initialization**: Initialize all hardware
- **Fixture Setup**: Prepare test fixture
- **DUT Placement**: Place device under test
- **Power On**: Apply power to DUT

#### 2. Test Execution
- **Sequential Testing**: Execute tests in order
- **Real-time Monitoring**: Monitor test progress
- **Error Handling**: Handle test failures
- **Manual Verification**: Handle manual tests

#### 3. Post-Test Cleanup
- **Hardware Cleanup**: Reset hardware state
- **Fixture Cleanup**: Reset test fixture
- **DUT Removal**: Remove device under test
- **Power Off**: Turn off power supplies

### Test Result Processing

#### 1. Result Collection
- **Measurement Values**: Collect measured values
- **Status Determination**: Determine pass/fail status
- **Error Handling**: Handle test errors
- **Manual Verification**: Process manual verifications

#### 2. Result Validation
- **Limit Checking**: Compare against limits
- **Status Assignment**: Assign pass/fail status
- **Error Reporting**: Report test errors
- **Result Logging**: Log test results

#### 3. Result Storage
- **Local Storage**: Save results locally
- **Database Storage**: Store in database
- **MES Upload**: Upload to MES system
- **Report Generation**: Generate test reports

## Results Management

### Test Result Types

#### 1. Pass Results
- **Status**: PASS
- **Value**: Measured value
- **Message**: Success message
- **Timestamp**: Test completion time

#### 2. Fail Results
- **Status**: FAIL
- **Value**: Measured value
- **Message**: Failure message
- **Error Code**: Error identification

#### 3. Warning Results
- **Status**: WARNING
- **Value**: Measured value
- **Message**: Warning message
- **Recommendation**: Suggested action

#### 4. Manual Verification Results
- **Status**: MANUAL_VERIFY
- **Value**: Verification result
- **Message**: Verification message
- **User Input**: User verification

### Result Storage

#### 1. Local Storage
- **JSON Files**: Test results in JSON format
- **File Naming**: Serial number and timestamp
- **Directory Structure**: Organized by date
- **Backup**: Regular backup of results

#### 2. Database Storage
- **Database Connection**: Connect to database
- **Table Structure**: Organized data storage
- **Data Integrity**: Ensure data consistency
- **Query Support**: Support for data queries

#### 3. MES Integration
- **MES Upload**: Upload results to MES
- **Status Reporting**: Report test status
- **Error Handling**: Handle upload errors
- **Retry Logic**: Retry failed uploads

### Report Generation

#### 1. Test Reports
- **JSON Format**: Machine-readable format
- **Human Readable**: Formatted for operators
- **Summary Information**: Test summary
- **Detailed Results**: Individual test results

#### 2. Screenshot Capture
- **Automatic Capture**: Capture test screenshots
- **Manual Capture**: Manual screenshot capture
- **Image Storage**: Store screenshot images
- **Image Annotation**: Annotate images

#### 3. Data Export
- **CSV Export**: Export to CSV format
- **Excel Export**: Export to Excel format
- **PDF Export**: Export to PDF format
- **Custom Formats**: Support custom formats

## MES Integration

### MES Configuration

#### 1. Server Settings
- **Server IP**: MES server IP address
- **Port Number**: MES server port
- **Protocol**: HTTP/HTTPS protocol
- **Authentication**: Server authentication

#### 2. Station Configuration
- **Station ID**: Unique station identifier
- **Station Name**: Human-readable station name
- **Location**: Physical location
- **Operator**: Operator identification

#### 3. Test Configuration
- **Test Types**: Supported test types
- **Test Limits**: Test limit configuration
- **Test Sequences**: Available test sequences
- **Test Parameters**: Test parameter configuration

### MES Operations

#### 1. Connection Testing
- **Network Connectivity**: Test network connection
- **Server Accessibility**: Verify server access
- **Authentication**: Test authentication
- **Response Time**: Measure response time

#### 2. Data Upload
- **Test Results**: Upload test results
- **Status Updates**: Update test status
- **Error Reporting**: Report test errors
- **Retry Logic**: Retry failed uploads

#### 3. Data Synchronization
- **Real-time Sync**: Real-time data sync
- **Batch Sync**: Batch data synchronization
- **Conflict Resolution**: Handle data conflicts
- **Data Validation**: Validate uploaded data

### MES Error Handling

#### 1. Connection Errors
- **Network Issues**: Handle network problems
- **Server Errors**: Handle server errors
- **Timeout Handling**: Handle timeouts
- **Retry Logic**: Implement retry logic

#### 2. Data Errors
- **Validation Errors**: Handle validation errors
- **Format Errors**: Handle format errors
- **Missing Data**: Handle missing data
- **Corruption**: Handle data corruption

#### 3. Authentication Errors
- **Login Failures**: Handle login failures
- **Permission Errors**: Handle permission errors
- **Session Expiry**: Handle session expiry
- **Re-authentication**: Implement re-authentication

## Database Operations

### Database Configuration

#### 1. Database Connection
- **Database Type**: MySQL, PostgreSQL, SQLite
- **Connection String**: Database connection string
- **Authentication**: Database authentication
- **SSL Configuration**: SSL connection settings

#### 2. Table Structure
- **Test Results Table**: Store test results
- **Test Sequences Table**: Store test sequences
- **Hardware Table**: Store hardware information
- **Operators Table**: Store operator information

#### 3. Data Management
- **Data Retention**: Data retention policies
- **Data Backup**: Regular data backup
- **Data Archival**: Data archival procedures
- **Data Cleanup**: Data cleanup procedures

### Database Operations

#### 1. Data Insertion
- **Test Results**: Insert test results
- **Test Sequences**: Insert test sequences
- **Hardware Data**: Insert hardware data
- **Operator Data**: Insert operator data

#### 2. Data Retrieval
- **Query Support**: Support for queries
- **Filtering**: Data filtering
- **Sorting**: Data sorting
- **Pagination**: Data pagination

#### 3. Data Updates
- **Result Updates**: Update test results
- **Status Updates**: Update test status
- **Configuration Updates**: Update configuration
- **Metadata Updates**: Update metadata

### Database Error Handling

#### 1. Connection Errors
- **Database Unavailable**: Handle database unavailability
- **Connection Timeout**: Handle connection timeouts
- **Authentication Errors**: Handle authentication errors
- **Permission Errors**: Handle permission errors

#### 2. Data Errors
- **Constraint Violations**: Handle constraint violations
- **Data Type Errors**: Handle data type errors
- **Missing Data**: Handle missing data
- **Corruption**: Handle data corruption

#### 3. Recovery
- **Transaction Rollback**: Implement transaction rollback
- **Data Recovery**: Implement data recovery
- **Backup Restoration**: Implement backup restoration
- **Error Logging**: Log database errors

## Advanced Features

### Custom Test Development

#### 1. Test Function Creation
- **Function Definition**: Define test functions
- **Parameter Handling**: Handle test parameters
- **Result Formatting**: Format test results
- **Error Handling**: Handle test errors

#### 2. Test Integration
- **Test Registration**: Register test functions
- **Test Discovery**: Automatic test discovery
- **Test Dependencies**: Handle test dependencies
- **Test Execution**: Execute custom tests

#### 3. Test Validation
- **Parameter Validation**: Validate test parameters
- **Result Validation**: Validate test results
- **Limit Checking**: Check test limits
- **Error Reporting**: Report test errors

### Automation Features

#### 1. Automated Testing
- **Batch Testing**: Test multiple devices
- **Scheduled Testing**: Schedule test execution
- **Continuous Testing**: Continuous test execution
- **Test Queuing**: Queue test execution

#### 2. Automated Reporting
- **Report Generation**: Automatic report generation
- **Email Notifications**: Email notifications
- **Alert Systems**: Alert systems
- **Dashboard Updates**: Dashboard updates

#### 3. Automated Maintenance
- **Hardware Calibration**: Automatic hardware calibration
- **System Maintenance**: System maintenance
- **Data Cleanup**: Automatic data cleanup
- **Backup Operations**: Automatic backup operations

### Integration Features

#### 1. External System Integration
- **ERP Integration**: ERP system integration
- **PLM Integration**: PLM system integration
- **SCADA Integration**: SCADA system integration
- **MES Integration**: MES system integration

#### 2. API Integration
- **REST API**: REST API integration
- **SOAP API**: SOAP API integration
- **GraphQL API**: GraphQL API integration
- **Custom APIs**: Custom API integration

#### 3. Data Integration
- **Data Import**: Import external data
- **Data Export**: Export data to external systems
- **Data Transformation**: Transform data formats
- **Data Synchronization**: Synchronize data

## Troubleshooting

### Common Issues

#### 1. Hardware Issues
- **Connection Problems**: Hardware connection issues
- **Driver Issues**: Hardware driver problems
- **Calibration Issues**: Hardware calibration problems
- **Power Issues**: Power supply problems

#### 2. Software Issues
- **Installation Problems**: Software installation issues
- **Configuration Issues**: Configuration problems
- **Permission Issues**: Permission problems
- **Compatibility Issues**: Compatibility problems

#### 3. Network Issues
- **Connectivity Problems**: Network connectivity issues
- **Server Issues**: Server connection problems
- **Firewall Issues**: Firewall configuration problems
- **DNS Issues**: DNS resolution problems

### Troubleshooting Steps

#### 1. Hardware Troubleshooting
- **Check Connections**: Verify hardware connections
- **Test Hardware**: Test individual hardware components
- **Check Drivers**: Verify hardware drivers
- **Check Power**: Verify power supplies

#### 2. Software Troubleshooting
- **Check Installation**: Verify software installation
- **Check Configuration**: Verify configuration files
- **Check Permissions**: Verify file permissions
- **Check Dependencies**: Verify software dependencies

#### 3. Network Troubleshooting
- **Test Connectivity**: Test network connectivity
- **Check Firewall**: Check firewall settings
- **Check DNS**: Check DNS resolution
- **Check Server**: Check server status

### Error Resolution

#### 1. Hardware Errors
- **Connection Errors**: Fix connection problems
- **Driver Errors**: Fix driver problems
- **Calibration Errors**: Fix calibration problems
- **Power Errors**: Fix power problems

#### 2. Software Errors
- **Installation Errors**: Fix installation problems
- **Configuration Errors**: Fix configuration problems
- **Permission Errors**: Fix permission problems
- **Compatibility Errors**: Fix compatibility problems

#### 3. Network Errors
- **Connectivity Errors**: Fix connectivity problems
- **Server Errors**: Fix server problems
- **Firewall Errors**: Fix firewall problems
- **DNS Errors**: Fix DNS problems

## Support and Maintenance

### Regular Maintenance

#### 1. Hardware Maintenance
- **Calibration**: Regular hardware calibration
- **Cleaning**: Regular hardware cleaning
- **Inspection**: Regular hardware inspection
- **Replacement**: Replace worn components

#### 2. Software Maintenance
- **Updates**: Regular software updates
- **Patches**: Apply security patches
- **Backups**: Regular data backups
- **Cleanup**: Regular data cleanup

#### 3. System Maintenance
- **Monitoring**: System monitoring
- **Logging**: System logging
- **Alerting**: System alerting
- **Reporting**: System reporting

### Support Resources

#### 1. Documentation
- **User Manuals**: User documentation
- **Technical Manuals**: Technical documentation
- **API Documentation**: API documentation
- **Troubleshooting Guides**: Troubleshooting guides

#### 2. Training
- **Operator Training**: Operator training programs
- **Technical Training**: Technical training programs
- **Certification**: Certification programs
- **Continuing Education**: Continuing education programs

#### 3. Support Channels
- **Technical Support**: Technical support channels
- **Online Support**: Online support resources
- **Community Forums**: Community forums
- **Knowledge Base**: Knowledge base resources

---

**Note**: This usage documentation provides comprehensive guidance for operating the Factory Test Suite. For specific technical issues or advanced configuration, consult the technical support team.
