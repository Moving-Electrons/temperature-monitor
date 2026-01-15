# Freezer Temperature Monitor

Project for monitoring temperature of a freezer using [Unexpected Maker's Feather S2](https://unexpectedmaker.com/shop.html#!/FeatherS2/p/578641221) microcontroller board and CircuitPython. Adafruit's 128x64 OLED display board shows relevant information on screen and handles user interaction through button presses.

Temperature values and high temperature alarm signals are posted to external platforms such as Adafruit.IO via REST API and Home Assistant via MQTT. HomeKit interaction is handled by Home Assistant's native HomeKit integration.

This project relies heavily on Adafruit's [CircuitPython libraries](https://circuitpython.org/libraries).

Repository includes:

- CircuitPython code
- CircuitPython firmware and library bundle files
- STL files for 3d-printed case

For detailed build information, visit  www.movingelectrons.net

![](temp_monitor_main.jpeg)

