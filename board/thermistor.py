import board
import analogio
import time
import math

B_COEFFICIENT = 3950
THERMISTOR_NOMINAL_TEMP = 25.0 # Celsius
THERMISTOR_NOMINAL_RESISTANCE = 100000
SERIES_RESISTANCE = 10000 # Fixed resistance in voltage divider

thermistor = analogio.AnalogIn(board.IO3)  # FeatherS2 Physical pin 3


def get_temperature():
    samples = [thermistor.value for _ in range (10)] #list comprehension to take # value readings.
    # calculates average voltage using # number of samples
    voltage = ((sum(samples)/len(samples)) / 65535) * 3.3
    resistance = SERIES_RESISTANCE * ((3.3 / voltage) - 1)
    #print(f"resistance: {resistance}")
    steinhart = math.log(resistance / THERMISTOR_NOMINAL_RESISTANCE) / B_COEFFICIENT
    steinhart += 1.0 / (THERMISTOR_NOMINAL_TEMP + 273.15)
    return (1.0 / steinhart) - 273.15
