from ergomaker.integration.arduino import ArduinoAlert


class FakeSerial:
    def __init__(self, fail=False):
        self.sent, self.closed, self.fail = [], False, fail

    def write(self, data):
        if self.fail:
            raise OSError("desconectado")
        self.sent.append(data)

    def close(self):
        self.closed = True


def test_envia_vibrate_e_stop():
    conn = FakeSerial()
    a = ArduinoAlert(connection=conn)
    a.alert()
    a.close()
    assert conn.sent == [b"VIBRATE\n", b"STOP\n"]
    assert conn.closed and not a.connected


def test_cabo_desconectado_nao_quebra():
    a = ArduinoAlert(connection=FakeSerial(fail=True))
    a.alert()
    assert not a.connected
    a.alert()                                  # vira no-op


def test_sem_arduino_e_no_op(monkeypatch):
    monkeypatch.setattr("ergomaker.integration.arduino.find_port", lambda: None)
    a = ArduinoAlert()
    assert not a.connected
    a.alert()
    a.close()
