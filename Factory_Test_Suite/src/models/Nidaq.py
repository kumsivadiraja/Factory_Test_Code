import nidaqmx

try:
    with nidaqmx.Task() as task:
        task.ai_channels.add_ai_voltage_chan("Dev1/ai7")
        data = task.read()
        print(data)
except nidaqmx.DaqError as e:
    print(f"DAQError: {e}")