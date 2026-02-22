import tkinter as tk
import Quartz
from threading import Thread


class KeyboardCleaner:
    def __init__(self, root):
        self.root = root
        self.root.title("Keyboard Cleaner")
        self.root.geometry("300x150")
        self.root.attributes("-topmost", True)  # Keep window on top

        self.is_blocked = False
        self.tap = None
        self.run_loop_ref = None

        # UI Elements
        self.label = tk.Label(
            root, text="Keyboard is Active", pady=20, font=("Helvetica", 14)
        )
        self.label.pack()

        self.btn = tk.Button(
            root, text="Lock Keyboard", command=self.toggle_block, width=20, height=2
        )
        self.btn.pack()

    def _event_tap_callback(self, proxy, type, event, refcon):
        # Always return None when blocked to "swallow" the key event
        return None

    def start_tap(self):
        # Create an event tap for all keyboard events
        self.tap = Quartz.CGEventTapCreate(
            Quartz.kCGSessionEventTap,
            Quartz.kCGHeadInsertEventTap,
            Quartz.kCGEventTapOptionDefault,
            Quartz.CGEventMaskBit(Quartz.kCGEventKeyDown)
            | Quartz.CGEventMaskBit(Quartz.kCGEventKeyUp)
            | Quartz.CGEventMaskBit(
                Quartz.kCGEventFlagsChanged
            ),  # Captures Shift, Cmd, etc.
            self._event_tap_callback,
            None,
        )

        if not self.tap:
            self.label.config(text="Error: Permission Denied", fg="red")
            return

        # Add to run loop
        source = Quartz.CFMachPortCreateRunLoopSource(None, self.tap, 0)
        self.run_loop_ref = Quartz.CFRunLoopGetCurrent()
        Quartz.CFRunLoopAddSource(
            self.run_loop_ref, source, Quartz.kCFRunLoopCommonModes
        )
        Quartz.CGEventTapEnable(self.tap, True)

        # This blocks this thread, so we run it in a background thread
        Quartz.CFRunLoopRun()

    def toggle_block(self):
        if not self.is_blocked:
            # Switch to Locked State
            self.is_blocked = True
            self.btn.config(text="Unlock Keyboard", fg="red")
            self.label.config(text="Keyboard LOCKED", fg="red")

            # Start the tap in a separate thread so the GUI doesn't freeze
            self.block_thread = Thread(target=self.start_tap, daemon=True)
            self.block_thread.start()
        else:
            # Switch to Active State
            self.is_blocked = False
            if self.run_loop_ref:
                Quartz.CFRunLoopStop(self.run_loop_ref)

            self.btn.config(text="Lock Keyboard", fg="black")
            self.label.config(text="Keyboard is Active", fg="green")


if __name__ == "__main__":
    root = tk.Tk()
    app = KeyboardCleaner(root)
    root.mainloop()
