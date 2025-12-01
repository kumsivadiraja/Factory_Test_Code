import time
import re
import json
import logging
import threading
import tkinter as tk
from tkinter import messagebox
# from src.test_framework.simple_test import test, TestRegistry
import numpy as np
from src.models.myserial_config import SerialConfig
from device import DeviceManager
import serial
import matplotlib.pyplot as plt



def initialize_hardware(**kwargs):
    """Initialize hardware and establish connection to devices"""
    # logger.info("Initializing hardware connection...")
    
    device_manager = DeviceManager.get_instance()
    
    serial_number = kwargs.get('serial_number', 'UNKNOWN')
    
    # Only initialize if serial number is provided (means we're running the test)
    if serial_number and serial_number != 'UNKNOWN':
        success = device_manager.initialize(debug=True)
        
        if success:
            num_devices = device_manager.get_num_devices()
            ports = device_manager.get_device_ports()
            # logger.info(f"Successfully connected to {num_devices} device(s) on ports: {', '.join(ports)}")
            dut_id = kwargs.get('dut_id', 'DUT1')
            serial_number = None
            while serial_number is None:
                response = device_manager.execute_command(dut_id, "mwid")
                print(f"Response for mwid: {response.value}")
                serial_number = response.value
            return {"value": f"{serial_number}", "status": "PASS"}
        else:
            # logger.error("Failed to initialize hardware connection")
            return {"value": "Failed to connect", "status": "FAIL"}
    else:
        # Don't try to connect during load/preview
        # logger.info("Hardware initialization deferred until test execution")
        return {"value": "Connection deferred", "status": "PASS"}

def measure_audio(**kwargs):
    from NI_6002 import NI6002Driver
    daq = NI6002Driver()

    device_manager = DeviceManager.get_instance()
    if not device_manager.is_connected():
        return {"value": 0, "status": "FAIL", "message": "Device not connected"}
    
    dut_id = kwargs.get('dut_id', 'DUT1')
    limits = kwargs.get("limits", {})
    amplifier_type = kwargs.get('audio_type')

    # Results to be filled by threads
    response_result = {}
    output_signal_result = {}
    if amplifier_type == "headphone":
        

    def run_playtest():
        response_result['response'] = device_manager.execute_command(dut_id, "playtest 2000")

    def run_daq_read():
        output_signal_result['output_signal'] = daq.read_high_speed_voltage('ai3', 50000,50000)

    # Create threads
    t1 = threading.Thread(target=run_playtest)
    t2 = threading.Thread(target=run_daq_read)

    # Start threads
    t1.start()
    t2.start()

    # Wait for both to finish
    t1.join()
    t2.join()

    response = response_result.get('response')
    output_signal = output_signal_result.get('output_signal')
    print(f"Output signal: {output_signal}")

    fft_audio_signal = fft_audio(output_signal, 50000,1000)

    if amplifier_type == "speaker":
        print(f"Speaker response: {response}")
        speaker_limits = limits.get("speaker", {})
        speaker_min = speaker_limits.get("min")
        speaker_max = speaker_limits.get("max")
        if speaker_min is not None and fft_audio_signal < speaker_min:
            return {"value": fft_audio_signal, "status": "FAIL", "message": "Speaker signal below minimum"}
        if speaker_max is not None and fft_audio_signal > speaker_max:
            return {"value": fft_audio_signal, "status": "FAIL", "message": "Speaker signal above maximum"}
        return {"value": fft_audio_signal, "status": "PASS", "output_signal": output_signal}

    elif amplifier_type == "headphone":
        headphone_limits = limits.get("headphone", {})
        headphone_min = headphone_limits.get("min")
        headphone_max = headphone_limits.get("max")
        if headphone_min is not None and fft_audio_signal < headphone_min:
            return {"value": fft_audio_signal, "status": "FAIL", "message": "Headphone signal below minimum"}
        if headphone_max is not None and fft_audio_signal > headphone_max:
            return {"value": fft_audio_signal, "status": "FAIL", "message": "Headphone signal above maximum"}
        return {"value": fft_audio_signal, "status": "PASS", "output_signal": output_signal}

    else:
        return {"value": None, "status": "FAIL", "message": f"Unknown audio_type: {amplifier_type}"}



def fft_audio(audio_signal, sample_rate, target_freq):
    n = len(audio_signal)
    plot_frequency_response(audio_signal, sample_rate)
    fft_result = np.fft.fft(audio_signal)
    freqs = np.fft.fftfreq(n, d=1/sample_rate)
    # Only take the positive frequencies
    idx = np.argmin(np.abs(freqs - target_freq))
    amplitude = 2.0 / n * np.abs(fft_result[idx])
    return amplitude

def plot_frequency_response(audio_signal, sample_rate):
    """
    Plot the frequency response (magnitude spectrum) of the audio signal.
    """
    n = len(audio_signal)
    fft_result = np.fft.fft(audio_signal)
    freqs = np.fft.fftfreq(n, d=1/sample_rate)
    magnitude = 2.0 / n * np.abs(fft_result)

    # Only plot the positive frequencies
    mask = freqs >= 0
    plt.figure(figsize=(10, 5))
    # plt.plot(audio_signal)
    plt.plot(freqs[mask], magnitude[mask])
    plt.title("Frequency Response")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Amplitude")
    plt.grid(True)
    plt.show()

initialize_hardware(
    serial_number="1234567890",
    dut_id="DUT1"
)
result = measure_audio(
    limits={
        "speaker": {
            "min": 0.02,
            "max": 0.1
        },
        "headphone": {
            "min": 0.02,
            "max": 0.1
        }
    },
    dut_id="DUT1",
    audio_type="speaker"
)
print(result)

# Use the output_signal from measure_audio for plotting
# You need to return output_signal from measure_audio for this:
# e.g., return {"value": fft_audio_signal, "output_signal": output_signal, ...}

# plot_frequency_response(result['output_signal'], 10000)