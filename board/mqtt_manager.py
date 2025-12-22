"""
Helper script for handling mqtt client
"""
import adafruit_minimqtt.adafruit_minimqtt as MQTT

# Topic definition
TOPIC_TEMP_THRESHOLD = "/sensor/freezer/temperature/threshold"
TOPIC_TEMP_TIME = "/sensor/freezer/temperature/time"


class MQTT_Client:

    def __init__(self, pool, mqtt_broker, mqtt_username, pswd):
        
        # Set up a MiniMQTT Client
        self.client = MQTT.MQTT(
        broker = mqtt_broker,
        username = mqtt_username,
        password = pswd,
        socket_pool = pool,
        port = 1883,
        client_id = 'freezer-temp-sensor',
        )

        self.connected = False
        self.temp_th = None
        self.temp_time = None
        
        # Register callbacks at initialization
        self.client.on_connect = self.connect_actions
        self.client.on_disconnect = self.disconnect_actions
        self.client.on_message = self.message_actions

    # --- Callbacks ---
    '''
    These are the functions called by minimqtt when certain
    events occur. eg. "on_connect" event.
    '''

    def connect_actions(self, client, userdata, flags, rc):
        print('Connected to MQTT broker.')
        self.connected = True
        
        # Subscribe to topics
        print(f'Subscribing to:\n{TOPIC_TEMP_THRESHOLD}\n{TOPIC_TEMP_TIME}')
        self.client.subscribe(TOPIC_TEMP_THRESHOLD)
        self.client.subscribe(TOPIC_TEMP_TIME)

    def disconnect_actions(self, client, userdata, rc):
        print('MQTT disconnected')
        self.connected = False

    def message_actions(self, client, topic, payload):
        print(f'MQTT message on {topic}: {payload}')

        if topic == TOPIC_TEMP_THRESHOLD:
            self.temp_th = float(payload)
        if topic == TOPIC_TEMP_TIME:
            self.temp_time = float(payload)
        
    
    # -- Methods --
    def get_connected(self):
        print('Connecting to MQTT broker...')
        self.client.connect()

    def loop(self):
        self.client.loop()

    def publish(self):
        pass


        




