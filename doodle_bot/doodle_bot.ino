// doodle_bot.ino
// Drives the bot through the move list made by path_finder.py.
// F = forward one line, L = turn left 90, R = turn right 90, E = end (LED on)

// ---- 1. PASTE THE LINE FROM path_finder.py HERE ----
char moves[] = {'F', 'R', 'F', 'R', 'F', 'L', 'F', 'R', 'F', 'R', 'F', 'L', 'F', 'E'};

// ---- 2. Pins: L298N -> Arduino Uno (keep the ENA/ENB jumper caps ON) ----
const int ML1 = 5;   // left motor  IN1
const int ML2 = 6;   // left motor  IN2
const int MR1 = 9;   // right motor IN3
const int MR2 = 10;  // right motor IN4
const int LED = 13;  // LED: pin 13 -> 220 ohm resistor -> LED -> GND

// ---- 3. Numbers you tune on the real arena ----
int SPEED_L = 200;          // 0-255. Bot curves right? lower SPEED_L. Curves left? lower SPEED_R.
int SPEED_R = 200;
int TURN_SPEED = 170;       // speed while spinning on the spot
unsigned long FORWARD_MS = 2000;  // time to drive one line. Too short? raise it.
unsigned long TURN_MS = 450;      // time for a 90 degree turn. Under-turns? raise it.
unsigned long PAUSE_MS = 300;     // stop between moves, less skid
unsigned long START_DELAY_MS = 3000;  // time to step back after pressing reset

// ---- motor helpers ----
void leftMotor(int speed) {          // + forward, - backward, 0 stop
  if (speed > 0)      { analogWrite(ML1, speed);  analogWrite(ML2, 0); }
  else if (speed < 0) { analogWrite(ML1, 0);      analogWrite(ML2, -speed); }
  else                { analogWrite(ML1, 0);      analogWrite(ML2, 0); }
}

void rightMotor(int speed) {
  if (speed > 0)      { analogWrite(MR1, speed);  analogWrite(MR2, 0); }
  else if (speed < 0) { analogWrite(MR1, 0);      analogWrite(MR2, -speed); }
  else                { analogWrite(MR1, 0);      analogWrite(MR2, 0); }
}

void stopMotors() {
  leftMotor(0);
  rightMotor(0);
}

// Soft start: speed up over about 150 ms so the wheels don't slip
void softStart(int left, int right) {
  for (int i = 1; i <= 5; i++) {
    leftMotor(left * i / 5);
    rightMotor(right * i / 5);
    delay(30);
  }
}

void forwardOne() {
  softStart(SPEED_L, SPEED_R);
  delay(FORWARD_MS - 150);
  stopMotors();
}

void turnLeft() {                    // spin on the spot: left back, right forward
  softStart(-TURN_SPEED, TURN_SPEED);
  delay(TURN_MS - 150);
  stopMotors();
}

void turnRight() {                   // spin on the spot: left forward, right back
  softStart(TURN_SPEED, -TURN_SPEED);
  delay(TURN_MS - 150);
  stopMotors();
}

void setup() {
  pinMode(ML1, OUTPUT);
  pinMode(ML2, OUTPUT);
  pinMode(MR1, OUTPUT);
  pinMode(MR2, OUTPUT);
  pinMode(LED, OUTPUT);
  digitalWrite(LED, LOW);
  stopMotors();
  Serial.begin(9600);
  delay(START_DELAY_MS);

  int count = sizeof(moves) / sizeof(moves[0]);
  for (int i = 0; i < count; i++) {
    char m = moves[i];
    Serial.print("Move ");
    Serial.print(i + 1);
    Serial.print(": ");
    Serial.println(m);
    if (m == 'F')      forwardOne();
    else if (m == 'L') turnLeft();
    else if (m == 'R') turnRight();
    else if (m == 'E') break;
    delay(PAUSE_MS);
  }

  stopMotors();
  digitalWrite(LED, HIGH);           // finished: LED on
  Serial.println("Done");
}

void loop() {
  // nothing: the drawing runs once. Press reset to run again.
}