"""Lecture du capteur Arduino (lignes « bpm,ir ») ou rejeu d'un CSV si le capteur est indisponible."""
import time


def parse_line(line: str):
    """Retourne (bpm, ir) ou None si la ligne est invalide."""
    try:
        bpm, ir = line.strip().split(",")
        bpm, ir = float(bpm), float(ir)
    except ValueError:
        return None
    if not (20 <= bpm <= 250) or ir < 0:
        return None
    return bpm, ir


def read_serial(port: str, baud: int, n: int = 50, timeout: float = 5.0):
    import serial  # import local : pyserial reste optionnel pour les tests
    values = []
    with serial.Serial(port, baud, timeout=1) as ser:
        start = time.time()
        while len(values) < n and time.time() - start < timeout * n:
            parsed = parse_line(ser.readline().decode(errors="ignore"))
            if parsed:
                values.append(parsed)
    return values


def replay(values, delay: float = 0.0):
    for v in values:
        if delay:
            time.sleep(delay)
        yield v
