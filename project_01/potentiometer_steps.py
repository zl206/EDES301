import time

# ADC inputs: potentiometer A is on P1_19, and potentiometer B is on P1_21
ADC_PATHS = {
    "A": "/sys/bus/iio/devices/iio:device0/in_voltage0_raw",
    "B": "/sys/bus/iio/devices/iio:device0/in_voltage1_raw",
}


RPM_LEVELS = [0, 2.5, 5, 7.5, 10, 12.5, 15, 17.5, 20, 22.5, 25, 27.5, 30]

STEPS_PER_REV = 200 * 16   # 1.8 degree motor at 1/16 microstepping
ADC_MAX = 4095             # 12-bit ADC
HYST = 40                  # counts of hysteresis to stop flickering at boundaries

N = len(RPM_LEVELS)
WIDTH = (ADC_MAX + 1) / N  # ADC counts per level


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


# print mapping table once
print("Pot range (ADC counts) -> RPM -> step frequency")
for i, rpm in enumerate(RPM_LEVELS):
    lo, hi = int(i * WIDTH), int((i + 1) * WIDTH) - 1
    print(f"  {lo:4d} - {hi:4d}  ->  {rpm:6.2f} RPM  ->  {rpm_to_step_hz(rpm):7.1f} Hz")
print("\nTurn the pots. Press Ctrl+C to stop.\n")

levels = {"A": None, "B": None}
try:
    while True:
        for name, path in ADC_PATHS.items():
            raw = read_adc(path)
            new = raw_to_level(raw, levels[name])
            if new != levels[name]:
                levels[name] = new
                rpm = RPM_LEVELS[new]
                print(f"Pot {name}: raw {raw:6.0f} -> level {new} -> "
                      f"{rpm:.2f} RPM ({rpm_to_step_hz(rpm):.1f} Hz)")
        time.sleep(0.1)
except KeyboardInterrupt:
    print("\nDone.")