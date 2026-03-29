from ast import Try, TryStar
import threading
import time
import tkinter as tk
import pyautogui
import pydirectinput as pdi
import sys
import os

pdi.PAUSE = 0


conf = 0.85 #confidence in finding letter
foenemlimit = 120 #iterations before casting rod again
holdlimit = 2 #iterations before letting go of key
running = False

# gui setup
root = tk.Tk()
root.title("Deepwoken Fishing Macro v1.0")
display = tk.StringVar(value="stopped")

status_label = tk.Label(root, textvariable=display, width=40)
status_label.pack(padx=8, pady=(8, 4))


def _set_display(text: str) -> None:
    root.after(0, display.set, text)
    print(text)


def stoprun() -> None:
    global running
    running = False
    _set_display("stopped")
    start_button.config(state="normal")


def startrun_worker() -> None:
    global running, foenemlimit, holdlimit

    _set_display("starting running in 4 seconds...")
    time.sleep(4)

    running = True

    # disable start button
    root.after(0, start_button.config, {"state": "disabled"})

    _set_display("running")

    # 500x500 region centered on the target screen
    screen_w, screen_h = pyautogui.size()
    region_size = 500
    left = max(0, (screen_w - region_size) // 2)
    top = max(0, (screen_h - region_size) // 2)
    region = (left, top, region_size, region_size)

    keys = [
        (resource_path("images/d.png"), "d"),
        (resource_path("images/s.png"), "s"),
        (resource_path("images/a.png"), "a"),
    ]

    foenem = 0

    pdi.click() #cast out rod to start

    try:
        while running:
            time.sleep(0.1)
            for img_path, key in keys:
                if not running:
                    break
                try:
                    result = pyautogui.locateCenterOnScreen(img_path, confidence=conf, region=region)

                    if result:
                        x, y = result
                        _set_display(f"found letter {key} at {x},{y}")
                        pdi.keyDown(key)

                        lilfoenem = 0
                        while lilfoenem < holdlimit:
                            time.sleep(0.1)
                            try:
                                # check inside same centered region
                                pyautogui.locateCenterOnScreen(img_path, confidence=conf, region=region)
                            except:
                                lilfoenem += 1
                            _set_display(f"holding {key}")

                        pdi.keyUp(key)
                        _set_display(f"lifted {key}")

                        foenem = 0
                except:
                    _set_display("didn't find key")
                    foenem += 1

                    if foenem >= foenemlimit:
                        _set_display("casting rod out again")

                        pdi.click() #casts rod if no quicktimes were found for a while
                        _set_display("clicked")

                        foenem = 0
    finally:
        running = False
        root.after(0, start_button.config, {"state": "normal"})
        _set_display("stopped")


def start_thread() -> None: #fuck this shit what the hell is a thread
    global running
    if running:
        return
    t = threading.Thread(target=startrun_worker, daemon=True) #???? i found this online what am i doing
    t.start()


def resource_path(relative_path: str) -> str:
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

start_button = tk.Button(root, text="Start", width=25, command=start_thread)
start_button.pack(pady=4)

stop_button = tk.Button(root, text="Stop", width=25, command=stoprun)
stop_button.pack(pady=(0, 8))

root.bind("<Escape>", lambda e: stoprun()) #esc is killswitch, only if you're on the window tho lol

root.mainloop()