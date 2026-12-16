<h1>Twirls & Trace </h1>

<p>This project is a pintograph drawing machine controlled by a PocketBeagle. Two stepper motors turn two discs at constant speeds, and a wooden linkage attached to the discs moves a pen to draw spiral patterns. The speed of each disc is set with its own potentiometer, and a push button starts and stops both motors.</p>

<h2>How the Software Works</h2>

<p>main.py is a single Python script that runs on the PocketBeagle.</p>
<ol>
  <li>It reads the start/stop button on a GPIO pin</li>
  <li>Reads each potentiometer through the on-board ADC and converts the reading into one of 10 speed settings.</li>
  <li>Converts the chosen speed (RPM) into a step frequency for the motor driver.</li>
  <li>Ramps the step frequency up gradually to avoid stalling the motor, and stops the motor immediately when stopping</li>
  <li>Outputs the step frequency as a hardware PWM signal on the STEP pin of each A4988 driver.</li>
</ol>

<h2>Running the Machine</h2>
<ul>
  <li>Turning potentiometers A or B --> Selects the speed of motor A or B. Terminal prints this new setting </li>
  <li>Press the button --> Toggles between RUNNING and STOPPED states</li>
  <li>Turn a potentiometer while running --> The motor changes speed. Increases are ramped gradually and decreases occur immediately.</li>
  <li>Press button while running --> Both motors stop immediately</li>
</ul>

<h2>Speed Settings</h2>
<p>The 10 different possible RPM values are: 0, 1, 2, 3, 4, 5, 6, 8, 10, 12</p>

<h2>Settings you can Change</h2>
<ul>
  <li>Edit RPM_LEVELS to change list of available speeds</li>
  <li>Set direction in MOTORS to 0 or 1 to reverse a motor's direction</li>
</ul>
