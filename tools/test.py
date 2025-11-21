import tkinter as tk
import math
import json
import os


class RelaySchematic(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Relay Schematic")
        self.geometry("900x950")
        self.canvas = tk.Canvas(self, width=900, height=900, bg="white")
        self.canvas.pack()
        self.relay_states = {i: 0 for i in range(1, 49)}
        self.symbols = ["OPEN", "SMU1", "SMU2", "SMU3", "SMU4", "VM1", "VM2", "VS1", "VS2", "GND"]
        self.colors = ["white", "lightcoral", "lightcoral", "lightcoral", "lightcoral", "lightblue", "lightblue",
                       "lightgreen", "lightgreen", "gray"]
        self.relay_texts = {}
        self.relay_circles = {}
        self.dip_visible = True
        self.dip_type = "DIP-48"
        self.load_last_state()
        self.draw_schematic()
        self.create_buttons()

    def draw_schematic(self):
        self.canvas.delete("all")
        center_x, center_y = 450, 450
        radius = 370

        if self.dip_visible:
            socket_width = 300 if self.dip_type == "DIP-48" else 80
            socket_height = 100
            self.canvas.create_rectangle(center_x - socket_width // 2, center_y - socket_height // 2,
                                         center_x + socket_width // 2, center_y + socket_height // 2,
                                         outline="black", width=2, fill="lightgray", tags="dip")
            self.canvas.create_text(center_x, center_y, text=self.dip_type, font=("Arial", 12, "bold"), tags="dip")

        for i in range(1, 49):
            angle = (i - 1) * (360 / 48)
            x = center_x + radius * math.cos(math.radians(angle))
            y = center_y + radius * math.sin(math.radians(angle))
            circle_id = self.canvas.create_oval(x - 20, y - 20, x + 20, y + 20, outline="black",
                                                fill=self.colors[self.relay_states[i]], tags=f"relay_{i}")
            self.relay_circles[i] = circle_id
            text_x = center_x + (radius + 45) * math.cos(math.radians(angle))
            text_y = center_y + (radius + 45) * math.sin(math.radians(angle))
            self.canvas.create_text(text_x, text_y, text=str(i), font=("Arial", 12), fill="black")
            text_id = self.canvas.create_text(x, y, text=self.symbols[self.relay_states[i]], font=("Arial", 10),
                                              fill="black", tags=f"relay_text_{i}")
            self.relay_texts[i] = text_id
            self.canvas.tag_bind(f"relay_{i}", "<Button-1>", lambda event, idx=i: self.toggle_relay(idx, True))
            self.canvas.tag_bind(f"relay_{i}", "<Button-3>", lambda event, idx=i: self.toggle_relay(idx, False))
            self.canvas.tag_bind(f"relay_text_{i}", "<Button-1>", lambda event, idx=i: self.toggle_relay(idx, True))
            self.canvas.tag_bind(f"relay_text_{i}", "<Button-3>", lambda event, idx=i: self.toggle_relay(idx, False))

            if self.dip_visible:
                if i <= 24:
                    pin_x = center_x + socket_width // 2 - ((i - 1) * (socket_width / 23))
                    pin_y = center_y + socket_height // 2
                else:
                    pin_x = center_x - socket_width // 2 + ((i - 25) * (socket_width / 23))
                    pin_y = center_y - socket_height // 2
                self.canvas.create_line(pin_x, pin_y, x - 15 * math.cos(math.radians(angle)),
                                        y - 15 * math.sin(math.radians(angle)), fill="black", width=1, tags="dip")
                self.canvas.create_text(pin_x, pin_y - 10 if i > 24 else pin_y + 10, text=str(i), font=("Arial", 8),
                                        fill="black", anchor="s" if i > 24 else "n", tags="dip")

    def load_last_state(self):
        if os.path.exists("relay_state.json"):
            with open("relay_state.json", "r") as file:
                try:
                    loaded_data = json.load(file)
                    self.relay_states = {int(k): v for k, v in loaded_data.items()}
                    print("Loaded previous state!")
                except json.JSONDecodeError:
                    print("Error loading JSON file. Using default state.")
        else:
            print("No previous state found, starting fresh.")

    def save_state(self):
        with open("relay_state.json", "w") as file:
            json.dump(self.relay_states, file)
        print("State saved!")

    def toggle_relay(self, relay_num, left_right):
        if left_right:
            self.relay_states[relay_num] = (self.relay_states[relay_num] + 1) % 10
        else:
            self.relay_states[relay_num] = (self.relay_states[relay_num] - 1) % 10
        self.canvas.itemconfig(self.relay_texts[relay_num], text=self.symbols[self.relay_states[relay_num]])
        self.canvas.itemconfig(self.relay_circles[relay_num], fill=self.colors[self.relay_states[relay_num]])
        self.save_state()

    def create_buttons(self):
        button_frame = tk.Frame(self)
        button_frame.pack()

        clear_button = tk.Button(button_frame, text="Clear All", command=self.clear_all)
        clear_button.pack(side=tk.LEFT, padx=10, pady=5)

        save_button = tk.Button(button_frame, text="Save State", command=self.save_state)
        save_button.pack(side=tk.LEFT, padx=10, pady=5)

        flush_button = tk.Button(button_frame, text="Flush Data", command=self.flush_data)
        flush_button.pack(side=tk.LEFT, padx=10, pady=5)

        read_button = tk.Button(button_frame, text="Read Data", command=self.read_data)
        read_button.pack(side=tk.LEFT, padx=10, pady=5)

        toggle_dip_button = tk.Button(button_frame, text="Toggle DIP Visibility", command=self.toggle_dip)
        toggle_dip_button.pack(side=tk.LEFT, padx=10, pady=5)

        dip_selector = tk.OptionMenu(button_frame, tk.StringVar(value=self.dip_type), "DIP-48", command=self.change_dip)
        dip_selector.pack(side=tk.LEFT, padx=10, pady=5)

    def change_dip(self, dip_type):
        self.dip_type = dip_type
        self.draw_schematic()

    def clear_all(self):
        for i in range(1, 49):
            self.relay_states[i] = 0
            self.canvas.itemconfig(self.relay_texts[i], text=self.symbols[0])
            self.canvas.itemconfig(self.relay_circles[i], fill=self.colors[0])
        self.save_state()

    def flush_data(self):
        print("Flushing data...")
        print(self.relay_states)

    def read_data(self):
        print("Reading data...")
        for i in range(1, 49):
            self.canvas.itemconfig(self.relay_texts[i], text=self.symbols[self.relay_states[i]])
            self.canvas.itemconfig(self.relay_circles[i], fill=self.colors[self.relay_states[i]])

    def toggle_dip(self):
        self.dip_visible = not self.dip_visible
        self.draw_schematic()


if __name__ == "__main__":
    app = RelaySchematic()
    app.mainloop()