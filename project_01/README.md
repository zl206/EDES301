<h1>Twirls & Trace </h1>

<p>This project is a pintograph drawing machine controlled by a PocketBeagle. Two stepper motors turn two discs at constant speeds, and a wooden linkage attached to the discs moves a pen to draw spiral patterns. The speed of each disc is set with its own potentiometer, and a push button starts and stops both motors.</p>

<h2>How the Software Works</h2>

<p>main.py is a single Python script that runs on the PocketBeagle.</p>
<ol>
  <li>Reads the start/stop button on a GPIO pin (debounced).</li>
  <li>Reads each potentiometer through the on-board ADC and converts the reading into one of 10 speed settings.</li>
  <li>Converts the chosen speed (RPM) into a step frequency for the motor driver.</li>
  <li>Ramps the step frequency up gradually to avoid stalling the motor, and stops the motor immediately when stopping</li>
  <li>Outputs the step frequency as a hardware PWM signal on the STEP pin of each A4988 driver.</li>
</ol>

