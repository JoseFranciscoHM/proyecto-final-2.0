from machine import ADC, Pin, UART, I2C
import time
from ssd1306 import SSD1306_I2C

# ─── OLED (I2C0: GP4=SDA, GP5=SCL) ───
i2c = I2C(0, scl=Pin(5), sda=Pin(4), freq=400000)
oled = SSD1306_I2C(128, 64, i2c)

oled.fill(0)
oled.text("Futbolito FPGA", 8, 0)
oled.text("Iniciando...", 8, 16)
oled.show()

# ─── UART para FPGA ───
# TX en GP0 (Pin 1) → FPGA GPIO_1[1] (PIN_AC15)
uart = UART(0, baudrate=115200, tx=Pin(0), rx=Pin(1))

# ─── ADC Joysticks ───
joy_l_y = ADC(Pin(26))  # Joystick Izquierdo (GP26 / ADC0)
joy_r_y = ADC(Pin(27))  # Joystick Derecho   (GP27 / ADC1)

# ─── LED integrado ───
led = Pin(25, Pin.OUT)
led.value(1)

# ─── Umbrales ───
THRESHOLD_UP = 45000
THRESHOLD_DOWN = 20000

# ─── Variables para OLED ───
OLED_REFRESH = 5  # actualizar OLED cada ~5 ciclos (50ms)
refresh_cnt = 0

oled.fill(0)
oled.text("Futbolito FPGA", 8, 0)
oled.hline(0, 10, 128, 1)
oled.text("L:", 0, 16)
oled.text("R:", 0, 28)
oled.text("FPGA:", 0, 40)
oled.text("OK", 8, 56)
oled.show()

last_l_dir = ""
last_r_dir = ""
last_byte = 0xFF

try:
    while True:
        val_l = joy_l_y.read_u16()
        val_r = joy_r_y.read_u16()

        # ─── Decodificar para FPGA ───
        control_byte = 0xFF

        if val_l > THRESHOLD_UP:
            control_byte &= ~(1 << 0)
        elif val_l < THRESHOLD_DOWN:
            control_byte &= ~(1 << 1)

        if val_r > THRESHOLD_UP:
            control_byte &= ~(1 << 2)
        elif val_r < THRESHOLD_DOWN:
            control_byte &= ~(1 << 3)

        uart.write(bytes([control_byte]))

        # ─── Refrescar OLED ───
        refresh_cnt += 1
        if refresh_cnt >= OLED_REFRESH:
            refresh_cnt = 0
            led.toggle()

            # Direcciones
            def dir_label(val):
                if val > THRESHOLD_UP:
                    return "UP"
                elif val < THRESHOLD_DOWN:
                    return "DN"
                return "--"

            l_dir = dir_label(val_l)
            r_dir = dir_label(val_r)

            # Solo redibujar si cambió algo
            if l_dir != last_l_dir or r_dir != last_r_dir or control_byte != last_byte:
                # Borrar líneas de datos
                oled.fill_rect(16, 16, 112, 8, 0)
                oled.fill_rect(16, 28, 112, 8, 0)
                oled.fill_rect(40, 40, 88, 8, 0)

                oled.text("{:5d} {}".format(val_l, l_dir), 16, 16)
                oled.text("{:5d} {}".format(val_r, r_dir), 16, 28)
                oled.text("0x{:02X}".format(control_byte), 40, 40)
                oled.show()

                last_l_dir = l_dir
                last_r_dir = r_dir
                last_byte = control_byte

except KeyboardInterrupt:
    oled.fill(0)
    oled.text("Detenido", 8, 24)
    oled.show()
    led.value(0)
