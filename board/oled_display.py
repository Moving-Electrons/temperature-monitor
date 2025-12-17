"""
Helper script for configuring Adafruit's Oled Display board.
"""

import board
import displayio
from i2cdisplaybus import I2CDisplayBus
import terminalio
from adafruit_display_text import label
import adafruit_displayio_sh1107
import digitalio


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

        # Button C configuration with a pull-up resistor
        # buttons are pins 5, 21 and 20
        self.button_a = digitalio.DigitalInOut(board.D20)
        self.button_a.direction = digitalio.Direction.INPUT
        self.button_a.pull = digitalio.Pull.UP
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
        return img_sprite

    def text_area(self, text_position: tuple, display_text: str = "", text_size: int = 1):

        text_area = label.Label(terminalio.FONT, text=display_text, scale=text_size,
        color=0xFFFFFF, x=text_position[0], y=text_position[1])
        self.screen.append(text_area)
        return text_area





