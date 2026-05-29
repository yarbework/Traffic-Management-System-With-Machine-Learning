const int r1 = 2; const int y1 = 3; const int g1 = 4; 
const int r2 = 5; const int y2 = 6; const int g2 = 7; 
const int debugLed = 13; 

void setup() {
  Serial.begin(9600);
  pinMode(r1, OUTPUT); pinMode(y1, OUTPUT); pinMode(g1, OUTPUT);
  pinMode(r2, OUTPUT); pinMode(y2, OUTPUT); pinMode(g2, OUTPUT);
  pinMode(debugLed, OUTPUT);
  
  setAllRed();
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();
    
    digitalWrite(debugLed, !digitalRead(debugLed));
    
    switch (command) {
      case '1': 
        digitalWrite(g1, HIGH); digitalWrite(y1, LOW);  digitalWrite(r1, LOW);
        digitalWrite(g2, LOW);  digitalWrite(y2, LOW);  digitalWrite(r2, HIGH);
        break;
        
      case '2':
        digitalWrite(g1, LOW);  digitalWrite(y1, HIGH); digitalWrite(r1, LOW);
        digitalWrite(g2, LOW);  digitalWrite(y2, LOW);  digitalWrite(r2, HIGH);
        break;
        
      case '3':
        digitalWrite(g1, LOW);  digitalWrite(y1, LOW);  digitalWrite(r1, HIGH);
        digitalWrite(g2, HIGH); digitalWrite(y2, LOW);  digitalWrite(r2, LOW);
        break;
        
      case '4': 
        digitalWrite(g1, LOW);  digitalWrite(y1, LOW);  digitalWrite(r1, HIGH);
        digitalWrite(g2, LOW);  digitalWrite(y2, HIGH); digitalWrite(r2, LOW);
        break;

      case 'S': 
        setAllRed();
        break;
    }
  }
}

void setAllRed() {
  digitalWrite(g1, LOW); digitalWrite(y1, LOW); digitalWrite(r1, HIGH);
  digitalWrite(g2, LOW); digitalWrite(y2, LOW); digitalWrite(r2, HIGH);
}








// YMK/2026