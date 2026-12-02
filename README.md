# ErgoMaker

Aplicação desktop para monitoramento postural em tempo real utilizando visão computacional e alertas físicos via hardware embarcado.

O **ErgoMaker** captura e analisa pontos anatômicos pela webcam para identificar desvios posturais durante o uso do computador — como inclinação da cabeça e do tronco, assimetria ou elevação dos ombros e aproximação excessiva da tela — exibindo orientações ergonômicas na tela e disparando alertas em um módulo externo conectado via USB.

### Funcionalidades
- **Monitoramento em tempo real:** detecção de postura por visão computacional com MediaPipe e OpenCV.
- **Calibração personalizada:** registro da postura ideal do usuário como linha de base da sessão.
- **Alertas físicos via USB:** integração serial com Arduino Uno para acionamento de alerta externo (buzzer, LED ou motor de vibração).
- **Histórico de sessões:** persistência e visualização de métricas de acompanhamento postural.

### Stack
- **Software:** Python, PySide6, OpenCV, MediaPipe
- **Hardware:** Arduino Uno (ATmega328 / CH340) via Serial USB
