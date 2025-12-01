from __future__ import annotations
from src.models  import util
import serial


 
class SerialConfig:
    com: str
    baudrate: int



    @staticmethod
    def read_config(filename: str, section: str = 'RELAYBOARD') -> SerialConfig:
        config_path = util.get_config_path(filename)
        print(f"Reading config file: {config_path}")
        config_raw = util.read_config(config_path, section)
        return config_raw
    
if __name__ == "__main__":
    sc= SerialConfig.read_config("SetUp.ini", "RELAYBOARD")
    RELAY_BOARD = serial.Serial('COM3', 9600, timeout=1)
    command = "01 05 00 02 FF 00 2D FA" #01 02 00 00 00 10 79 C6 
    command="01 05 00 02 00 00 6C 0A " #OFF
    data = bytes.fromhex(command.replace(' ', ''))
    print("Data to send:", data)
    RELAY_BOARD.write(data)
    RELAY_BOARD.close()
    


   
   
  

