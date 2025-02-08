import board
import analogio
import time
import math

B_COEFFICIENT = 3950
THERMISTOR_NOMINAL_TEMP = 25.0 # Celsius
THERMISTOR_NOMINAL_RESISTANCE = 100000
SERIES_RESISTANCE = 10000 # Fixed resistance in voltage divider

thermistor = analogio.AnalogIn(board.IO3)  # FeatherS2 Physical pin 3
battery_monitor = analogio.AnalogIn(board.IO10)

def get_freezer_temperature():
    samples = [thermistor.value for _ in range (10)] #list comprehension to take # value readings.
    # calculates average voltage using # number of samples
    voltage = ((sum(samples)/len(samples)) / 65535) * 3.3
    resistance = SERIES_RESISTANCE * ((3.3 / voltage) - 1)
    #print(f"resistance: {resistance}")
    steinhart = math.log(resistance / THERMISTOR_NOMINAL_RESISTANCE) / B_COEFFICIENT
    steinhart += 1.0 / (THERMISTOR_NOMINAL_TEMP + 273.15)
    return (1.0 / steinhart) - 273.15



def get_batt_voltage():
    # Takes several samples for more stables values
    samples = [battery_monitor.value for _ in range(10)]
    average = sum(samples)/len(samples)

    #reading = battery_monitor.value
    #print(f"raw value: {average}")

    # Convert ADC reading to voltage
    #voltage = (average * 3.3) / 65535
    # Account for voltage divider (assuming equal resistors)
    #battery_voltage = voltage * 2

    # formula above not working as expected on FeatherS2
    # following fourmula based on multimeter reading on
    # BAT pin

    battery_voltage = (average * 4.181)/41054
    return battery_voltage

def get_batt_percentage():
    voltage = get_batt_voltage()
    percentage = (voltage - 3.3) / (4.2 - 3.3) * 100
    percentage = max(0, min(100, percentage))
    return percentage