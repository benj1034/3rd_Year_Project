import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
import subprocess
import os

# Set the path to Hashcat executable
HASHCAT_PATH = "C:\\Program Files\\hashcat-6.2.6\\hashcat.exe"  # Updated path

# Dictionary mapping hash modes to descriptions
HASH_MODES = {
    "0": "MD5",
    "100": "SHA1",
    "500": "MD5 Crypt",
    "1000": "NTLM",
    "1800": "SHA512 Crypt",
    "2100": "Domain Cached Credentials",
    "2200": "WPA/WPA2",
    "3200": "bcrypt",
    "4700": "SHA256 Crypt",
    "5600": "NetNTLMv2",
    "10000": "Django (PBKDF2-SHA256)",
    "13100": "Kerberos 5 TGS-REP etype 23",
    "16100": "Ethereum Wallet"
}

def browse_file(entry):
    """Opens a file dialog to select a file and inserts the selected path into the given entry field."""
    filename = filedialog.askopenfilename()
    if filename:
        entry.delete(0, tk.END)  # Clear current entry
        entry.insert(0, filename)  # Insert new file path

def run_hashcat():
    """Executes Hashcat with user-selected parameters."""
    hash_file = hash_entry.get()
    wordlist_file = wordlist_entry.get()
    attack_mode = attack_var.get()
    hash_mode = hash_mode_var.get().split(" - ")[0]  # Extract mode number
    charset = charset_entry.get()
    output_file = output_entry.get()
    
    if not hash_file:
        messagebox.showerror("Error", "Please select a hash file.")
        return
    
    if not os.path.exists(HASHCAT_PATH):
        messagebox.showerror("Error", "Hashcat executable not found. Please check the path.")
        return
    
    command = [HASHCAT_PATH, "-m", hash_mode, "-a", attack_mode, hash_file]
    
    if attack_mode in ["3", "6", "7"] and charset:
        command += [charset]
    elif wordlist_file:
        command += [wordlist_file]
    
    if output_file:
        command += ["-o", output_file]
    
    try:
        subprocess.run(command, check=True, cwd="C:\\Program Files\\hashcat-6.2.6")  # Run Hashcat in its directory
        messagebox.showinfo("Success", "Hashcat execution completed!")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Error", f"Hashcat failed: {e}")

def open_file():
    """Open a file and load the selected file path into the hash entry."""
    browse_file(hash_entry)

def show_about():
    """Display the about dialog."""
    messagebox.showinfo("About", "Hashcat GUI\nVersion 1.0\nA simple GUI to run Hashcat with ease.")

root = tk.Tk()
root.title("Hashcat GUI")
root.geometry("700x600")
root.configure(bg="#2E2E2E")

# Styling for a more professional appearance
style = ttk.Style()
style.configure("TLabel", background="#2E2E2E", foreground="white", font=("Arial", 12))
style.configure("TButton", font=("Arial", 12), background="#4A4A4A", foreground="white", borderwidth=1, relief="solid")
style.map("TButton", background=[("active", "#5C5C5C")])  # Button hover effect
style.configure("TEntry", font=("Arial", 12), padding=5)
style.configure("TCombobox", font=("Arial", 12), padding=5)

# Menu system
menu_bar = tk.Menu(root)

# File menu
file_menu = tk.Menu(menu_bar, tearoff=0)
file_menu.add_command(label="Open Hash File", command=open_file)
file_menu.add_separator()
file_menu.add_command(label="Exit", command=root.quit)
menu_bar.add_cascade(label="File", menu=file_menu)

# Help menu
help_menu = tk.Menu(menu_bar, tearoff=0)
help_menu.add_command(label="About", command=show_about)
menu_bar.add_cascade(label="Help", menu=help_menu)

root.config(menu=menu_bar)

frame = ttk.Frame(root, padding=20, style="TFrame")
frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

# Hash File Selection
hash_label = ttk.Label(frame, text="Hash File:")
hash_label.grid(row=0, column=0, pady=10, sticky="w")
hash_entry = ttk.Entry(frame, width=60, font=("Arial", 12))
hash_entry.grid(row=0, column=1, pady=10)
hash_button = ttk.Button(frame, text="Browse", command=lambda: browse_file(hash_entry))
hash_button.grid(row=0, column=2, padx=10)

# Wordlist File Selection
wordlist_label = ttk.Label(frame, text="Wordlist File (Optional):")
wordlist_label.grid(row=1, column=0, pady=10, sticky="w")
wordlist_entry = ttk.Entry(frame, width=60, font=("Arial", 12))
wordlist_entry.grid(row=1, column=1, pady=10)
wordlist_button = ttk.Button(frame, text="Browse", command=lambda: browse_file(wordlist_entry))
wordlist_button.grid(row=1, column=2, padx=10)

# Hash Mode Selection
hash_mode_label = ttk.Label(frame, text="Hash Mode:")
hash_mode_label.grid(row=2, column=0, pady=10, sticky="w")
hash_mode_var = tk.StringVar(value="0 - MD5")
hash_mode_menu = ttk.Combobox(frame, textvariable=hash_mode_var, values=[f"{key} - {value}" for key, value in HASH_MODES.items()], state="readonly", width=58)
hash_mode_menu.grid(row=2, column=1, pady=10)

# Attack Mode Selection
attack_label = ttk.Label(frame, text="Attack Mode:")
attack_label.grid(row=3, column=0, pady=10, sticky="w")
attack_var = tk.StringVar(value="0")  # Default to mode 0 (Straight mode)
attack_menu = ttk.Combobox(frame, textvariable=attack_var, values=["0 - Straight", "1 - Combination", "3 - Brute-force", "6 - Hybrid Wordlist + Mask", "7 - Hybrid Mask + Wordlist"], state="readonly", width=58)
attack_menu.grid(row=3, column=1, pady=10)

# Charset Entry (For Brute-force Attacks)
charset_label = ttk.Label(frame, text="Charset (For Brute-force Mode):")
charset_label.grid(row=4, column=0, pady=10, sticky="w")
charset_entry = ttk.Entry(frame, width=60, font=("Arial", 12))
charset_entry.grid(row=4, column=1, pady=10)

# Optional Output File Entry
output_label = ttk.Label(frame, text="Output File (Optional):")
output_label.grid(row=5, column=0, pady=10, sticky="w")
output_entry = ttk.Entry(frame, width=60, font=("Arial", 12))
output_entry.grid(row=5, column=1, pady=10)

# Execute Hashcat Button
run_button = ttk.Button(frame, text="Run Hashcat", command=run_hashcat)
run_button.grid(row=6, column=1, pady=20)

root.mainloop()
