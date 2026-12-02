import time
import Adafruit_BBIO.GPIO as GPIO

BUTTON_PIN = "P2_2"
DEBOUNCE_S = 0.05

ADC_PATHS = {
    "A": "/sys/bus/iio/devices/iio:device0/in_voltage0_raw",
    "B": "/sys/bus/iio/devices/iio:device0/in_voltage1_raw",
}

RPM_LEVELS = [0, 2.5, 5, 7.5, 10, 12.5, 15, 17.5, 20, 22.5, 25, 27.5, 30]

STEPS_PER_REV = 200 * 16   
ADC_MAX = 4095
HYST = 40

N = len(RPM_LEVELS)
WIDTH = (ADC_MAX + 1) / N


def read_adc(path, n=16):
    total = 0
    for _ in range(n):
        with open(path) as f:
            total += int(f.read())
    return total / n


def raw_to_level(raw, current):
    target = min(N - 1, int(raw / WIDTH))
    if current is None:
        return target
    if target > current and raw >= target * WIDTH + HYST:
        return target
    if target < current and raw <= (target + 1) * WIDTH - HYST:
        return target
    return current


def rpm_to_step_hz(rpm):
    return rpm / 60 * STEPS_PER_REV


#setup
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

running = False
levels = {"A": None, "B": None}
last_state = GPIO.input(BUTTON_PIN)   # 1 = not pressed, 0 = pressed
last_change = 0.0

print("STOPPED. Press the button to start. Ctrl+C to quit.\n")

try:
    while True:
        state = GPIO.input(BUTTON_PIN)
        now = time.time()
        if state != last_state and (now - last_change) > DEBOUNCE_S:
            last_change = now
            last_state = state
            if state == 0:      # button just pressed
                running = not running
                print("RUNNING" if running else "STOPPED")
                if running:
                    for name in levels:  # show current speeds on start
                        if levels[name] is not None:
                            rpm = RPM_LEVELS[levels[name]]
                            print(f"  Disc {name}: {rpm} RPM ({rpm_to_step_hz(rpm):.1f} Hz)")

        #potentiometers, only act on changes when running
        for name, path in ADC_PATHS.items():
            raw = read_adc(path)
            new = raw_to_level(raw, levels[name])
            if new != levels[name]:
                levels[name] = new
                if running:
                    rpm = RPM_LEVELS[new]
                    print(f"Disc {name}: {rpm} RPM ({rpm_to_step_hz(rpm):.1f} Hz)")

        time.sleep(0.02)

except KeyboardInterrupt:
    print("\nDone.")
finally:
    GPIO.cleanup()