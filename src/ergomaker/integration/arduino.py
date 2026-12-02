"""Alerta físico (buzzer) no Arduino pela porta serial.

Protocolo (ver arduino/ergomaker_buzzer/ergomaker_buzzer.ino):
    "VIBRATE\\n" liga o buzzer por ~700 ms
    "STOP\\n"    desliga

A porta pode ser forçada com a variável de ambiente ERGOMAKER_ARDUINO_PORT
(ex.: COM3 ou /dev/ttyUSB0). Sem ela, procura um Arduino conectado.
Se não houver pyserial ou Arduino, vira um no-op e o app segue normal.
"""
import os

try:
    import serial
    from serial.tools import list_ports
except ImportError:  # pyserial não instalado
    serial = None
    list_ports = None

BAUD_RATE = 115200
# Arduino oficial, Arduino.org, CH340, FTDI, CP210x
KNOWN_VIDS = {0x2341, 0x2A03, 0x1A86, 0x0403, 0x10C4}


def find_port() -> str | None:
    env = os.environ.get("ERGOMAKER_ARDUINO_PORT")
    if env:
        return env
    if list_ports is None:
        return None
    for port in list_ports.comports():
        if port.vid in KNOWN_VIDS or "arduino" in (port.description or "").lower():
            return port.device
    return None


class ArduinoAlert:
    def __init__(self, port: str | None = None, connection=None):
        self._conn = connection
        if self._conn is None and serial is not None:
            port = port or find_port()
            if port:
                try:
                    self._conn = serial.Serial(port, BAUD_RATE, timeout=1)
                except Exception:
                    self._conn = None   # porta ocupada / sem permissão

    @property
    def connected(self) -> bool:
        return self._conn is not None

    def _send(self, command: str):
        if self._conn is None:
            return
        try:
            self._conn.write(f"{command}\n".encode())
        except Exception:
            self.close()                # cabo desconectado: desliga o alerta físico

    def alert(self):
        self._send("VIBRATE")

    def close(self):
        if self._conn is not None:
            try:
                self._conn.write(b"STOP\n")
                self._conn.close()
            except Exception:
                pass
            self._conn = None
