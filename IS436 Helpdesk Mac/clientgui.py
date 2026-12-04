"""Tkinter helpdesk client using the same TCP connection as the console client."""
import argparse
import queue
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from client import Connection
from protocol import port_number, display_message


class HelpdeskWindow:
    def __init__(self, root, connection):
        self.root = root
        self.connection = connection
        self.inbox = queue.Queue()
        self.finished = False
        self.closing = False
        root.title('IT Helpdesk')
        root.geometry('860x620')
        root.minsize(600, 420)
        root.configure(background='#f3f5f8')
        style = ttk.Style(root)
        style.theme_use('clam')
        style.configure('TButton', padding=7)
        header = tk.Frame(root, background='#1b304d', padx=18, pady=14)
        header.pack(fill='x')
        tk.Label(header, text='IT Helpdesk', font=('Arial', 21, 'bold'), fg='white', bg='#1b304d').pack(anchor='w')
        tk.Label(header, text='Technical support | Chat • FAQs • Tickets', fg='#c9d7e8', bg='#1b304d').pack(anchor='w')
        self.status = tk.StringVar(value='Connecting...')
        ttk.Label(root, textvariable=self.status, padding=(14, 8)).pack(fill='x')
        toolbar = ttk.Frame(root, padding=(10, 4))
        toolbar.pack(fill='x')
        self.buttons = []
        for label, command in [('FAQ', '/faq'), ('Live agent', '/agent'), ('New ticket', '/ticket'), ('My tickets', '/mytickets'), ('Chatbot', '/bot'), ('Public room', '/room'), ('Help', '/help')]:
            button = ttk.Button(toolbar, text=label, command=lambda c=command: self.send(c))
            button.pack(side='left', padx=2)
            self.buttons.append(button)
        self.chat = ScrolledText(root, wrap='word', font=('Arial', 11), state='disabled', bg='white', relief='flat', padx=12, pady=12)
        self.chat.pack(fill='both', expand=True, padx=14, pady=10)
        self.chat.tag_configure('local', foreground='#275fa4')
        self.chat.tag_configure('remote', foreground='#202b3b')
        bottom = ttk.Frame(root, padding=(12, 8))
        bottom.pack(fill='x')
        self.entry = ttk.Entry(bottom)
        self.entry.pack(side='left', fill='x', expand=True, padx=(0, 6))
        self.entry.bind('<Return>', self.send_entry)
        self.entry.focus_set()
        self.send_button = ttk.Button(bottom, text='Send', command=self.send_entry)
        self.send_button.pack(side='left', padx=2)
        ttk.Button(bottom, text='Disconnect', command=self.close).pack(side='left', padx=2)
        self.root.protocol('WM_DELETE_WINDOW', self.close)
        threading.Thread(target=self.receive, daemon=True).start()
        self.root.after(50, self.poll)

    def append(self, text, tag='remote'):
        self.chat.configure(state='normal')
        self.chat.insert('end', text + '\n\n', tag)
        self.chat.see('end')
        self.chat.configure(state='disabled')

    def send_entry(self, event=None):
        text = self.entry.get().strip()
        if text:
            self.send(text)
            self.entry.delete(0, 'end')
        return 'break'

    def send(self, text):
        if self.finished or self.closing:
            return
        try:
            self.connection.send(text)
            self.append('You: ' + text, 'local')
        except OSError as error:
            self.append(f'Connection error: {error}')
            self.disconnected()

    def receive(self):
        # Only the main GUI thread may update Tkinter widgets.
        try:
            while True:
                message = self.connection.receive()
                if message is None:
                    break
                self.inbox.put(message)
                if message.get('kind') == 'exit':
                    break
        except (OSError, ValueError) as error:
            self.inbox.put({'sender': 'System', 'text': str(error)})
        finally:
            self.inbox.put(None)

    def poll(self):
        while True:
            try:
                message = self.inbox.get_nowait()
            except queue.Empty:
                break
            if message is None:
                self.disconnected()
                if self.closing:
                    self.root.destroy()
                    return
                break
            if message.get('chat_id'):
                self.status.set('Connected | ' + message['chat_id'])
            self.append(display_message(message))
        self.root.after(50, self.poll)

    def disconnected(self):
        if self.finished:
            return
        self.finished = True
        self.status.set('Disconnected')
        for button in self.buttons + [self.send_button, self.entry]:
            button.configure(state='disabled')
        self.connection.close()

    def close(self):
        if self.finished:
            self.root.destroy()
            return
        if self.closing:
            return
        self.closing = True
        try:
            self.connection.send('exit')
        except OSError:
            self.disconnected()
            self.root.destroy()
            return
        self.root.after(1500, self.force_close)

    def force_close(self):
        self.disconnected()
        self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description='Open the graphical helpdesk client.')
    parser.add_argument('port', type=port_number)
    parser.add_argument('--host', default='127.0.0.1')
    args = parser.parse_args()
    root = tk.Tk()
    try:
        connection = Connection(args.host, args.port)
    except OSError as error:
        root.withdraw()
        messagebox.showerror('Connection failed', str(error), parent=root)
        root.destroy()
        return
    HelpdeskWindow(root, connection)
    root.mainloop()


if __name__ == '__main__':
    main()
