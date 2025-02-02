import board
import analogio
import time

battery_monitor = analogio.AnalogIn(board.IO10)

def get_voltage():
    # Takes several samples for more stables values
    samples = [battery_monitor.value for _ in range(10)]
    # Convert ADC reading to voltage
    voltage = ((sum(samples)/len(samples)) / 65535) * 3.3
    # Account for voltage divider (assuming equal resistors)
    battery_voltage = voltage * 2
    return battery_voltage

def get_percentage():
    voltage = get_battery_voltage()
    percentage = (voltage - 3.3) / (4.2 - 3.3) * 100
    percentage = max(0, min(100, percentage))
    return percentage 


'''
while True:
    voltage = get_voltage()
    percentage = get_percentage()
    
    print(f"Battery: {voltage:.2f}V ({percentage:.1f}%)")
    time.sleep(5)
'''