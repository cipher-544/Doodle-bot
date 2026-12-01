# Doodle Bot

An autonomous 2-wheel drawing robot built for **Chrome Strokes**, a robotics event at MNNIT Allahabad.
The bot reads a pattern image, works out the path between ArUco markers, and draws it with a pen on a 250 × 250 cm arena, then lights an LED at the finish.

## How it works

1. **Eyes (laptop):** `path_finder.py` uses Python + OpenCV to find the ArUco markers in the pattern image, joins them in ID order (0 → 1 → 2 …), and turns the path into a move list.
2. **Brain (Arduino Uno):** `doodle_bot.ino` stores the move list and drives the motors through it.
3. **Body:** a 2WD chassis with an L298N motor driver and a pen mounted midway between the wheels.

Move codes: `F` = forward one line, `L` = turn left 90°, `R` = turn right 90°, `E` = end (LED on).

## Repository

| File | What it does |
|---|---|
| `path_finder.py` | Reads the pattern image and prints the move list plus a ready-to-paste Arduino line |
| `doodle_bot/doodle_bot.ino` | Arduino code that follows the move list |
| `test.png` | Sample pattern for testing |

## Hardware

| Part | Qty |
|---|---|
| Arduino Uno + USB cable | 1 |
| L298N motor driver | 1 |
| 2WD chassis with 2 DC gear motors and a caster wheel | 1 |
| Battery pack (7.4–12 V) | 1 |
| LED + 220 Ω resistor | 1 |
| Marker pen and holder | 1 |

### Wiring

| L298N | Arduino Uno |
|---|---|
| IN1, IN2 (left motor) | pins 5, 6 |
| IN3, IN4 (right motor) | pins 9, 10 |
| GND | GND (shared with battery) |

- Keep the ENA/ENB jumper caps on.
- LED: pin 13 → 220 Ω resistor → LED → GND.
- Mount the pen exactly midway between the two wheels, on the axle line, so spin turns give sharp 90° corners.

## Software setup

```bash
pip install opencv-contrib-python numpy
```

Install the Arduino IDE and select **Tools → Board → Arduino Uno**.

## Usage

1. Run the path finder on the pattern image:
   ```bash
   python path_finder.py pattern1.png
   ```
   Example output:
   ```
   Dictionary: DICT_4X4_50 | markers found: 8
   Marker order: [0, 1, 2, 3, 4, 5, 6, 7]
   Moves: F R F R F L F R F R F L F E
   char moves[] = {'F', 'R', 'F', 'R', 'F', 'L', 'F', 'R', 'F', 'R', 'F', 'L', 'F', 'E'};
   ```
   A window shows the detected path in red. Press any key to close it.
2. Paste the `char moves[]` line into `doodle_bot.ino`, replacing the old one.
3. Upload to the Arduino, place the bot at the start, and press reset. It waits 3 seconds, then draws.

## Features

- Tries several ArUco dictionaries, so it works whatever marker type the organisers print
- Uses marker centres and snaps turns to 90°, so a slightly tilted marker doesn't flip a turn
- Reports which markers it found instead of crashing on a missing one
- Spin-on-the-spot turns, soft start and a short pause between moves for less drift

## Tuning

Tune these numbers at the top of `doodle_bot.ino` on chart paper first:

| Setting | What to change |
|---|---|
| `SPEED_L`, `SPEED_R` | Bot curves right → lower `SPEED_L`; curves left → lower `SPEED_R` |
| `FORWARD_MS` | Time to drive one line |
| `TURN_MS` | Time for a 90° turn; under-turns → raise it |
| `TURN_SPEED` | Speed while turning |

## Credits

Wiring and approach inspired by [DoodleBot_1st](https://github.com/aryan-anand-sde/DoodleBot_1st).

## Author

Devansh Agarwal, B.Tech Electrical Engineering, MNNIT Allahabad
