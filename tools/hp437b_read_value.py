
from pymeasure.instruments.hp.hp437b import HP437B
import sys, signal



def do():
    def signal_handler(signal, frame):
        print("\nprogram exiting gracefully")
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)

    instrument = HP437B("GPIB::30::INSTR")
    instrument.resolution = 0.001

    try:
        while True:
            print(instrument.power)
            input()
    except KeyboardInterrupt:
        print('interrupted!')


if __name__ == "__main__":
    do()