from ast import Try, TryStar
import threading
import time
import tkinter as tk
import pyautogui

conf = 0.7 #confidence in finding letter
foenemlimit = 30 #iterations before casting rod again or looking for popup
holdlimit = 5 #iterations before letting go of key
running = False

# gui setup
root = tk.Tk()
root.title("Deepwoken Fishing Macro v0.7")
display = tk.StringVar(value="stopped")

status_label = tk.Label(root, textvariable=display, width=40)
status_label.pack(padx=8, pady=(8, 4))


def _set_display(text: str) -> None:
    # helper to call from worker threads safely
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

    keys = [("images/d.png", "d"), ("images/s.png", "s"), ("images/a.png", "a")]

    foenem = 0
    try:
        while running:
            time.sleep(0.1)
            for img_path, key in keys:
                if not running:
                    break
                try:
                    result = pyautogui.locateCenterOnScreen(img_path, confidence=conf)

                    if result:
                        x, y = result
                        _set_display(f"found letter {key} at {x},{y}")
                        pyautogui.keyDown(key)

                        lilfoenem = 0
                        while lilfoenem < holdlimit:
                            try:
                                pyautogui.locateCenterOnScreen(img_path, confidence=conf)
                            except: # if letter not on screen
                                lilfoenem += 1
                            _set_display(f"holding {key}")

                        pyautogui.keyUp(key)
                        _set_display(f"lifted {key}")

                        foenem = 0
                except:
                    _set_display("didn't find key")
                    foenem += 1

                    if foenem >= foenemlimit:
                        try:
                            result = pyautogui.locateCenterOnScreen("images/collectall.png", confidence=conf)
                            if result:
                                _set_display(f"found collectall, moving mouse cursor...")
                                x, y = result
                                pyautogui.moveTo(x,y, 0.25)

                                pyautogui.leftClick() #casts rod if no quicktimes were found for a while
                                _set_display("clicked")

                                pyautogui.move(0,100) # moves up a lil
                        except:
                            _set_display("could not find collect all button, just clicking instead")

                            pyautogui.leftClick() #casts rod if no quicktimes were found for a while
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


start_button = tk.Button(root, text="Start", width=25, command=start_thread)
start_button.pack(pady=4)

stop_button = tk.Button(root, text="Stop", width=25, command=stoprun)
stop_button.pack(pady=(0, 8))

root.bind("<Escape>", lambda e: stoprun()) #esc is killswitch, only if you're on the window tho lol

root.mainloop()