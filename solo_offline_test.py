"""Standalone offline SHA-256 known-answer test GUI. No wallet or pool access."""
import hashlib
import sqlite3
import tkinter as tk
from tkinter import ttk
from pathlib import Path

VECTORS = (
    (b"", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
    (b"abc", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"),
    (b"hello", "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"),
)

def main():
    db = sqlite3.connect(Path.home() / "solo-offline-tests.sqlite3")
    db.execute("CREATE TABLE IF NOT EXISTS results (id INTEGER PRIMARY KEY, passed INTEGER NOT NULL)")
    db.commit()
    root = tk.Tk()
    root.title("Solo Offline - Test Edition")
    status = tk.StringVar()
    bar = ttk.Progressbar(root, maximum=len(VECTORS))
    bar.pack(fill="x", padx=20, pady=10)
    ttk.Label(root, textvariable=status).pack(padx=20, pady=10)
    def refresh():
        rows = db.execute("SELECT id, passed FROM results").fetchall()
        bar["value"] = len(rows)
        status.set(f"Completed: {len(rows)}/{len(VECTORS)}; PASS: {sum(r[1] for r in rows)}")
    def step():
        row = next(((i, data, expected) for i, (data, expected) in enumerate(VECTORS)
                    if db.execute("SELECT 1 FROM results WHERE id=?", (i,)).fetchone() is None), None)
        if row is None:
            refresh()
            return
        i, data, expected = row
        with db:
            db.execute("INSERT INTO results VALUES (?, ?)", (i, int(hashlib.sha256(data).hexdigest() == expected)))
        refresh()
        root.after(100, step)
    ttk.Button(root, text="Start / Resume", command=step).pack(pady=10)
    refresh()
    root.mainloop()
    db.close()

if __name__ == "__main__":
    main()
