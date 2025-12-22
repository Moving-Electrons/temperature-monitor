#import gc
import time
import feathers2
import post
import measurements
from wifi_connection import WiFiConnection
from oled_display import OledDisplay
from post import Post
from mqtt_manager import MQTT_Client


# Get username and settings information
try:
    from secrets import secrets
except ImportError:
    print("Configuration settings are kept in secrets.py, please add them there!")
    raise

# Calling garbage collector before importing large library.
#gc.collect()

# Constants
IO_POST_TIME = 60*10 # 10 min 
HA_POST_TIME = 30 # todo
LOOP_INTERVAL = 0.1 # seconds.
DEFAULT_TEMP_TH = -10  # Originally -12 Celsius. CHANGE, depends on the Freezer temperature control. 
DEFAULT_WAITING_TIME = 60*55 # Seconds. Waits this time before sending alarm when high temp. is detected.
RETRY_TIMES = 4 # number of times to attempt to post
SENSOR_DISCONNECT_TEMP = -21 # Thermistor may be disconnected if temperature reading is below this value.
SCREEN_ON_TIMER = 25 #seconds

# Adafruit.IO and Homebridge configuration
# todo eliminate HBridge lines
#HOMEBRIDGE_TEMP_ID = 'freezer-temp'
#HOMEBRIDGE_TEMP_ALERT_ID = 'freezer-temp-alert'
IO_TEMP_FEED = 'freezer-temperature'
IO_ALERT_FEED = 'freezer-temperature-alert'
IO_VOLTAGE_FEED = 'freezer-battery-voltage'

# Make sure the 2nd LDO is turned on
# feathers2.enable_LDO2(True)

# Turn on the internal blue LED
#feathers2.led_set(True)

print('Freezer Temperature Sensor')

# --- OLED Configuration ---

oleddisplay = OledDisplay()

wifi_icon = oleddisplay.add_image("/images/wifi_sprite_sheet_38x14.bmp", (19,14), (0,0))
wifi_icon[0] = 0

timer_icon = oleddisplay.add_image("/images/timer_sprite_28x13.bmp", (14,13), (25,0))
timer_icon[0] = 0
alarm_icon = oleddisplay.add_image("/images/alarm_sprite_42x13.bmp", (21,13), (48,0))
alarm_icon[0] = 0

# Assigns display objects to variables but also shows them on the display
battery_icon = oleddisplay.add_image("/images/battery_22x10.bmp", (22,10), (78,0))
battery_info = oleddisplay.text_area((103,5))
temp_icon = oleddisplay.add_image("/images/thermometer_30x29.bmp", (30,29), (0,35))

# Initial screen values
ada_info = oleddisplay.text_area((0, 25), "Ada: -- |")
ha_info = oleddisplay.text_area((68, 25), "HA: --")
temp_info = oleddisplay.text_area((45,49), ".....", 2)


# ------------------

# Wifi connection
wificonnection = WiFiConnection(secrets["wifi_ssid"], secrets["wifi_password"])

# Post class configuration
post = Post(wificonnection.pool)
# MQTT class configuration
mqtt = MQTT_Client(wificonnection.pool, secrets["mqtt_broker"], secrets["mqtt_username"], secrets["mqtt_password"])

# Timers and flags initialization
last_io_post = time.monotonic()
last_ha_post = time.monotonic()
high_temp_time = time.monotonic()
screen_on_time = time.monotonic()
alert_timer_started = False
alert_state_change = False
first_pass = True

# Resets Adafruit Temp Alert on each board reset
# disabled by default so that even if there is a problem with the board
# after alert was sent, that last state is kept at Adafruit.IO
# 
# ada_resp = post.adafruit(IO_ALERT_FEED, 0, RETRY_TIMES)

