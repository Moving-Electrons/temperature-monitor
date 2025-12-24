"""
Helper script for handling mqtt client
"""
import adafruit_minimqtt.adafruit_minimqtt as MQTT
from config import ha_subscribe_topics
#import time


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
        '''
        Connects to MQTT broker.
        '''
        print('Connected to MQTT broker.')
        self.connected = True

    def disconnect_actions(self, client, userdata, rc):
        print('MQTT disconnected')
        self.connected = False

    def message_actions(self, client, topic, payload):
        print(f'MQTT message on {topic}: {payload}')

        if topic == ha_subscribe_topics['threshold']:
            self.temp_th = float(payload)
        if topic == ha_subscribe_topics['waiting_time']:
            self.temp_time = float(payload)
        
    
    # -- Methods --
    def get_connected(self):
        
        # No need to "retry" connection
        # miniMQTT handles that.
        print(f'Connecting to MQTT broker at {self.client.broker}...')
        self.client.connect()
                

    def loop(self):
        self.client.loop()

    def subscribe(self):
        for topic in ha_subscribe_topics.values():
            print(f'Subscribing to topic at: {topic}...')
            self.client.subscribe(topic)


    def publish_temperature(self, topic, temperature):

        # miniMQTT doesn't return publish acknowledgement.
        # However, if publishing fails, it will raise an error.
        try:
            self.client.publish(topic, str(temperature), qos=1, retain=True)
        except Exception as e:
            print(f'MQTT Publish of temperature value failed: {e}')
            return False 
        return True

    def publish_alert(self, topic, alarm_state):

        if alarm_state == True:
            payload = "true"
        else:
            payload = "false"

        try:
            self.client.publish(topic, payload, qos=1, retain=True)
            return True
        except Exception as e:
            print(f'MQTT Publish of alarm state failed: {e}')
            return False


        




