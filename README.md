# ErgoMaker
 
**Monitoramento de postura em tempo real usando a webcam.**
 
O ErgoMaker é um aplicativo desktop que observa a sua postura enquanto você usa o computador. Quando você fica numa posição ruim por tempo demais, ele avisa na tela, com som e, opcionalmente, com um buzzer ligado a um Arduino. Cada sessão fica salva, com resumo e histórico.
 
---
 
## Sumário
 
- [O problema](#o-problema)
- [Funcionalidades](#funcionalidades)
- [Tecnologias](#tecnologias)
- [Como funciona](#como-funciona)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Instalação](#instalação)
- [Como usar](#como-usar)
- [Arduino (opcional)](#arduino-opcional)
- [Configuração](#configuração)
- [Testes](#testes)
- [Solução de problemas](#solução-de-problemas)
- [Equipe](#equipe)
 
---
 
## O problema
 
Quem passa horas em frente ao computador quase nunca percebe a postura piorando: a cabeça vai para a frente, os ombros sobem, o tronco entorta. A postura inadequada mantida por muito tempo é um dos fatores de risco para as LER/DORT (lesões por esforço repetitivo). Segundo o estudo *Saúde Brasil 2018*, do Ministério da Saúde, foram notificados mais de 67 mil casos de LER/DORT no Brasil entre 2007 e 2016, um aumento de 189% no período.
 
O ErgoMaker faz o papel de alguém que fica de olho na sua postura e avisa na hora certa, sem precisar de nenhum sensor além da webcam.
 
## Funcionalidades
 
- **Detecção de pose em tempo real** pela webcam, com os pontos do corpo desenhados sobre a imagem.
- **Análise de 5 critérios de postura**: cabeça inclinada, ombros desalinhados, tronco inclinado, ombros tensos e proximidade da tela.
- **Calibração**: a sua postura correta vira a referência, o que compensa o ângulo da webcam.
- **Alerta inteligente**: só dispara depois de 5 s seguidos de má postura, para não incomodar a cada movimento.
- **Três formas de alerta**: aviso vermelho na tela, beep do sistema e buzzer no Arduino.
- **Orientações**: diz o que corrigir, começando pelo problema mais grave.
- **Resumo da sessão**: duração, tempo em postura adequada e inadequada (com %) e quantidade de alertas.
- **Histórico** de todas as sessões, salvo num banco local.
 
## Tecnologias
 
| Tecnologia | Uso no projeto |
|---|---|
| **Python 3.10+** | Linguagem principal |
| **OpenCV** | Captura de vídeo da webcam e desenho dos pontos |
| **MediaPipe** (Pose Landmarker) | Detecção dos pontos do corpo (orelhas, ombros, quadril) |
| **NumPy** | Cálculos com os frames |
| **PySide6** (Qt) | Interface gráfica desktop e thread de monitoramento (`QThread`) |
| **SQLAlchemy + SQLite** | Persistência das sessões e eventos de postura |
| **pyserial** | Comunicação serial com o Arduino |
| **Arduino (C++)** | Firmware do buzzer de alerta |
| **pytest** | Testes automatizados |
 
## Como funciona
 
```
Câmera ──> PoseDetector ──> PostureAnalyzer ──> PersistenceTimer ─┬─> Interface (PySide6)
(OpenCV)   (MediaPipe)      (critérios +        (decide se vira   ├─> Repository (SQLite)
                             calibração)         alerta)          └─> ArduinoAlert (buzzer)
```
 
1. A **câmera** captura cada frame.
2. O **detector** encontra os pontos do corpo com o MediaPipe.
3. O **analisador** calcula ângulos e proporções e compara com os limites e com a postura calibrada.
4. O **timer** só gera alerta se a má postura durar 5 s; 1 s de postura boa zera a contagem; o alerta repete a cada 30 s se a postura continuar ruim.
5. O resultado vai para a **interface**, para o **banco de dados** e, no alerta, para o **Arduino**.
 
Todo esse fluxo roda numa thread separada (`integration/worker.py`), então a janela não trava enquanto a câmera processa.
 
### Critérios analisados
 
| Critério | O que mede | Limite padrão | Precisa calibrar? |
|---|---|---|---|
| Cabeça inclinada | Ângulo da linha entre as orelhas | 15° | Não |
| Ombros desalinhados | Ângulo da linha entre os ombros | 8° | Não |
| Tronco inclinado | Inclinação da linha quadril → ombros | 10° | Não |
| Ombros tensos | Distância orelha–ombro em relação à largura dos ombros | queda de 0,06 | Sim |
| Perto da tela | Aumento da largura dos ombros na imagem | +10% | Sim |
 
Depois da calibração, todos os critérios passam a ser medidos em relação à postura de referência.
 
## Estrutura do projeto
 
```
ergomaker/
├── arduino/
│   └── ergomaker_buzzer/
│       └── ergomaker_buzzer.ino   # firmware do buzzer
├── models/
│   └── pose_landmarker_lite.task  # modelo de pose do MediaPipe
├── scripts/
│   ├── test_vision.py             # testa só a câmera e o detector
│   └── teste_arduino.py           # testa só o Arduino
├── src/ergomaker/
│   ├── vision/                    # câmera e detecção de pose
│   ├── core/                      # análise postural, timer de alerta, recomendações
│   ├── persistence/               # modelos e repositório (SQLite)
│   ├── integration/               # pipeline, worker (QThread), fábrica, Arduino
│   ├── interface/                 # janela principal e telas
│   └── main.py                    # ponto de entrada
├── tests/                         # testes com pytest
├── pyproject.toml
└── requirements.txt
```
 
## Instalação
 
**Requisitos:** Python 3.10 ou mais novo, Git e uma webcam.
 
```bash
git clone https://github.com/mateusaguiiiar/ergomaker.git
cd ergomaker
 
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
 
pip install -e ".[dev]"
```
 
O `pip install -e .` instala todas as dependências e cria o comando `ergomaker`.
 
## Como usar
 
Abra o aplicativo:
 
```bash
ergomaker
# ou
python -m ergomaker.main
```
 
1. Vá em **Monitoramento** e clique em **Iniciar**. A imagem da webcam aparece com os pontos do corpo.
2. Sente-se numa postura correta e clique em **Calibrar Postura**. Essa posição vira a referência.
3. Trabalhe normalmente. O estado aparece em verde (**Postura adequada**), amarelo (**Postura inadequada**) ou vermelho (**alerta**, quando a má postura dura 5 s ou mais), junto com uma orientação do que corrigir.
4. Use **Pausar/Retomar** quando precisar sair da frente do computador.
5. Clique em **Encerrar**. O **Resumo** da sessão abre sozinho.
6. Em **Histórico**, veja todas as sessões anteriores.
 
Os dados ficam em `~/.ergomaker/ergomaker.db` (no Windows, `C:\Users\<seu usuário>\.ergomaker\ergomaker.db`).
 
## Arduino (opcional)
 
O Arduino adiciona um alerta sonoro físico: um buzzer toca por 0,7 s a cada alerta. Sem Arduino, o app funciona normalmente.
 
**Montagem:** buzzer com o `+` no **pino 8** e o `−` no **GND**.
 
**Configuração:**
 
1. Abra `arduino/ergomaker_buzzer/ergomaker_buzzer.ino` na Arduino IDE.
2. Se o buzzer for **ativo** (apita só de ligar no 5V), mude `BUZZER_ATIVO` para `true`. Se for **passivo**, deixe `false`.
3. Envie o código para a placa e **feche a Arduino IDE** (o Monitor Serial prende a porta).
4. Com o Arduino no USB, abra o ErgoMaker e clique em Iniciar. A tela de monitoramento mostra **"Arduino: conectado em ..."** ou o motivo de não ter conectado.
 
A porta é detectada automaticamente. Para forçar uma porta específica:
 
```bash
# Linux
export ERGOMAKER_ARDUINO_PORT=/dev/ttyACM0
# Windows (PowerShell)
$env:ERGOMAKER_ARDUINO_PORT="COM3"
```
 
Para testar só a placa, sem o app:
 
```bash
python scripts/teste_arduino.py /dev/ttyACM0   # ou COM3 no Windows
```
 
Digite `VIBRATE` para tocar o buzzer e `STOP` para parar.
 
**Protocolo serial** (115200 baud): `VIBRATE\n` liga o buzzer por 700 ms e `STOP\n` desliga.
 
## Configuração
 
Os limites de cada critério ficam em `AnalyzerConfig` (`src/ergomaker/core/posture_analyzer.py`). Os tempos do alerta (5 s para disparar, 1 s de tolerância, 30 s para repetir) ficam em `PersistenceTimer` (`src/ergomaker/core/posture_state.py`). Os valores padrão são um ponto de partida e podem ser ajustados com testes.
 
## Testes
 
```bash
pytest
```
 
Os testes cobrem o analisador (incluindo calibração), o timer de alerta, as recomendações, o pipeline, o repositório e o Arduino (com uma porta serial simulada). Nenhum deles precisa de webcam ou de Arduino.
 
Para testar só a câmera e o detector, sem interface:
 
```bash
python scripts/test_vision.py
```
 
## Solução de problemas
 
| Problema | O que fazer |
|---|---|
| `ergomaker: comando não encontrado` | Ative o ambiente virtual (`.venv`) ou use `python -m ergomaker.main`. |
| A câmera não abre | Feche outros programas que usam a webcam (Meet, Discord, OBS). |
| Sempre "Postura inadequada" | Clique em **Calibrar Postura** sentado corretamente e de frente para a câmera. |
| "Sem leitura" | Afaste-se até os ombros aparecerem na imagem e melhore a iluminação. |
| Arduino: "sem permissão" (Linux) | `sudo usermod -aG dialout $USER`, depois saia e entre de novo na sessão. |
| Arduino: "erro ao abrir" ou porta ocupada | Feche o Monitor Serial da Arduino IDE. No Fedora, se persistir: `sudo systemctl stop ModemManager`. |
| Arduino: "nenhum Arduino encontrado" | Confira o cabo USB ou defina `ERGOMAKER_ARDUINO_PORT`. |
| O buzzer não toca, mas conecta | Confira o pino 8 e o GND e o valor de `BUZZER_ATIVO`. O buzzer só toca no alerta vermelho (5 s de má postura). |
 
## Equipe
 
| Integrante | Módulo |
|---|---|
| Mateus | Visão computacional (`vision/`) e firmware do Arduino (`arduino/`) |
| Lukas | Análise postural (`core/`) |
| César | Interface desktop (`interface/`) |
| Carlos | Persistência e integração (`persistence/`, `integration/`) |
