# Helper script for handling wifi connection
import socketpool
#import time

# 2023-01-26 There seems to be a bug associated with the ESP-IDF code the 
# results in getting the error "MemoryError: Failed to allocate Wifi memory"
# when importing the wifi library. There is an open issue on adafruit associated 
# to this (https://github.com/adafruit/circuitpython/issues/7448). 
while True:
    try:
        import wifi
        break
    except (MemoryError) as error:
        print(f'Error: {error}')
        #time.sleep(5)
        print('Hard resetting board...')
        microcontroller.reset()
        continue

# Uncomment next line when using Web Workflow and scanning for networks below.  
#wifi.radio.stop_scanning_networks()

def get_connected(tries: int):

    # Get wifi details and more from a secrets.py file
    try:
        from secrets import secrets
    except ImportError:
        print("WiFi secrets are kept in secrets.py, please add them there!")
        raise

    print("My MAC addr:", [hex(i) for i in wifi.radio.mac_address])
    print(f'all> {wifi.radio.mac_address}')

    # Uncomment below to scan and show available networks. 
    # Note: If using Web Workflow, scanning for networks as done below may cause
    # conflicts. Uncomment the line on top of the script 
    # (wifi.radio.stop_scanning_networks()) to stop scanning for 
    # networks from the beginning. 
    #print("Available WiFi networks:")
    #for network in wifi.radio.start_scanning_networks():
    #    print("\t%s\t\tRSSI: %d\tChannel: %d" % (str(network.ssid, "utf-8"),
    #            network.rssi, network.channel))
    #wifi.radio.stop_scanning_networks()

    print("Connecting to %s"%secrets["ssid"])
    for i in range(tries):
        try: 
            print(f"trying {i} of {tries} tries.")
            wifi.radio.connect(secrets["ssid"], secrets["password"])
            break
        except (ConnectionError) as error:
            print(f'Connection error:\n{error}\nRetrying...')
            #time.sleep(0.5)
            continue
    
    if wifi.radio.connected:
        print("Connected to %s!"%secrets["ssid"])
        print("My IP address is", wifi.radio.ipv4_address)
    return


# Creates a socketpool using the wifi radio's available sockets. 
# This is performed so we don't need to re-use sockets. 
def create_pool():
	pool = socketpool.SocketPool(wifi.radio)
	return pool


def is_connected():
    return wifi.radio.connected