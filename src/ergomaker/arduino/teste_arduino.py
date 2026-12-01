
import serial
import time

# Altere COM3 para a porta do Arduino
arduino = serial.Serial(
    "COM3",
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
