import board
import analogio
import time

#import board
import displayio
from i2cdisplaybus import I2CDisplayBus
import terminalio
from adafruit_display_text import label
import adafruit_displayio_sh1107

battery_monitor = analogio.AnalogIn(board.IO10)

def get_voltage():
    # Takes several samples for more stables values
    samples = [battery_monitor.value for _ in range(10)]
    average = sum(samples)/len(samples)

    #reading = battery_monitor.value
    print(f"raw value: {average}")

    # Convert ADC reading to voltage
    #voltage = (average * 3.3) / 65535
    # Account for voltage divider (assuming equal resistors)
    #battery_voltage = voltage * 2

    # formula above not working as expected on FeatherS2
    # following fourmula based on multimeter reading on
    # BAT pin

    battery_voltage = (average * 4.181)/41054
    return battery_voltage

def get_percentage():
    voltage = get_voltage()
    percentage = (voltage - 3.3) / (4.2 - 3.3) * 100
    percentage = max(0, min(100, percentage))
    return percentage


# ---

# 
        

class OledDisplay:

    def __init__(self):
        
        displayio.release_displays()
        # I2C settings
        self.i2c = board.I2C()  # uses board.SCL and board.SDA
        #i2c = board.STEMMA_I2C()  # For using the built-in STEMMA QT connector on a microcontroller
        self.display_bus = I2CDisplayBus(self.i2c, device_address=0x3C)

        # SH1107 is vertically oriented 64x128
        WIDTH = 128
        HEIGHT = 64
        BORDER = 2
        #ROTATION=90

        self.display = adafruit_displayio_sh1107.SH1107(self.display_bus, width=WIDTH, height=HEIGHT)

        self.screen = displayio.Group()
        self.display.root_group = self.screen

        color_bitmap = displayio.Bitmap(WIDTH, HEIGHT, 1)
        color_palette = displayio.Palette(1)
        #color_palette[0] = 0xFFFFFF  # White
        color_palette[0] = 0x000000  # Black

        bg_sprite = displayio.TileGrid(color_bitmap, pixel_shader=color_palette, x=0, y=0)
        self.screen.append(bg_sprite)
        return

    
    def add_image(self, image_location: str, image_size: tuple, image_position: tuple):

        img_file = open(image_location, "rb")
        img = displayio.OnDiskBitmap(img_file)
        img_sprite = displayio.TileGrid(img,
            pixel_shader=getattr(img, 'pixel_shader', displayio.ColorConverter()),
            width = 1,
            height = 1,
            tile_width = image_size[0],
            tile_height = image_size[1],
            x = image_position[0],
            y = image_position[1])
        self.screen.append(img_sprite)
        return

    def text_area(self, text_position: tuple, display_text: str = "", text_size: int = 1):

        text_area = label.Label(terminalio.FONT, text=display_text, scale=text_size,
        color=0xFFFFFF, x=text_position[0], y=text_position[1])
        self.screen.append(text_area)
        return text_area






oled_display = OledDisplay()

oled_display.add_image("/images/sf-wifi-14x11.bmp", (14,11), (0,0))
oled_display.add_image("/images/sf-battery-22x10.bmp", (22,10), (80,0))
battery_info = oled_display.text_area((105,5))

post_info = oled_display.text_area((0, 25), "Ada: OK | Home: OK")

oled_display.add_image("/images/sf-thermometer-30x29.bmp", (30,29), (0,35))
temp_info = oled_display.text_area((45,49), "-06 C", 2)



'''
batt_file = open("/images/sf-battery-white-22x10.bmp", "rb")
batt = displayio.OnDiskBitmap(batt_file)
batt_sprite = displayio.TileGrid(batt,
    pixel_shader=getattr(batt, 'pixel_shader', displayio.ColorConverter()),
    width = 1,
    height = 1,
    tile_width = 22,
    tile_height = 10,
    x = 80,
    y = 0)
oled_display.screen.append(batt_sprite)

thermometer_file = open("/images/sf-thermometer-30x29.bmp", "rb")
thermometer = displayio.OnDiskBitmap(thermometer_file)
thermometer_sprite = displayio.TileGrid(thermometer,
    pixel_shader=getattr(thermometer, 'pixel_shader', displayio.ColorConverter()),
    width = 1,
    height = 1,
    tile_width = 30,
    tile_height = 29,
    x = 0,
    y = 0)
oled_display.screen.append(thermometer_sprite)


text1 = "this is a test"
text_area = label.Label(terminalio.FONT, text=text1, color=0xFFFFFF, x=9, y=50)
oled_display.screen.append(text_area)

battery_text = ""*6
battery_chg = label.Label(terminalio.FONT, text=text1, color=0xFFFFFF, x=105, y=5)
oled_display.screen.append(battery_chg)
'''


while True:
    voltage = get_voltage()
    percentage = get_percentage()
    battery_info.text = f"{voltage:.2f}"

    print(f"Battery: {voltage}V ({percentage:.1f}%)")
    time.sleep(1)
