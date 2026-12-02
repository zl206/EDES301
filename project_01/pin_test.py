import time
import Adafruit_BBIO.GPIO as GPIO

PIN = "P2_2"
GPIO.setup(PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

last = None
while True:
    v = GPIO.input(PIN)
    if v != last:
        print("pin reads", v)
        last = v
    time.sleep(0.05)