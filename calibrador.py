import tkinter as tk
from PIL import Image, ImageTk
import pyautogui
import numpy as np
import pygetwindow as gw

# --- ESTOS SON LOS NÚMEROS QUE TIENES QUE MODIFICAR ---
# Formato: (X_inicio, Y_inicio, Ancho, Alto)
# X e Y son relativos a la esquina superior izquierda de la ventana del juego
OFFSETS = {
    # El Bote (Abajo a la izquierda)
    "POT": (160, 790, 130, 35),

    # Tus cartas (Abajo a la derecha)
    "HAND_1": (890, 670, 140, 320), 
    "HAND_2": (1040, 670, 140, 320),

    # Cartas de la mesa (Centro) - Ajusta la separación (X) entre ellas
    "COMM_1": (310, 750, 90, 85),
    "COMM_2": (420, 750, 90, 85),
    "COMM_3": (550, 750, 90, 85),
    "COMM_4": (670, 750, 90, 85),
    "COMM_5": (780, 750, 90, 85),
}

class JanoScope(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("JANO SCOPE - Calibración de Visión")
        self.geometry("800x400")
        self.configure(bg="#222")
        self.attributes("-topmost", True)
        
        try:
            self.game_window = gw.getWindowsWithTitle("Poker Night at the Inventory")[0]
        except IndexError:
            print("❌ ERROR: Abre el juego primero.")
            self.destroy()
            return

        self.panels = {}
        self.crear_interfaz()
        self.actualizar_camaras()

    def crear_interfaz(self):
        tk.Label(self, text="SI VES MADERA, AJUSTA LOS NÚMEROS EN EL CÓDIGO", fg="yellow", bg="#222").pack(pady=5)
        
        # Frame para las cartas comunitarias
        frame_comm = tk.LabelFrame(self, text="Cartas Comunitarias (Mesa)", bg="#333", fg="white")
        frame_comm.pack(pady=5, padx=5)
        
        for key in ["COMM_1", "COMM_2", "COMM_3", "COMM_4", "COMM_5"]:
            lbl = tk.Label(frame_comm, text=key, bg="black")
            lbl.pack(side="left", padx=2)
            self.panels[key] = lbl

        # Frame inferior para Bote y Mano
        frame_bot = tk.Frame(self, bg="#222")
        frame_bot.pack(pady=10)
        
        # Bote
        f_pot = tk.LabelFrame(frame_bot, text="Bote ($)", bg="#333", fg="gold")
        f_pot.pack(side="left", padx=20)
        self.panels["POT"] = tk.Label(f_pot, bg="black")
        self.panels["POT"].pack()

        # Mano
        f_hand = tk.LabelFrame(frame_bot, text="Tu Mano", bg="#333", fg="magenta")
        f_hand.pack(side="left", padx=20)
        self.panels["HAND_1"] = tk.Label(f_hand, bg="black")
        self.panels["HAND_1"].pack(side="left", padx=2)
        self.panels["HAND_2"] = tk.Label(f_hand, bg="black")
        self.panels["HAND_2"].pack(side="left", padx=2)

    def actualizar_camaras(self):
        if not self.game_window: return
        
        win_x = self.game_window.left
        win_y = self.game_window.top
        
        for key, (x, y, w, h) in OFFSETS.items():
            # Capturar región
            try:
                sc = pyautogui.screenshot(region=(win_x + x, win_y + y, w, h))
                img = ImageTk.PhotoImage(sc)
                self.panels[key].config(image=img)
                self.panels[key].image = img # Mantener referencia para evitar garbage collection
            except Exception as e:
                print(f"Error en {key}: {e}")

        self.after(100, self.actualizar_camaras)

if __name__ == "__main__":
    JanoScope().mainloop()