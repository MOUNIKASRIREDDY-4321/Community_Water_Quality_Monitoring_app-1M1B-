import tkinter as tk
from tkinter import messagebox
import pandas as pd
import matplotlib.pyplot as plt
import os
import textwrap
from PIL import Image, ImageTk

# === CSV Setup ===
csv_file = 'water_report.csv'
if not os.path.exists(csv_file):
    df = pd.DataFrame(columns=['Location', 'pH', 'Turbidity (NTU)', 'Contaminants Level (mg/L)', 'Unsafe'])
    df.to_csv(csv_file, index=False)

# === Safety Logic ===
def is_contaminated(pH, turbidity, contaminant):
    return pH < 6.5 or pH > 8.5 or turbidity > 5 or contaminant > 1.0

# === GUI Setup ===
root = tk.Tk()
root.title("Water Quality Awareness")
root.geometry("1280x720")
root.configure(bg="#dff7fc")

# === Left Frame (UI) ===
left_frame = tk.Frame(root, bg="#cce6ff")
left_frame.place(relx=0, rely=0, relwidth=0.5, relheight=1)
left_frame.pack_propagate(False)

tk.Label(left_frame, text="Water Quality Input", font=("Arial", 22, "bold"),
         bg="#cce6ff", fg="#000066").pack(pady=30)

def labeled_entry(label_text, emoji):
    tk.Label(left_frame, text=f"{emoji} {label_text}", font=("Arial", 12, "bold"), bg="#cce6ff").pack(pady=(10, 0))
    entry = tk.Entry(left_frame, font=("Arial", 12), width=30)
    entry.pack()
    return entry

entry_location = labeled_entry("Location", "📍")
entry_ph = labeled_entry("pH Level", "⚗")
entry_turbidity = labeled_entry("Turbidity", "🌫")
entry_contaminant = labeled_entry("Contaminant Level", "☠")

result_var = tk.StringVar()
result_label = tk.Label(left_frame, textvariable=result_var, font=("Arial", 14, "bold"),
                        bg="#cce6ff")
result_label.pack(pady=20)

btn_frame = tk.Frame(left_frame, bg="#cce6ff")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="💧 Check Safety", command=lambda: submit_data(),
          bg="#007bff", fg="white", font=("Arial", 12, "bold"), width=20).pack(pady=10)

tk.Button(btn_frame, text="📊 Show Graph", command=lambda: show_graph(),
          bg="#28a745", fg="white", font=("Arial", 12, "bold"), width=20).pack()

# === Right Frame (Image Side) ===
right_frame = tk.Frame(root, bg="#e6faff")
right_frame.place(relx=0.5, rely=0, relwidth=0.5, relheight=1)

try:
    image_path = "Awarness image.jpg"
    img = Image.open(image_path)
    img = img.resize((640, 720), Image.LANCZOS)
    img_tk = ImageTk.PhotoImage(img)
    image_label = tk.Label(right_frame, image=img_tk, bg="#e6faff")
    image_label.image = img_tk
    image_label.pack(expand=True, fill="both")
except FileNotFoundError:
    tk.Label(right_frame, text="⚠ Awareness Image Not Found!",
             font=("Arial", 16, "bold"), fg="red", bg="#e6faff").pack(pady=100)

# === Submit Logic ===
def submit_data():
    try:
        location = entry_location.get()
        pH = float(entry_ph.get())
        turbidity = float(entry_turbidity.get())
        contaminant = float(entry_contaminant.get())

        unsafe = is_contaminated(pH, turbidity, contaminant)

        new_data = pd.DataFrame([{
            'Location': location,
            'pH': pH,
            'Turbidity (NTU)': turbidity,
            'Contaminants Level (mg/L)': contaminant,
            'Unsafe': unsafe
        }])
        new_data.to_csv(csv_file, mode='a', header=False, index=False)

        result_text = f"🚨 {location} is UNSAFE" if unsafe else f"✅ {location} is SAFE"
        result_var.set(result_text)
        result_label.config(fg="#cc0000" if unsafe else "#006600")

        entry_location.delete(0, tk.END)
        entry_ph.delete(0, tk.END)
        entry_turbidity.delete(0, tk.END)
        entry_contaminant.delete(0, tk.END)

    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numeric values.")

# === Show Graph ===
def show_graph():
    df = pd.read_csv(csv_file)
    if df.empty:
        messagebox.showinfo("Info", "No data to display.")
        return

    # Wrap long labels
    df['Location'] = df['Location'].apply(lambda x: '\n'.join(textwrap.wrap(x, width=15)))

    colors = df['Unsafe'].map({True: 'red', False: 'green'})
    plt.figure(figsize=(10, 5))
    plt.bar(df['Location'], df['Contaminants Level (mg/L)'], color=colors)
    plt.axhline(y=1.0, color='orange', linestyle='--', label='Safe Limit')
    plt.title('Contaminants Level by Location')
    plt.xlabel('Location')
    plt.ylabel('Contaminants (mg/L)')
    plt.xticks(rotation=0, ha='center')
    plt.legend()
    plt.tight_layout()
    plt.show()

# Start
root.mainloop()
