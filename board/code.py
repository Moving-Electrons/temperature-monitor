import gc
import microcontroller
import ipaddress
import board
#import digitalio
import adafruit_dotstar
import time
import supervisor

import feathers2
import post
import measurements
from oled_display import OledDisplay



# Calling garbage collector before importing large library.
#gc.collect()

'''
# Create a DotStar instance
dotstar = adafruit_dotstar.DotStar(board.APA102_SCK, board.APA102_MOSI, 1, brightness=0.5, auto_write=True)

# Create I2C instance
i2c = board.I2C()

#bme280 = adafruit_bme280.Adafruit_BME280_I2C(i2c)
# The Feather may not detect the I2C from time to time. Therefore:
while True:
    try:
        #bme280 = adafruit_bme280.Adafruit_BME280_I2C(i2c)
        pct = adafruit_pct2075.PCT2075(i2c)
        break

    except (ValueError, RuntimeError) as error:
        print('Failed detecting I2C device. Retrying...')
        print(f'Error: {error}')
        time.sleep(5)
        print('Resetting board...')
        supervisor.reload()
        continue
'''


# Constants
IO_POST_TIME = 60*10 # 10 min 
LOOP_INTERVAL = 60*1 # 1 min
TEMP_LIMIT = 1  # Originally -15 Celsius. CHANGE Depends on the Freezer temperature control. 
WAITING_TIME = 60*40 # Seconds. Waits this time before sending alarm when high temp. is detected
RETRY_TIMES = 5 # number of times to attempt to post

'''
# LED colors
BLANK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
'''


# Adafruit.IO and Homebridge configuration
HOMEBRIDGE_TEMP_ID = 'freezer-temp'
HOMEBRIDGE_TEMP_ALERT_ID = 'freezer-temp-alert'
IO_TEMP_FEED = 'freezer-temperature'
IO_ALERT_FEED = 'freezer-temperature-alert'

# Make sure the 2nd LDO is turned on
# feathers2.enable_LDO2(True)

# Turn on the internal blue LED
#feathers2.led_set(True)

'''
def set_led(color=BLANK):
    dotstar[0] = color
    return
'''


print("Freezer Temperature Sensor")

'''
def color_blink(color=(255,0,0)):

    for i in range(8):
        dotstar[0] = color
        time.sleep(0.2)
        dotstar[0] = (0, 0, 0)
        time.sleep(0.2)
    return
'''

'''
# Turn off LED after reset
set_led()
'''

display = OledDisplay()


display.add_image("/images/sf-battery-22x10.bmp", (22,10), (78,0))
battery_info = display.text_area((103,5))

ada_info = display.text_area((0, 25), "Ada: -- |")
home_info = display.text_area((68, 25), "Home: --")


display.add_image("/images/sf-thermometer-30x29.bmp", (30,29), (0,35))
temp_info = display.text_area((45,49), ".....", 2)

if post.connection() == True:
    display.add_image("/images/sf-wifi-14x11.bmp", (14,11), (0,0))



last_post = time.monotonic()
high_temp_time = time.monotonic()
alert_timer_started = False
alert_state_change = False
first_pass = True

# Resets Adafruit Temp Alert on each board reset
# disabled by default so that even if there is a problem with the board
# after alert was sent, that last state is kept at Adafruit.IO
# CHANGE
ada_resp = post.adafruit(IO_ALERT_FEED, 0, RETRY_TIMES)

while True:

    batt_percent = measurements.get_batt_percentage()
    battery_info.text = f"{batt_percent:.0f}%"

            
    print('--------------------')
    while True:
        try:
            temperature_value = measurements.get_freezer_temperature()
            break

        except (OSError) as error:
            print('Failed reading temperature. Retrying...')
            print(f'Error: {error}')
            #set_led(BLUE)
            time.sleep(2)
            continue

    
    if temperature_value > TEMP_LIMIT:
        high_temperature = True     
    else:
        high_temperature = False

    now = time.monotonic()

    # Send temperature information to Adafruit.IO
    # only at a predefined time (IO_POST_TIME) interval or on first pass.
    if (now - last_post >= IO_POST_TIME) or first_pass:

        last_post = now
        
        print('Posting temperature to Adafruit.IO... ')
        print(f'Temperature: {temperature_value} °C')
        ada_resp = post.adafruit(IO_TEMP_FEED, temperature_value, RETRY_TIMES)


    if high_temperature:

        if not alert_timer_started:
            alert_timer_started = True
            high_temp_time = now

        if now - high_temp_time >= WAITING_TIME:
            print(f"High temperature!.\nIt lasted more than the waiting time ({WAITING_TIME} secs.)")
            print('<< Sending Alerts >>')
            alert_state_change = True
            
            ada_resp = post.adafruit(IO_ALERT_FEED, 1, RETRY_TIMES)
            # Calling garbage collector after large functions
            #gc.collect()
            home_resp = post.boolean_homebridge(HOMEBRIDGE_TEMP_ALERT_ID, 'false', RETRY_TIMES)
            #gc.collect()
            ada_resp = post.adafruit(IO_TEMP_FEED, temperature_value, RETRY_TIMES)
            #gc.collect()
            #color_blink()
        
        else:
            print(f'High temperature!.\nIt has not lasted more than the waiting time ({WAITING_TIME} secs.)')
            print(f'{now - high_temp_time} seconds elapsed.')
    
    else:

        alert_timer_started = False

        # Only sends alert state to Adafruit if there is a change in its status.
        # Prevents constantly sending data to adafruit.io when alert is off.
        if alert_state_change or first_pass: 

            alert_state_change = False
            ada_resp = post.adafruit(IO_ALERT_FEED, 0, RETRY_TIMES)
            home_resp = post.boolean_homebridge(HOMEBRIDGE_TEMP_ALERT_ID, 'true', RETRY_TIMES)
        
    # Posts numeric (temperature) data to Homebridge on every cycle.
    home_resp = post.numeric_homebridge(HOMEBRIDGE_TEMP_ID, temperature_value, RETRY_TIMES)
    temp_info.text = f"{temperature_value:.2f} C"

    if ada_resp:
        ada_info.text = "Ada: OK   |"
    else:
        ada_info.text = "Ada: Error|"

    print(f"home response>>{home_resp}")
    if home_resp:
        home_info.text = "Home: OK"
    else:
        home_info.text = "Home: Error"


    
    first_pass = False 

    time.sleep(LOOP_INTERVAL)
    
