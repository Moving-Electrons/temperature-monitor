#import gc
import time
import feathers2
import post
import measurements
from wifi_connection import WiFiConnection
from oled_display import OledDisplay
from post import Post
from mqtt_manager import MQTT_Client
from config import aio_feeds, ha_publish_topics

# Get username and settings information
try:
    from secrets import secrets
except ImportError:
    print("Configuration settings are kept in secrets.py, please add them there!")
    raise

# Calling garbage collector before importing large library.
#gc.collect()

# Constants
AIO_POST_TIME = 60*5 # seconds
HA_POST_TIME = 60*1
ALERT_POST_TIME = 20 # Post time during alert
LOOP_INTERVAL = 0.1 # seconds.
DEFAULT_TEMP_TH = -12  # CHANGE, depends on the Freezer temperature control. 
DEFAULT_WAITING_TIME = 60*30 # Waits this time before sending alarm when high temp. is detected.
RETRY_TIMES = 3 # Number of times to attempt to post before continuing execution.
SCREEN_ON_TIMER = 60

# Thermistor may be disconnected if temperature reading is below this value below.
# check your freezer lowest temperature first.
SENSOR_DISCONNECT_TEMP = -21.5 


# Make sure the 2nd LDO is turned on
# feathers2.enable_LDO2(True)

# Turn on the internal blue LED
#feathers2.led_set(True)

print('---- Freezer Temperature Sensor ----')

# OLED Configuration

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

# Wifi connection
wificonnection = WiFiConnection(secrets["wifi_ssid"], secrets["wifi_password"])

# Initializing Post instance
post = Post(wificonnection.pool)
# Initializing MQTT instance
mqtt = MQTT_Client(wificonnection.pool, secrets["mqtt_broker"], secrets["mqtt_username"], secrets["mqtt_password"])

# Timers and flags initialization
last_io_post = time.monotonic()
last_ha_post = time.monotonic()
high_temp_time = time.monotonic()
screen_on_time = time.monotonic()
alert_timer_started = False
alert_state = False
first_pass = True
sensor_connected = True

# Defining standard posting times
aio_post_time = AIO_POST_TIME
ha_post_time = HA_POST_TIME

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
    # alert state
    if (now - screen_on_time > SCREEN_ON_TIMER) and not alert_state and sensor_connected:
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
                mqtt.subscribe()
            except:
                print(f'>> ERROR:\n>> MMQTT connection error. Not connected to broker or subscription failed.')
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
        sensor_connected = False
        oleddisplay.display.wake()
    else: 
        temp_info.text = f"{temperature_value:.2f} °C"
        sensor_connected = True
    
    print(f'Temperature: {temperature_value:.2f} °C')
    if temperature_value > TEMP_THRESHOLD:
        high_temperature = True     
    else:
        high_temperature = False

    # Convert alert state to numerical value to that it can be sent to Adafruit.IO
    if alert_state:
        alert_state_io = 1
    else:
        alert_state_io = 0

    # Send temperature information to Adafruit.IO
    # only at a predefined time interval or on first pass.
    if (now - last_io_post >= aio_post_time) or first_pass:

        last_io_post = now
        print('Posting temperature data to Adafruit.IO...')
        ada_resp = post.adafruit(secrets['aio_username'], secrets['aio_key'], aio_feeds['temperature'], temperature_value, RETRY_TIMES)
        ada_resp = post.adafruit(secrets['aio_username'], secrets['aio_key'], aio_feeds['voltage'], batt_voltage, RETRY_TIMES)
        ada_resp = post.adafruit(secrets['aio_username'], secrets['aio_key'], aio_feeds['alert'], alert_state_io, RETRY_TIMES)

    # Send temperature information to Home Assistant
    # only at a predefined time interval or on first pass.
    if (now - last_ha_post >= ha_post_time) or first_pass:

        last_ha_post = now
        print('Posting temperature data to Home Assistant...')
        ha_resp = mqtt.publish_temperature(ha_publish_topics['temperature'], temperature_value)
        ha_resp = mqtt.publish_alert(ha_publish_topics['alert'], alert_state)


    if high_temperature:

        if not alert_timer_started:
            alert_timer_started = True
            high_temp_time = now
            # Shows timer in OLED display
            timer_icon[0] = 1

        if now - high_temp_time >= WAITING_TIME:
            print(f'High temperature!.\nIt lasted more than the waiting time of {WAITING_TIME} seconds ({WAITING_TIME/60:.2f} mins.)')
            print('<< Sending Alerts >>')
            alert_state = True
            oleddisplay.display.wake()

            # Changes posting time 
            aio_post_time = ha_post_time = ALERT_POST_TIME

            # Shows alarm icon on OLED display
            alarm_icon[0] = 1
            #gc.collect()
        
        else:
            print(f'High temperature!.\nIt has not lasted more than the waiting time of {WAITING_TIME} seconds ({WAITING_TIME/60:.2f} mins.)')
            print(f'{now - high_temp_time} seconds elapsed ({(now - high_temp_time)/60:.2f} minutes).')
            timer_icon[0] = 1
    
    else:
        alert_timer_started = False
        alert_state = False
        timer_icon[0] = 0
        alarm_icon[0] = 0
        aio_post_time = AIO_POST_TIME
        ha_post_time = HA_POST_TIME

    if ada_resp:
        ada_info.text = "Ada:OK   |"
    else:
        ada_info.text = "Ada:Error|"

    if ha_resp:
        ha_info.text = "HA:OK"
    else:
        ha_info.text = "HA:Error"


    first_pass = False 
    time.sleep(LOOP_INTERVAL)
    
