# ErgoMaker

Aplicativo desktop que usa a webcam para monitorar a postura em tempo real, avisa quando a postura inadequada se mantém por alguns segundos e guarda o histórico das sessões.

## Como rodar

Requer Python 3.10+ e uma webcam.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
ergomaker                        # ou: python -m ergomaker.main
```

O banco SQLite fica em `~/.ergomaker/ergomaker.db`.

## Como usar

1. Em **Monitoramento**, clique em **Iniciar**.
2. Sente-se numa postura boa e clique em **Calibrar Postura**. Essa posição vira a referência, o que compensa o ângulo da webcam e liga a detecção de ombros tensos e de proximidade da tela.
3. Se a postura inadequada durar 5 s, aparece o alerta em vermelho, toca um beep e (se houver) o buzzer do Arduino.
4. Ao clicar em **Encerrar**, o app abre o **Resumo** da sessão. Sessões antigas ficam no **Histórico**.

## Arduino (opcional)

1. Abra `arduino/ergomaker_buzzer/ergomaker_buzzer.ino` na Arduino IDE e envie para a placa (buzzer no pino 8; ajuste `BUZZER_ATIVO` conforme o buzzer).
2. Deixe o Arduino ligado no USB e abra o ErgoMaker. A porta é detectada sozinha.
3. Se não detectar, defina a porta antes de abrir o app: `set ERGOMAKER_ARDUINO_PORT=COM3` (Windows) ou `export ERGOMAKER_ARDUINO_PORT=/dev/ttyUSB0` (Linux).

Sem Arduino o app funciona normalmente. Para testar só a placa: `python scripts/teste_arduino.py COM3`. Feche a Arduino IDE (Monitor Serial) antes, senão a porta fica ocupada.

## Testes

```bash
pytest
```

Para testar só a câmera e o detector, sem interface: `python scripts/test_vision.py`.

## Como funciona

```
Câmera -> PoseDetector (MediaPipe) -> PostureAnalyzer -> PersistenceTimer (alerta) -> Repository (SQLite)
                                                                                   |-> Interface (PySide6)
                                                                                   \-> ArduinoAlert (buzzer)
```

O pipeline roda numa `QThread` (`integration/worker.py`) e manda resultados e frames para a interface por sinais.

## Estrutura

| Pasta | Módulo | Responsável |
|---|---|---|
| `src/ergomaker/vision` | Câmera e detecção de pose | Poção |
| `src/ergomaker/core` | Análise postural, alertas e recomendações | Lukas |
| `src/ergomaker/interface` | Telas (início, monitoramento, histórico, resumo) | César |
| `src/ergomaker/persistence`, `src/ergomaker/integration` | Banco, pipeline e integração | Cadu |
| `arduino/` | Firmware do buzzer | Poção |

O modelo de pose está em `models/pose_landmarker_lite.task`.
