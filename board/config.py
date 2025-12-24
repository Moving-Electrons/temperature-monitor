# Adafruit.IO and Home Assistant configuration

aio_feeds = {
	'temperature': 'freezer-temperature',
	'alert': 'freezer-temperature-alert',
	'voltage': 'freezer-battery-voltage'
}

ha_subscribe_topics = {
	'threshold': '/sensor/freezer/temperature/threshold',
	'waiting_time': '/sensor/freezer/temperature/time'
}

ha_publish_topics = {
	'temperature': '/sensor/freezer/temperature/value',
	'alert': '/sensor/freezer/temperature/alert'
}

