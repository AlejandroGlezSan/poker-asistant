import cv2
import numpy as np
import pyautogui
import tkinter as tk
from PIL import Image, ImageTk
import pygetwindow as gw
import json
import os

# --- CONFIGURACIÓN DE COORDENADAS ---
OFFSETS = {
    "POT": (160, 790, 130, 35),
    "HAND_1": (890, 670, 140, 320), 
    "HAND_2": (1040, 670, 140, 320),
    "COMMUNITY_1": (310, 750, 90, 85),
    "COMMUNITY_2": (420, 750, 90, 85),
    "COMMUNITY_3": (550, 750, 90, 85),
    "COMMUNITY_4": (670, 750, 90, 85),
    "COMMUNITY_5": (780, 750, 90, 85),
}

DB_FILE = "jano_memory.json"

class JanoBrain:
    def __init__(self):
        self.memory = self.cargar_memoria()

    def cargar_memoria(self):
        if os.path.exists(DB_FILE):
            try:
                with open(DB_FILE, "r") as f:
                    return json.load(f)
            except: return {}
        return {}

    def guardar_memoria(self):
        with open(DB_FILE, "w") as f:
            json.dump(self.memory, f, indent=4)

    def calcular_hash(self, img_np):
        resized = cv2.resize(img_np, (16, 16))
        gray = cv2.cvtColor(resized, cv2.COLOR_RGB2GRAY)
        avg = gray.mean()
        return "".join(['1' if p > avg else '0' for p in gray.flatten()])

    def identificar_carta(self, img_np):
        if img_np is None: return "??", None
        h = self.calcular_hash(img_np)
        return self.memory.get(h, "UNKNOWN"), h

class JanoHUD(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Jano Omniscience - Feedback Visual")
        self.geometry("1100x650")
        self.configure(bg="#121212")
        
        self.brain = JanoBrain()
        self.win = self.conectar_juego()
        self.slots = {} 
        self.current_hashes = {} 
        
        self.crear_interfaz()
        self.actualizar_vision()

    def conectar_juego(self):
        try:
            return gw.getWindowsWithTitle("Poker Night at the Inventory")[0]
        except:
            return None

    def crear_interfaz(self):
        # --- SECCIÓN COMUNIDAD ---
        frame_comm = tk.LabelFrame(self, text=" MESA (COMMUNITY) ", bg="#121212", fg="cyan", font=("Arial", 10, "bold"), padx=10, pady=10)
        frame_comm.pack(pady=15)

        for i in range(1, 6):
            self._crear_slot(frame_comm, f"COMMUNITY_{i}")

        # --- SECCIÓN MANO ---
        frame_hand = tk.LabelFrame(self, text=" MI MANO ", bg="#121212", fg="magenta", font=("Arial", 10, "bold"), padx=10, pady=10)
        frame_hand.pack(pady=15)

        for i in range(1, 3):
            self._crear_slot(frame_hand, f"HAND_{i}")

        # Leyenda de colores
        leyenda = tk.Frame(self, bg="#121212")
        leyenda.pack(side="bottom", fill="x", pady=10)
        tk.Label(leyenda, text="🔴 Desconocida", fg="red", bg="#121212").pack(side="left", padx=20)
        tk.Label(leyenda, text="🟢 Detectada", fg="green", bg="#121212").pack(side="left", padx=20)
        tk.Label(leyenda, text="⚪ Vacío", fg="gray", bg="#121212").pack(side="left", padx=20)

    def _crear_slot(self, parent, clave):
        container = tk.Frame(parent, bg="#333", bd=3, relief="flat")
        container.pack(side="left", padx=8, pady=5)
        
        lbl_status = tk.Label(container, text="VACÍO", font=("Arial", 8, "bold"), bg="#333", fg="white")
        lbl_status.pack(fill="x")

        lbl_img = tk.Label(container, bg="black", width=80, height=100)
        lbl_img.pack(pady=2)
        
        btn_refresh = tk.Button(container, text="🔄 Refrescar", font=("Arial", 7), 
                                command=lambda: self.refrescar_una_carta(clave),
                                bg="#444", fg="white", relief="flat")
        btn_refresh.pack(fill="x")
        
        ent = tk.Entry(container, width=10, justify="center", font=("Arial", 11, "bold"), bg="#222", fg="white")
        ent.pack(pady=5)
        ent.bind("<Return>", lambda e, k=clave: self.entrenar_carta(k))
        
        self.slots[clave] = {
            "img": lbl_img, 
            "entry": ent, 
            "container": container, 
            "status": lbl_status
        }

    def actualizar_slot_visual(self, clave, nombre, img):
        slot = self.slots[clave]
        
        # Actualizar Imagen
        img_tk = ImageTk.PhotoImage(img.resize((80, 100)))
        slot["img"].config(image=img_tk)
        slot["img"].image = img_tk

        if nombre == "UNKNOWN":
            slot["container"].config(bg="#661111") # Rojo: No la conozco
            slot["status"].config(text="¿QUÉ ES?", bg="#661111")
        else:
            slot["container"].config(bg="#114411") # Verde: La conozco
            slot["status"].config(text=f"OK: {nombre}", bg="#114411")
            # Autocompletar si está vacío
            if not slot["entry"].get():
                slot["entry"].insert(0, nombre)

    def entrenar_carta(self, clave):
        nombre = self.slots[clave]["entry"].get().upper().strip()
        hash_actual = self.current_hashes.get(clave)
        
        if nombre and hash_actual:
            self.brain.memory[hash_actual] = nombre
            self.brain.guardar_memoria()
            # Flash Azul de guardado
            self.slots[clave]["container"].config(bg="#112266")
            self.slots[clave]["status"].config(text="¡GUARDADO!", bg="#112266")
            print(f"💾 {clave} aprendida como {nombre}")

    def refrescar_una_carta(self, clave):
        img = self.capturar_region(clave)
        if img:
            img_np = np.array(img)
            nombre, h = self.brain.identificar_carta(img_np)
            self.current_hashes[clave] = h
            self.actualizar_slot_visual(clave, nombre, img)

    def capturar_region(self, clave):
        if not self.win: 
            self.win = self.conectar_juego()
            return None
        try:
            x, y, w, h = OFFSETS[clave]
            return pyautogui.screenshot(region=(self.win.left + x, self.win.top + y, w, h))
        except: return None

    def actualizar_vision(self):
        try:
            for clave in self.slots.keys():
                # No actualizamos si el usuario está escribiendo en ese cuadro
                if self.focus_get() != self.slots[clave]["entry"]:
                    img = self.capturar_region(clave)
                    if img:
                        img_np = np.array(img)
                        # Umbral de brillo para detectar si hay carta o solo tapete
                        if np.mean(img_np) > 50:
                            nombre, h = self.brain.identificar_carta(img_np)
                            self.current_hashes[clave] = h
                            self.actualizar_slot_visual(clave, nombre, img)
                        else:
                            self.slots[clave]["container"].config(bg="#333")
                            self.slots[clave]["status"].config(text="VACÍO", bg="#333")
                            self.slots[clave]["img"].config(image="")
                            self.slots[clave]["entry"].delete(0, tk.END)
        except: pass
        self.after(1000, self.actualizar_vision)

if __name__ == "__main__":
    app = JanoHUD()
    app.mainloop()