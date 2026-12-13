import time
import Adafruit_BBIO.GPIO as GPIO
import Adafruit_BBIO.PWM as PWM

BUTTON_PIN = "P2_2"

MOTORS = {
    "A": {"adc": "/sys/bus/iio/devices/iio:device0/in_voltage0_raw",
          "step": "P1_36", "dir": "P2_4", "direction": 0},
    "B": {"adc": "/sys/bus/iio/devices/iio:device0/in_voltage1_raw",
          "step": "P2_1", "dir": "P2_6", "direction": 0},
}


#Speed settings
RPM_LEVELS = [0, 1, 2, 3, 4, 5, 6, 8, 10, 12]   # output-shaft RPM
STEPS_PER_REV = 2038 * 16     # 28BYJ-48 geared output, A4988 at 1/16 microstepping
MAX_ACCEL_HZ_PER_S = 2000
MIN_HZ = 5

ADC_MAX = 4095
HYST = 40
DEBOUNCE_S = 0.05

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


def apply_step_rate(m, hz):
    #Fully stops the PWM below MIN_HZ; starts or retunes it otherwise
    if hz < MIN_HZ:
        if m["pwm_on"]:
            PWM.stop(m["step"])
            m["pwm_on"] = False
    else:
        if not m["pwm_on"]:
            PWM.start(m["step"], 50, hz)
            m["pwm_on"] = True
        else:
            PWM.set_frequency(m["step"], hz)


#Setup
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
for m in MOTORS.values():
    GPIO.setup(m["dir"], GPIO.OUT)
    GPIO.output(m["dir"], GPIO.HIGH if m["direction"] else GPIO.LOW)
    m.update(level=None, hz=0.0, applied=0.0, pwm_on=False)

running = False
last_state = GPIO.input(BUTTON_PIN)
last_change = 0.0
last_time = time.time()

print("STOPPED. Press the button to start. Ctrl+C to quit.\n")

try:
    while True:
        now = time.time()
        dt = now - last_time
        last_time = now

        #button: toggle start/stop
        state = GPIO.input(BUTTON_PIN)
        if state != last_state and (now - last_change) > DEBOUNCE_S:
            last_change = now
            last_state = state
            if state == 0:
                running = not running
                print("RUNNING" if running else "STOPPED")

        for name, m in MOTORS.items():
            # potentiometer
            raw = read_adc(m["adc"])
            new = raw_to_level(raw, m["level"])
            if new != m["level"]:
                m["level"] = new
                rpm = RPM_LEVELS[new]
                print(f"Motor {name}: {rpm} RPM ({rpm_to_step_hz(rpm):.0f} Hz)")

            # Target step rate
            if running and m["level"] is not None:
                target_hz = rpm_to_step_hz(RPM_LEVELS[m["level"]])
            else:
                target_hz = 0.0

            # Slow down/stop immediately, speed up gradually
            if target_hz <= m["hz"]:
                m["hz"] = target_hz
            else:
                m["hz"] = min(target_hz, max(m["hz"] + MAX_ACCEL_HZ_PER_S * dt, MIN_HZ))

            if m["hz"] != m["applied"]:
                apply_step_rate(m, m["hz"])
                m["applied"] = m["hz"]

        time.sleep(0.02)

except KeyboardInterrupt:
    print("\nDone.")
finally:
    for m in MOTORS.values():
        if m["pwm_on"]:
            PWM.stop(m["step"])
    PWM.cleanup()
    GPIO.cleanup()