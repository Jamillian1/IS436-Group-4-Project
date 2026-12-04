"""Launch the helpdesk server and graphical client from one terminal."""
import argparse
from pathlib import Path
import socket
import signal
import subprocess
import sys
import time

from protocol import port_number


def stop_process(process):
    if process is not None and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def main():
    parser = argparse.ArgumentParser(description='Start the helpdesk server and GUI.')
    parser.add_argument('port', nargs='?', default=5000, type=port_number)
    args = parser.parse_args()
    directory = Path(__file__).resolve().parent
    address = ('127.0.0.1', args.port)
    try:
        import tkinter
        window = tkinter.Tk()
        window.withdraw()
        window.destroy()
    except Exception as error:
        print(f'Cannot open Tkinter: {error}')
        print('Install Python 3.10 or newer from https://www.python.org/downloads/macos/.')
        print('You can also run the server and console client without Tkinter.')
        return 1

    try:
        with socket.socket() as probe:
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            probe.bind(address)
    except OSError as error:
        print(f'Port {args.port} is unavailable: {error}')
        print('If the server is already running, open Start Client.command instead.')
        print('Or use a different port, for example: python3 start_mac.py 5001')
        return 1

    server = client = None
    try:
        # The server inherits the terminal so a technician can type commands.
        server = subprocess.Popen([sys.executable, '-u', 'server.py', str(args.port)], cwd=directory)
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if server.poll() is not None:
                print('The server stopped during startup. See the error above.')
                return 1
            try:
                with socket.create_connection(address, timeout=0.2):
                    break
            except OSError:
                time.sleep(0.1)
        else:
            print('The server did not become ready. Check the server output.')
            return 1

        client = subprocess.Popen([sys.executable, '-u', 'clientgui.py', str(args.port)], cwd=directory)
        print('The server terminal is the live IT agent console. Type /shutdown to stop it.', flush=True)
        while server.poll() is None:
            if client.poll() not in (None, 0):
                print(f'The GUI exited with code {client.returncode}. See the error above.')
                return 1
            time.sleep(0.2)
        return server.returncode
    except KeyboardInterrupt:
        print('\nStopping the helpdesk.')
        return 0
    except OSError as error:
        print(f'Unable to start the application: {error}')
        return 1
    finally:
        # Give the GUI a moment to receive a normal server shutdown notice.
        if server is not None and server.poll() == 0 and client is not None:
            try:
                client.wait(timeout=2)
            except subprocess.TimeoutExpired:
                pass
        stop_process(client)
        if server is not None and server.poll() is None:
            try:
                server.send_signal(signal.SIGINT)
                server.wait(timeout=3)
            except (OSError, subprocess.TimeoutExpired):
                stop_process(server)


if __name__ == '__main__':
    sys.exit(main())
