
import sys
import time

import serial

# Uso: python scripts/teste_arduino.py COM3   (Linux: /dev/ttyUSB0 ou /dev/ttyACM0)
port = sys.argv[1] if len(sys.argv) > 1 else "COM3"
arduino = serial.Serial(
    port,
    115200,
    timeout=1
)

# O Arduino reinicia ao abrir a porta serial
time.sleep(2)

print("Ergomaker conectado!")

try:

    while True:

        command = input(
            "Digite VIBRATE, STOP ou SAIR: "
        ).strip().upper()

        if command == "VIBRATE":
            arduino.write(b"VIBRATE\n")
            print("Comando enviado!")

        elif command == "STOP":
            arduino.write(b"STOP\n")
            print("Parada solicitada!")

        elif command == "SAIR":
            break

        else:
            print("Comando desconhecido.")

finally:

    arduino.close()
    print("Conexao encerrada.")
