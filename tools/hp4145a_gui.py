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

        # Initialize relay states
        self.relay_states = {i: 0 for i in range(1, 49)}
        self.configurations = []
        self.symbols = ["OPEN", "SMU1", "SMU2", "SMU3", "SMU4", "VM1", "VM2", "VS1", "VS2", "GND"]
        self.colors = ["white", "lightcoral", "lightcoral", "lightcoral", "lightcoral", "lightblue", "lightblue",
                       "lightgreen", "lightgreen", "gray"]
        self.relay_texts = {}
        self.relay_circles = {}
        self.dip_visible = True
        self.dip_type = "DIP-48"
        self.load_last_state()  # Load the last state (if any)
        self.draw_schematic()  # Draw the schematic
        self.create_buttons()  # Create buttons for the UI

        # Add a listbox to show configurations
        self.create_configuration_ui()

    def draw_schematic(self):
        self.canvas.delete("all")  # Clear the canvas
        center_x, center_y = 450, 450
        radius = 370

        if self.dip_visible:
            socket_width = 300 if self.dip_type == "DIP-48" else 80
            socket_height = 100
            self.canvas.create_rectangle(center_x - socket_width // 2, center_y - socket_height // 2,
                                         center_x + socket_width // 2, center_y + socket_height // 2,
                                         outline="black", width=2, fill="lightgray", tags="dip")
            self.canvas.create_text(center_x, center_y, text=self.dip_type, font=("Arial", 12, "bold"), tags="dip")

        # Ensure that relay_states is correctly initialized
        for i in range(1, 49):
            if i not in self.relay_states:
                self.relay_states[i] = 0  # Default state if not present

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

    def load_last_state(self):
        if os.path.exists("relay_state.json"):
            with open("relay_state.json", "r") as file:
                try:
                    loaded_data = json.load(file)
                    self.relay_states = {int(k): v for k, v in loaded_data.get("states", {}).items()}
                    self.configurations = loaded_data.get("configurations", [])
                    print("Loaded previous state!")
                except json.JSONDecodeError:
                    print("Error loading JSON file. Using default state.")
        else:
            print("No previous state found, starting fresh.")

    def save_state(self):
        with open("relay_state.json", "w") as file:
            json.dump({"states": self.relay_states, "configurations": self.configurations}, file)
        print("State saved!")

    def save_configuration(self):
        self.configurations.append(self.relay_states.copy())
        self.update_configuration_listbox()  # Update the listbox with the new configuration
        self.save_state()  # Save the current state
        print("Configuration saved!")

    def load_configuration(self, index):
        if 0 <= index < len(self.configurations):
            self.relay_states = self.configurations[index].copy()
            self.draw_schematic()  # Redraw the schematic with the updated state
            self.update_configuration_listbox()  # Refresh the listbox
            print(f"Loaded configuration {index}.")
        else:
            print("Invalid index.")

    def move_configuration(self, old_index, new_index):
        if 0 <= old_index < len(self.configurations) and 0 <= new_index < len(self.configurations):
            self.configurations.insert(new_index, self.configurations.pop(old_index))
            self.update_configuration_listbox()  # Update the listbox with new order
            self.save_state()  # Save the new state
            print(f"Moved configuration from {old_index} to {new_index}.")

    def toggle_relay(self, relay_num, left_right):
        if left_right:  # Left click: cycle forward
            self.relay_states[relay_num] = (self.relay_states[relay_num] + 1) % 10
        else:  # Right click: cycle backward
            self.relay_states[relay_num] = (self.relay_states[relay_num] - 1) % 10
        self.canvas.itemconfig(self.relay_texts[relay_num], text=self.symbols[self.relay_states[relay_num]])
        self.canvas.itemconfig(self.relay_circles[relay_num], fill=self.colors[self.relay_states[relay_num]])
        self.save_state()

    def create_buttons(self):
        button_frame = tk.Frame(self)
        button_frame.pack()

        save_config_button = tk.Button(button_frame, text="Save Config", command=self.save_configuration)
        save_config_button.pack(side=tk.LEFT, padx=10, pady=5)

        clear_button = tk.Button(button_frame, text="Clear All", command=self.clear_all)
        clear_button.pack(side=tk.LEFT, padx=10, pady=5)

    def create_configuration_ui(self):
        # Create a frame for configuration management
        config_frame = tk.Frame(self)
        config_frame.pack(pady=10)

        # Listbox to display configurations
        self.config_listbox = tk.Listbox(config_frame, height=10, width=40)
        self.config_listbox.pack(side=tk.LEFT, padx=10)

        # Scrollbar for the listbox
        scrollbar = tk.Scrollbar(config_frame, orient=tk.VERTICAL, command=self.config_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.config_listbox.config(yscrollcommand=scrollbar.set)

        # Update listbox with configurations
        self.update_configuration_listbox()

        # Buttons to manage configurations
        load_button = tk.Button(config_frame, text="Load Config", command=self.load_selected_configuration)
        load_button.pack(side=tk.LEFT, padx=5, pady=5)

        delete_button = tk.Button(config_frame, text="Delete Config", command=self.delete_selected_configuration)
        delete_button.pack(side=tk.LEFT, padx=5, pady=5)

    def update_configuration_listbox(self):
        self.config_listbox.delete(0, tk.END)  # Clear existing listbox items
        for i, config in enumerate(self.configurations):
            self.config_listbox.insert(tk.END, f"Config {i + 1}")  # Display configuration index

    def load_selected_configuration(self):
        selected_index = self.config_listbox.curselection()
        if selected_index:
            index = selected_index[0]
            self.load_configuration(index)

    def delete_selected_configuration(self):
        selected_index = self.config_listbox.curselection()
        if selected_index:
            index = selected_index[0]
            del self.configurations[index]
            self.update_configuration_listbox()  # Refresh listbox after deletion
            self.save_state()  # Save state after deletion
            print(f"Configuration {index + 1} deleted.")

    def clear_all(self):
        self.relay_states = {i: 0 for i in range(1, 49)}
        self.draw_schematic()  # Redraw schematic after clearing
        print("Cleared all relays.")

    def read_data(self):
        for i in range(1, 49):
            self.canvas.itemconfig(self.relay_texts[i], text=self.symbols[self.relay_states[i]])
            self.canvas.itemconfig(self.relay_circles[i], fill=self.colors[self.relay_states[i]])


if __name__ == "__main__":
    app = RelaySchematic()
    app.mainloop()
