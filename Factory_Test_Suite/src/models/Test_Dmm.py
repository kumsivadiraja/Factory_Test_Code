import pyvisa
import time

class DMM6500:
    def __init__(self, resource_str="USB0::0x05E6::0x6500::04424117::INSTR"):
        self.resource_str = resource_str
        self.rm = pyvisa.ResourceManager()
        self.inst = None

    def connect(self):
        """Open the VISA connection to the instrument."""
        self.inst = self.rm.open_resource(self.resource_str)
        self.inst.timeout = 60000  # ms
        
         
        self.inst.write_termination = '\n'
        self.inst.read_termination = '\n'

    def configure_dc_current(self, current_range=1, nplc=1.0, avg_count=10):
        """Configure the DMM for DC current measurements."""
      
        self.inst.write("*RST")
        self.inst.write("FUNC 'CURR:DC'")
        # self.inst.write(f"SENSE:CURR:DC:RANGE {current_range}")
        # self.inst.write(f"SENSE:CURR:DC:NPLC {nplc}")
        # self.inst.write("SENSE:CURR:DC:AZER OFF")
        # self.inst.write("SENSE:CURR:DC:AVER:TCON REP")
        # self.inst.write(f"SENSE:CURR:DC:AVER:COUN {avg_count}")
        self.inst.write("SENSE:CURR:DC:AVER ON")
        time.sleep(0.2)  # Allow measurement setup to settle

    def read_current(self):
        """Trigger and read DC current."""
        try:
            readings = []
            for _ in range(10):
                current = self.inst.query("READ?")
                readings.append(float(current.strip()))
                time.sleep(0.05)  # Small delay between readings
            avg_current = sum(readings) / len(readings)
            print("Averaged current over 10 readings:", avg_current)
            current = str(avg_current)
            return float(current.strip())
        except Exception as e:
            print("⚠️ Error reading current:", e)
            return None

    def disconnect(self):
        """Close the connection."""
        if self.inst:
            self.inst.close()
        if self.rm:
            self.rm.close()
if __name__ == "__main__":
    dmm = DMM6500()
    print("Connecting to DMM6500...")
    dmm.connect()
    dmm.configure_dc_current(current_range=0.1, nplc=1.0, avg_count=10)
    time.sleep(2)  # Allow time for the configuration to take effect
    current = dmm.read_current()
    print(f"DC Current: {current} A")
    dmm.disconnect()