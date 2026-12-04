"""Shared network message format and command-line port validation."""
import argparse
import json

MAX_LINE = 65536


def port_number(value):
    try:
        port = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError('Port must be an integer.') from None
    if not 1025 <= port <= 65535:
        raise argparse.ArgumentTypeError('Port must be between 1025 and 65535.')
    return port


def encode_message(message):
    return (json.dumps(message, ensure_ascii=False) + '\n').encode('utf-8')


def read_message(reader):
    # TCP is a stream, so each JSON message ends with a newline.
    line = reader.readline(MAX_LINE + 1)
    if not line:
        return None
    if len(line) > MAX_LINE or not line.endswith(b'\n'):
        raise ValueError('Message is too long or incomplete.')
    message = json.loads(line)
    if not isinstance(message, dict):
        raise ValueError('Invalid message format.')
    return message


def display_message(message):
    return f"[{message.get('time', '')}] {message.get('sender', 'Helpdesk')}: {message.get('text', '')}"
