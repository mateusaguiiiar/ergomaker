
#define BUZZER_PIN 8

// true = buzzer ativo
// false = buzzer passivo
#define BUZZER_ATIVO false

const unsigned long ALERT_DURATION = 700;

bool alertActive = false;
unsigned long alertStart = 0;

String command = "";

void turnOnBuzzer() {

  if (BUZZER_ATIVO) {
    digitalWrite(BUZZER_PIN, HIGH);
  } else {
    tone(BUZZER_PIN, 2000);
  }

  alertActive = true;
  alertStart = millis();

  Serial.println("ALERT_STARTED");
}

void turnOffBuzzer() {

  digitalWrite(BUZZER_PIN, LOW);
  noTone(BUZZER_PIN);

  alertActive = false;

  Serial.println("ALERT_FINISHED");
}

void setup() {

  pinMode(BUZZER_PIN, OUTPUT);

  digitalWrite(BUZZER_PIN, LOW);

  Serial.begin(115200);

  Serial.println("ERGOMAKER_READY");
}

void loop() {

  while (Serial.available() > 0) {

    char received = Serial.read();

    if (received == '\n') {

      command.trim();

      if (command == "VIBRATE") {
        turnOnBuzzer();
      }

      else if (command == "STOP") {
        turnOffBuzzer();
      }

      command = "";
    }

    else if (received != '\r') {
      command += received;
    }
  }

  if (alertActive &&
      millis() - alertStart >= ALERT_DURATION) {

    turnOffBuzzer();
  }
}
