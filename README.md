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

## Testes

```bash
pytest
```

Para testar só a câmera e o detector, sem interface: `python scripts/test_vision.py`.

## Como funciona

```
Câmera -> PoseDetector (MediaPipe) -> PostureAnalyzer -> PersistenceTimer (alerta) -> Repository (SQLite)
                                                                                   \-> Interface (PySide6)
```

O pipeline roda numa `QThread` (`integration/worker.py`) e manda resultados e frames para a interface por sinais.

## Estrutura

| Pasta | Módulo | Responsável |
|---|---|---|
| `src/ergomaker/vision` | Câmera e detecção de pose | Poção |
| `src/ergomaker/core` | Análise postural, alertas e recomendações | Lukas |
| `src/ergomaker/interface` | Telas (início, monitoramento, histórico, resumo) | César |
| `src/ergomaker/persistence`, `src/ergomaker/integration` | Banco, pipeline e integração | Cadu |

O modelo de pose está em `models/pose_landmarker_lite.task`.
