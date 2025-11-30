import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from core.serializer import PermissionSerializer
from core.deserializer import PermissionDeserializer


class PermissionManagerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Permission Backup Tool")
        self.root.geometry("600x400")

        self.serializer = PermissionSerializer()
        self.deserializer = PermissionDeserializer()

        self.setup_ui()

    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Title
        title_label = ttk.Label(main_frame, text="Permission Backup Tool",
                                font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # Serialize section
        serialize_frame = ttk.LabelFrame(main_frame, text="Serialize", padding="10")
        serialize_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(serialize_frame, text="Input:").grid(row=0, column=0, sticky=tk.W)
        self.serialize_input = ttk.Entry(serialize_frame, width=50)
        self.serialize_input.grid(row=0, column=1, padx=(5, 5))
        ttk.Button(serialize_frame, text="Browse",
                   command=self.browse_serialize_input).grid(row=0, column=2)

        ttk.Label(serialize_frame, text="Output:").grid(row=1, column=0, sticky=tk.W)
        self.serialize_output = ttk.Entry(serialize_frame, width=50)
        self.serialize_output.grid(row=1, column=1, padx=(5, 5), pady=(5, 0))
        ttk.Button(serialize_frame, text="Browse",
                   command=self.browse_serialize_output).grid(row=1, column=2, pady=(5, 0))

        ttk.Button(serialize_frame, text="Serialize",
                   command=self.serialize).grid(row=2, column=1, pady=(10, 0))

        # Deserialize section
        deserialize_frame = ttk.LabelFrame(main_frame, text="Deserialize", padding="10")
        deserialize_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))

        ttk.Label(deserialize_frame, text="Input:").grid(row=0, column=0, sticky=tk.W)
        self.deserialize_input = ttk.Entry(deserialize_frame, width=50)
        self.deserialize_input.grid(row=0, column=1, padx=(5, 5))
        ttk.Button(deserialize_frame, text="Browse",
                   command=self.browse_deserialize_input).grid(row=0, column=2)

        ttk.Label(deserialize_frame, text="Output:").grid(row=1, column=0, sticky=tk.W)
        self.deserialize_output = ttk.Entry(deserialize_frame, width=50)
        self.deserialize_output.grid(row=1, column=1, padx=(5, 5), pady=(5, 0))
        ttk.Button(deserialize_frame, text="Browse",
                   command=self.browse_deserialize_output).grid(row=1, column=2, pady=(5, 0))

        ttk.Button(deserialize_frame, text="Deserialize",
                   command=self.deserialize).grid(row=2, column=1, pady=(10, 0))

        # Status
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_label = ttk.Label(main_frame, textvariable=self.status_var,
                                 foreground="blue")
        status_label.grid(row=3, column=0, columnspan=3, pady=(20, 0))

    def browse_serialize_input(self):
        path = filedialog.askopenfilename()
        if path:
            self.serialize_input.delete(0, tk.END)
            self.serialize_input.insert(0, path)

            # Auto-generate output name
            output_path = path + '.permissions.json'
            self.serialize_output.delete(0, tk.END)
            self.serialize_output.insert(0, output_path)

    def browse_serialize_output(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if path:
            self.serialize_output.delete(0, tk.END)
            self.serialize_output.insert(0, path)

    def browse_deserialize_input(self):
        path = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if path:
            self.deserialize_input.delete(0, tk.END)
            self.deserialize_input.insert(0, path)

    def browse_deserialize_output(self):
        path = filedialog.asksaveasfilename()
        if path:
            self.deserialize_output.delete(0, tk.END)
            self.deserialize_output.insert(0, path)

    def serialize(self):
        try:
            input_path = self.serialize_input.get()
            output_path = self.serialize_output.get()

            if not input_path or not output_path:
                messagebox.showerror("Error", "Please specify input and output paths")
                return

            self.serializer.serialize(input_path, output_path)
            self.status_var.set("Serialization completed successfully!")
            messagebox.showinfo("Success", "File/directory serialized successfully!")

        except Exception as e:
            self.status_var.set(f"Serialization error: {str(e)}")
            messagebox.showerror("Error", f"Serialization failed: {str(e)}")

    def deserialize(self):
        try:
            input_path = self.deserialize_input.get()
            output_path = self.deserialize_output.get()

            if not input_path or not output_path:
                messagebox.showerror("Error", "Please specify input and output paths")
                return

            self.deserializer.deserialize(input_path, output_path)
            self.status_var.set("Deserialization completed successfully!")
            messagebox.showinfo("Success", "File/directory deserialized successfully!")

        except Exception as e:
            self.status_var.set(f"Deserialization error: {str(e)}")
            messagebox.showerror("Error", f"Deserialization failed: {str(e)}")


def run_gui():
    root = tk.Tk()
    app = PermissionManagerGUI(root)
    root.mainloop()