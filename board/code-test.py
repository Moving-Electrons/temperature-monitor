import board
import busio
import displayio
import digitalio
import adafruit_displayio_sh1107

# Release any existing displays
displayio.release_displays()

# Initialize I2C for the OLED
i2c = busio.I2C(board.SCL, board.SDA)

# Configure Button with explicit pull-up
button_a = digitalio.DigitalInOut(board.D20)
button_a.direction = digitalio.Direction.INPUT
button_a.pull = digitalio.Pull.UP

# Initialize the display
display_bus = displayio.I2CDisplay(i2c, device_address=0x3C)
display = adafruit_displayio_sh1107.SH1107(display_bus, width=128, height=64)

# Create a display group
splash = displayio.Group()
display.root_group = splash

# Import time for debounce
import time

# Main loop with print debugging
while True:
    # Print button state for debugging
    print(f"Button state: {button_a.value}")
    
    # Check if Button is pressed (low when pressed)
    if button_a.value == False:
        print("Button pressed!")
        
        # Minimal delay to prevent multiple triggers
        time.sleep(0.2)