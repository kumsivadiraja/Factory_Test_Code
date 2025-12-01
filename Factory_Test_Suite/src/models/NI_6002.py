import nidaqmx
from nidaqmx.constants import LineGrouping, AcquisitionType,TerminalConfiguration
import time
import numpy as np 
class NI6002Driver:
    def __init__(self, device_name='Dev1'):
        self.device_name = device_name
        self.selection_lines = ['port0/line1', 'port0/line2', 'port0/line3', 'port0/line4']  # S3 to S0
        self.enable_line = 'port0/line0'
        self.relay_lines = ['port0/line5', 'port0/line6', 'port0/line7']  # Relay control lines
        self.analog_read_channel = 'ai5'
        

    def configure_all_digital_outputs(self):
        """Configure all digital IO lines on port0 as output and set port1/line0 to 0."""
        with nidaqmx.Task() as task:
            task.do_channels.add_do_chan(
                f"{self.device_name}/port0/line0:6",
                line_grouping=LineGrouping.CHAN_PER_LINE
            )
            task.write([False] * 7)
        # Set port1/line0 to 0
        with nidaqmx.Task() as task1:
            task1.do_channels.add_do_chan(
                f"{self.device_name}/port1/line0",
                line_grouping=LineGrouping.CHAN_PER_LINE
            )
            task1.write([False])

    def _write_digital_lines(self, channels, values):
        """Write a list of boolean values to multiple digital output lines."""
        with nidaqmx.Task() as task:
            task.do_channels.add_do_chan(','.join([f"{self.device_name}/{ch}" for ch in channels]),
                                         line_grouping=LineGrouping.CHAN_PER_LINE)
            # print(f"Writing to channels: {channels} with values: {values}")
            task.write(values)

    def _set_mux_channel(self, channel_index):
        """Set MUX selection using S3–S0."""
        bits = [bool((channel_index >> i) & 1) for i in (range(4))]
       #print(bits)
        self._write_digital_lines(self.selection_lines, bits)


    def _enable_mux(self, enable=False):
        """Enable or disable the MUX."""
        self._write_digital_lines([self.enable_line], [enable])

    def read_analog_voltage(self, channel='ai0', num_samples=10):
        """Read and average analog voltage from a given channel."""
        with nidaqmx.Task() as task:
            task.ai_channels.add_ai_voltage_chan(f"{self.device_name}/{channel}",terminal_config=TerminalConfiguration.RSE)
            task.timing.cfg_samp_clk_timing(rate=100, sample_mode=AcquisitionType.FINITE, samps_per_chan=num_samples)
            readings = task.read(number_of_samples_per_channel=num_samples)
            average_voltage = sum(readings) / num_samples
            return average_voltage

    def read_high_speed_voltage(self, channel, num_samples, sample_rate=50000):
        with nidaqmx.Task() as task:
            task.ai_channels.add_ai_voltage_chan(f"{self.device_name}/{channel}",terminal_config=TerminalConfiguration.RSE)
            task.timing.cfg_samp_clk_timing(rate=sample_rate, samps_per_chan=num_samples)
            data = task.read(number_of_samples_per_channel=num_samples)
            return np.array(data)

    def get_analog_voltage(self, channel_index):
        """Select MUX channel, enable it, and read the voltage from AI7."""
        # self._set_mux_channel(channel_index)
        # self._enable_mux(False)
        time.sleep(0.5)  # Small delay to allow mux to settle
  
        voltage = self.read_analog_voltage(self.analog_read_channel)
 
        self._enable_mux(True)
        return voltage

    def control_relay(self, relay_number, state):
        """Control relay on digital line 5 or 6."""
        # if relay_number not in [0, 1, 2]:
        #     raise ValueError("Relay number must be 0 or 1")
        self._write_digital_lines(relay_number, [state])
    

    def control_audio_jack(self, state):
        """Control audio jack on digital line 7 and set port1/line0."""
        # Control digital line 7 (update as needed for your hardware)
        self._write_digital_lines(['port0/line7'], [state])
        # Set port1/line0 to the same state
        with nidaqmx.Task() as task:
            task.do_channels.add_do_chan(
                f"{self.device_name}/port1/line0",
                line_grouping=LineGrouping.CHAN_PER_LINE
            )
            task.write([state])


