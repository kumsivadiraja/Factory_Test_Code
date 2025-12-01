import time
import re
import json
import logging
import threading
import tkinter as tk
from tkinter import messagebox

import numpy as np
from src.models.myserial_config import SerialConfig

import serial

command_off_5V = "01 05 00 02 FF 00 2D FA"
command_on_5V = "01 05 00 02 00 00 6C 0A"
command_off_vbat = "01 05 00 0E FF 00 ED F9"
command_on_vbat = "01 05 00 0E 00 00 AC 09"
 


logger = logging.getLogger(__name__)
####################Addiing for PCBA Tests######################
RELAY_BOARD_config = SerialConfig.read_config("SetUp.ini", "RELAYBOARD")
def connect_relay_board(command):
    try:
        RELAY_BOARD = serial.Serial(RELAY_BOARD_config['com'], int(RELAY_BOARD_config['baudrate']), timeout=1)
        data = bytes.fromhex(command.replace(' ', ''))
        RELAY_BOARD.write(data)
        RELAY_BOARD.close()
    except Exception as e:
        print(f"Error connecting to relay board: {e}")

LEDANALYZER_config = SerialConfig.read_config("SetUp.ini", "LEDANALYZER")
def LED_Analyzer(id):
    try:
        LEDANALYZER = serial.Serial(LEDANALYZER_config['com'], int(LEDANALYZER_config['baudrate']), timeout=1)
        # data = (f'getrgbi0{id}').encode()
        data = f'getrgbi0{id}\r\n'
        
        # Wait for the response
        
        LEDANALYZER.write(data.encode())
        led_data = LEDANALYZER.read(100)
   
        # led_data = LEDANALYZER.readline()
        LEDANALYZER.close()
        return led_data
    except Exception as e:
        print(f"Error connecting to LED  board: {e}")

print(LED_Analyzer(1))