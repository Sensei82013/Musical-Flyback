import serial
import datetime
import sys

PORT = "COM5"
BAUD_RATE = 115200
LOG_FILE = "com5_log.txt"


def main():
    print(f"Opening {PORT} at {BAUD_RATE} baud...")
    try:
        ser = serial.Serial(PORT, BAUD_RATE, timeout=1)
    except serial.SerialException as e:
        print(f"Failed to open {PORT}: {e}")
        sys.exit(1)

    print(f"Logging to {LOG_FILE}. Press Ctrl+C to stop.")
    with open(LOG_FILE, "a", encoding="utf-8") as log:
        while True:
            try:
                line = ser.readline()
                if line:
                    timestamp = datetime.datetime.now().isoformat(timespec="milliseconds")
                    decoded = line.decode("utf-8", errors="replace").rstrip()
                    entry = f"[{timestamp}] {decoded}"
                    print(entry)
                    log.write(entry + "\n")
                    log.flush()
            except KeyboardInterrupt:
                print("\nStopped.")
                break
            except serial.SerialException as e:
                print(f"Serial error: {e}")
                break

    ser.close()


if __name__ == "__main__":
    main()
