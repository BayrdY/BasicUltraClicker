import tkinter as tk
from tkinter import ttk
import threading
import time
import ctypes
import keyboard

MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010

class UltraClickerPro:
    def __init__(self, root):
        self.root = root
        self.root.title("Ultra Clicker - Pro Edition")
        self.root.geometry("500x700")
        self.root.configure(bg="#121212")
        self.root.resizable(False, False)

        try:
            self.root.iconbitmap("icon.ico")
        except:
            pass

        self.running = False
        self.program_running = True
        self.current_hotkey = "F6"
        self.target_type = "Mouse" 
        self.mouse_btn = "Left"
        self.keyboard_key = "Space"

        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.style.configure("TFrame", background="#121212")
        self.style.configure("TLabelframe", background="#121212", bordercolor="#333333")
        self.style.configure("TLabelframe.Label", background="#121212", foreground="#00e5ff", font=("Segoe UI", 11, "bold"))
        self.style.configure("TLabel", background="#121212", foreground="#e0e0e0", font=("Segoe UI", 10))
        self.style.configure("Header.TLabel", font=("Segoe UI", 22, "bold"), foreground="#00e5ff", background="#121212")
        self.style.configure("SubHeader.TLabel", font=("Segoe UI", 10, "italic"), foreground="#888888", background="#121212")
        self.style.configure("Status.TLabel", font=("Segoe UI", 14, "bold"), background="#121212")
        
        self.style.configure("Custom.TButton", background="#1f1f1f", foreground="#00e5ff", borderwidth=1, focusthickness=3, focuscolor="none")
        self.style.map("Custom.TButton", background=[('active', '#333333')], foreground=[('active', '#ffffff')])

        self.style.configure("TEntry", fieldbackground="#1f1f1f", foreground="#ffffff", insertcolor="#ffffff", borderwidth=0)
        self.style.configure("TRadiobutton", background="#121212", foreground="#ffffff", font=("Segoe UI", 10), indicatorcolor="#121212", indicatorsize=15)
        self.style.map("TRadiobutton", indicatorcolor=[('selected', '#00e5ff')], background=[('active', '#121212')])

        main_container = ttk.Frame(root, padding=25)
        main_container.pack(fill="both", expand=True)

        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill="x", pady=(0, 25))
        ttk.Label(header_frame, text="Coded By BayrdY", style="Header.TLabel").pack(anchor="center")
        ttk.Label(header_frame, text="Elite Automation Tool", style="SubHeader.TLabel").pack(anchor="center")

        settings_frame = ttk.LabelFrame(main_container, text=" Hız ve Hedef Ayarları ", padding=20)
        settings_frame.pack(fill="x", pady=10)

        speed_frame = ttk.Frame(settings_frame)
        speed_frame.pack(fill="x", pady=(0, 15))
        
        ttk.Label(speed_frame, text="CPS (Saniye Başına İşlem):").pack(side="left")
        
        self.cps_var = tk.StringVar(value="100")
        self.cps_entry = ttk.Entry(speed_frame, textvariable=self.cps_var, width=8, font=("Consolas", 11))
        self.cps_entry.pack(side="right")

        self.cps_scale = tk.Scale(settings_frame, from_=1, to=2000, orient="horizontal", 
                                  bg="#121212", fg="#00e5ff", troughcolor="#333333", 
                                  activebackground="#00e5ff", highlightthickness=0, borderwidth=0,
                                  command=self.update_entry_from_scale)
        self.cps_scale.set(100)
        self.cps_scale.pack(fill="x", pady=(0, 15))
        self.cps_entry.bind("<KeyRelease>", self.update_scale_from_entry)

        target_frame = ttk.Frame(settings_frame)
        target_frame.pack(fill="x")

        self.mode_var = tk.StringVar(value="Mouse")
        
        mode_select_frame = ttk.Frame(target_frame)
        mode_select_frame.pack(fill="x", pady=(0, 10))

        ttk.Radiobutton(mode_select_frame, text="Mouse Tıklama", variable=self.mode_var, value="Mouse", command=self.toggle_mode_ui).pack(side="left", padx=(0, 20))
        ttk.Radiobutton(mode_select_frame, text="Klavye Tuşu Spam", variable=self.mode_var, value="Keyboard", command=self.toggle_mode_ui).pack(side="left")

        self.options_container = ttk.Frame(target_frame)
        self.options_container.pack(fill="x", pady=10)

        self.mouse_options_frame = ttk.Frame(self.options_container)
        self.mouse_btn_var = tk.StringVar(value="Left")
        ttk.Label(self.mouse_options_frame, text="Tıklama Türü:").pack(anchor="w", pady=(0,5))
        ttk.Radiobutton(self.mouse_options_frame, text="Sol Tık (Left)", variable=self.mouse_btn_var, value="Left").pack(side="left", padx=(0, 20))
        ttk.Radiobutton(self.mouse_options_frame, text="Sağ Tık (Right)", variable=self.mouse_btn_var, value="Right").pack(side="left")

        self.key_options_frame = ttk.Frame(self.options_container)
        ttk.Label(self.key_options_frame, text="Basılacak Tuş:").pack(side="left", padx=(0, 10))
        self.key_entry = ttk.Entry(self.key_options_frame, width=10, font=("Consolas", 10))
        self.key_entry.insert(0, "Space")
        self.key_entry.pack(side="left")

        hotkey_frame = ttk.LabelFrame(main_container, text=" Başlat / Durdur Kısayolu ", padding=20)
        hotkey_frame.pack(fill="x", pady=10)

        hk_inner = ttk.Frame(hotkey_frame)
        hk_inner.pack(fill="x")

        self.hotkey_display = ttk.Label(hk_inner, text=f"Tuş: {self.current_hotkey}", font=("Segoe UI", 12, "bold"), foreground="#ffffff")
        self.hotkey_display.pack(side="left", padx=10)

        self.change_hk_btn = ttk.Button(hk_inner, text="DEĞİŞTİR", style="Custom.TButton", command=self.start_hotkey_listener)
        self.change_hk_btn.pack(side="right")

        status_frame = ttk.Frame(main_container)
        status_frame.pack(fill="both", expand=True, pady=20)
        
        self.status_label = ttk.Label(status_frame, text="DURUM: BEKLİYOR", style="Status.TLabel", foreground="#ff3333")
        self.status_label.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(main_container, text="Uyarı: Sistem kaynaklarını dikkatli kullanın.", font=("Segoe UI", 8), foreground="#666666").pack(side="bottom")

        self.toggle_mode_ui()
        self.update_hotkey_hook()
        
        self.thread = threading.Thread(target=self.logic_loop)
        self.thread.daemon = True
        self.thread.start()

    def toggle_mode_ui(self):
        for widget in self.options_container.winfo_children():
            widget.pack_forget()

        mode = self.mode_var.get()
        if mode == "Mouse":
            self.mouse_options_frame.pack(fill="x")
        else:
            self.key_options_frame.pack(fill="x")

    def update_entry_from_scale(self, val):
        self.cps_var.set(val)

    def update_scale_from_entry(self, event):
        try:
            val = int(self.cps_var.get())
            if val <= 2000:
                self.cps_scale.set(val)
        except ValueError:
            pass

    def start_hotkey_listener(self):
        self.change_hk_btn.configure(text="TUŞA BASIN...")
        self.root.focus()
        threading.Thread(target=self.wait_for_key, daemon=True).start()

    def wait_for_key(self):
        try:
            event = keyboard.read_event()
            if event.event_type == keyboard.KEY_DOWN:
                new_key = event.name.upper()
                if new_key == "SPACE": new_key = "SPACE"
                self.current_hotkey = new_key
                self.root.after(0, self.finish_hotkey_update)
        except:
            self.root.after(0, self.finish_hotkey_update)

    def finish_hotkey_update(self):
        self.hotkey_display.configure(text=f"Tuş: {self.current_hotkey}")
        self.change_hk_btn.configure(text="DEĞİŞTİR")
        self.update_hotkey_hook()

    def update_hotkey_hook(self):
        try:
            keyboard.unhook_all_hotkeys()
        except:
            pass
        try:
            keyboard.add_hotkey(self.current_hotkey, self.toggle_running)
        except:
            pass

    def toggle_running(self):
        self.running = not self.running
        if self.running:
            self.status_label.configure(text="DURUM: AKTİF - ÇALIŞIYOR", foreground="#00ff00")
            self.target_type = self.mode_var.get()
            self.mouse_btn = self.mouse_btn_var.get()
            self.keyboard_key = self.key_entry.get()
        else:
            self.status_label.configure(text="DURUM: DURDURULDU", foreground="#ff3333")

    def logic_loop(self):
        while self.program_running:
            if self.running:
                try:
                    target_cps = int(self.cps_var.get())
                    if target_cps <= 0: target_cps = 1
                except:
                    target_cps = 10
                
                delay = 1.0 / target_cps
                start = time.perf_counter()

                if self.target_type == "Mouse":
                    if self.mouse_btn == "Left":
                        ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
                        ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
                    else:
                        ctypes.windll.user32.mouse_event(MOUSEEVENTF_RIGHTDOWN, 0, 0, 0, 0)
                        ctypes.windll.user32.mouse_event(MOUSEEVENTF_RIGHTUP, 0, 0, 0, 0)
                else:
                    try:
                        keyboard.press_and_release(self.keyboard_key)
                    except:
                        pass

                while time.perf_counter() - start < delay:
                    pass
            else:
                time.sleep(0.01)

if __name__ == "__main__":
    root = tk.Tk()
    app = UltraClickerPro(root)
    root.mainloop()