while True:

    print('<--------- New Cycle --------->')

    now = time.monotonic()
    
    # Polls the MQTT broker
    if mqtt.connected:
        mqtt.loop()

    # If no retained value in MQTT broker or for any reason
    # topic cannot be read on broker, default temperature values
    # are used.
    if mqtt.temp_th != None:
        TEMP_THRESHOLD = mqtt.temp_th
    else:
        TEMP_THRESHOLD = DEFAULT_TEMP_TH
    if mqtt.temp_time != None:
        WAITING_TIME = mqtt.temp_time
    else:
        WAITING_TIME = DEFAULT_WAITING_TIME

    if not oleddisplay.button_a.value: #button pressed
        oleddisplay.display.wake()
        screen_on_time = time.monotonic()

    # turns off oled screen after screen timer has passed and there is no
    # alert state change
    if (now - screen_on_time > SCREEN_ON_TIMER) and not alert_state_change:
        oleddisplay.display.sleep()


    if not wificonnection.connected():
        wificonnection.get_connected(RETRY_TIMES)

    if wificonnection.connected():
        wifi_icon[0] = 1

        if not mqtt.connected:
            # Important: Line below should be called after successful wifi connection
            # if not, it will error out.
            try: 
                mqtt.get_connected()
            except:
                print(f'ERROR!!: MMQTT connection error. Not connected to broker.')
                # Show error on OLED screen
                ha_info.text = "HA:Error"
    else:
        wifi_icon[0] = 0
        
    batt_percent = measurements.get_batt_percentage()
    batt_voltage = measurements.get_batt_voltage()
    battery_info.text = f"{batt_percent:.0f}%"
    print(f"Battery voltage: {batt_voltage:.2f}\nBattery percentage: {batt_percent:.2f} %")

    while True:
        try:
            temperature_value = measurements.get_freezer_temperature()
            break

        except (OSError) as error:
            print('Failed reading temperature. Retrying...')
            print(f'Error: {error}')
            #set_led(BLUE)
            #time.sleep(1)
            continue

    if temperature_value < SENSOR_DISCONNECT_TEMP:
        temp_info.text = "Sensor?"
        
    else: 
        temp_info.text = f"{temperature_value:.2f} °C"
    
    print(f'Temperature: {temperature_value:.2f} °C')

    if temperature_value > TEMP_THRESHOLD:
        high_temperature = True     
    else:
        high_temperature = False


    # Send temperature information to Adafruit.IO
    # only at a predefined time (IO_POST_TIME) interval or on first pass.
    if (now - last_io_post >= IO_POST_TIME) or first_pass:

        last_io_post = now
        print('Posting temperature to Adafruit.IO... ')
        ada_resp = post.adafruit(secrets["aio_username"], secrets["aio_key"], IO_TEMP_FEED, temperature_value, RETRY_TIMES)
        ada_resp = post.adafruit(secrets["aio_username"], secrets["aio_key"], IO_VOLTAGE_FEED, batt_voltage, RETRY_TIMES)

    # Send temperature information to Adafruit.IO
    # only at a predefined time (IO_POST_TIME) interval or on first pass.
    if (now - last_ha_post >= HA_POST_TIME) or first_pass:

        last_ha_post = now
        print('Posting temperature to Home Assistant...')
        # todo home_resp = post.numeric_homebridge(HOMEBRIDGE_TEMP_ID, temperature_value, RETRY_TIMES)


    if high_temperature:

        if not alert_timer_started:
            alert_timer_started = True
            high_temp_time = now
            # Shows timer in OLED display
            timer_icon[0] = 1

        if now - high_temp_time >= WAITING_TIME:
            print(f"High temperature!.\nIt lasted more than the waiting time ({WAITING_TIME} secs.)")
            print('<< Sending Alerts >>')
            alert_state_change = True
            oleddisplay.display.wake()
            
            # Calling garbage collector after large functions
            ada_resp = post.adafruit(secrets["aio_username"], secrets["aio_key"], IO_ALERT_FEED, 1, RETRY_TIMES)
            #gc.collect()
            # todo home_resp = post.boolean_homebridge(HOMEBRIDGE_TEMP_ALERT_ID, 'false', RETRY_TIMES)
            #gc.collect()
            ada_resp = post.adafruit(secrets["aio_username"], secrets["aio_key"], IO_TEMP_FEED, temperature_value, RETRY_TIMES)
            # Shows alarm icon on OLED display
            alarm_icon[0] = 1
            #gc.collect()
        
        else:
            print(f'High temperature!.\nIt has not lasted more than the waiting time ({WAITING_TIME} secs.)')
            print(f'{now - high_temp_time} seconds elapsed.')
            timer_icon[0] = 1
    
    else:

        alert_timer_started = False
        timer_icon[0] = 0
        alarm_icon[0] = 0

        # Only sends alert state to Adafruit if there is a change in its status.
        # Prevents constantly sending data to adafruit.io when alert is off.
        if alert_state_change or first_pass: 

            alert_state_change = False
            ada_resp = post.adafruit(secrets["aio_username"], secrets["aio_key"],IO_ALERT_FEED, 0, RETRY_TIMES)
            #todo home_resp = post.boolean_homebridge(HOMEBRIDGE_TEMP_ALERT_ID, 'true', RETRY_TIMES)
            #todo delete line below
            home_resp=True
        

    if ada_resp:
        ada_info.text = "Ada:OK   |"
    else:
        ada_info.text = "Ada:Error|"

    if home_resp:
        ha_info.text = "HA:OK"
    else:
        ha_info.text = "HA:Error"


    first_pass = False 

    time.sleep(LOOP_INTERVAL)
    
