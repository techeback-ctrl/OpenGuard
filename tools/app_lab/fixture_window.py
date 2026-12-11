"""A disposable, visible application that accepts a cooperative close request.

This program has no privileged actions, hooks, real user data or network.
"""
import queue
import sys
import threading


def main():
    import tkinter as tk

    root = tk.Tk()
    root.title("OpenGuard Kids - disposable application Lab")
    root.geometry("350x180")
    tk.Label(root,text="Authorized Lab application\nNo real user data").pack(pady=30)
    messages = queue.Queue()

    def read():
        messages.put(sys.stdin.readline())

    def poll():
        try:
            message = messages.get_nowait()
        except queue.Empty:
            root.after(20,poll)
            return
        if message in ("close\n",""):
            root.destroy()
        else:
            raise ValueError("invalid fixture message")

    root.update()
    threading.Thread(target=read,daemon=True).start()
    root.after(20,poll)
    print("ready",flush=True)
    root.mainloop()


if __name__=="__main__":
    main()
