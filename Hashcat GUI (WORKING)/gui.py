import tkinter as tk
import os
import subprocess
import threading
import time
from tkinter import filedialog
from tkinter import ttk, messagebox
from hashcat_runner import browse_file, run_hashcat, generate_mask, build_hashcat_command
from config import HASH_MODES, ATTACK_MODES
from customtkinter import *
from hashcat_runner import HashcatStatusHandler  # Imported status handler

class HashcatGUI:
    """Initialize the GUI components."""
    def __init__(self, root):
        self.root = root  # Use the root passed to the constructor
        self.root.title("Hashcat GUI")
        self.root.geometry("600x500")
        self.notebook = ttk.Notebook(self.root)
        self.hashcat_process = None

        self.create_menu()
        self.create_crack_tab()
        self.create_charset_tab()
        self.create_status_tab()

        self.notebook.pack(expand=True, fill="both")
        self.notebook.select(0)

    """Create the main menu tab."""
    def create_menu(self):
        menu_frame = ttk.Frame(self.notebook)
        self.notebook.add(menu_frame, text="Main Menu")

        ttk.Label(menu_frame, text="Welcome to Hashcat GUI", font=("Arial", 14, "bold"),
                  background="#2C2F33", foreground="white").pack(pady=20)
        CTkButton(menu_frame, text="Start Cracking", command=lambda: self.notebook.select(1),
                  corner_radius=32, fg_color="red", hover_color="green", border_width=2).pack()
        CTkButton(menu_frame, text="Exit", command=self.root.quit,
                  corner_radius=32, fg_color="orange").pack(pady=10)

    """Create the tab for hash cracking options."""
    def create_crack_tab(self):
        crack_tab = ttk.Frame(self.notebook)
        self.notebook.add(crack_tab, text="Crack Hashes")
        crack_tab.configure(style="TFrame")

        # Styling -SD
        style = ttk.Style()
        style.configure("TFrame", background="#2C2F33")
        style.configure("TLabel", background="#2C2F33", foreground="white", font=("Arial", 10, "bold"))
        style.configure("TButton", background="#7289DA", foreground="white", font=("Arial", 10))
        style.configure("TCombobox", fieldbackground="#ffffff", background="#2C2F33")

        # Hash file selection - SD
        file_frame = tk.LabelFrame(crack_tab, text="File to be cracked", bg="#23272A", fg="white")
        file_frame.place(relx=0.05, rely=0.1, relwidth=0.4, relheight=0.15)
        self.hash_entry = tk.Entry(file_frame, bg="#99AAB5", fg="black")
        self.hash_entry.pack(fill='x', padx=5, pady=5)
        tk.Button(file_frame, text="Browse", command=lambda: browse_file(self.hash_entry),
                  bg="#7289DA", fg="white").pack()

        # Hash type selection - SD
        ttk.Label(crack_tab, text="HASH TYPE").place(relx=0.05, rely=0.28)
        self.hash_mode_var = tk.StringVar(value="0 - MD5")
        hash_mode_menu = ttk.Combobox(crack_tab, textvariable=self.hash_mode_var,
                                      values=[f"{k} - {v}" for k, v in HASH_MODES.items()], state="readonly")
        hash_mode_menu.place(relx=0.05, rely=0.32, relwidth=0.2)

       # attack type selection - SD
        ttk.Label(crack_tab, text="ATTACK MODE").place(relx=0.3, rely=0.28)
        self.attack_var = tk.StringVar(value="0")
        attack_menu = ttk.Combobox(crack_tab, textvariable=self.attack_var,
                                   values=[f"{k} - {v}" for k, v in ATTACK_MODES.items()], state="readonly")
        attack_menu.place(relx=0.3, rely=0.32, relwidth=0.2)
        attack_menu.bind("<<ComboboxSelected>>", self.update_attack_mode)

        # Wordlist selection (hide this unless user picks wordlist- SD
        self.wordlist_frame = tk.LabelFrame(crack_tab, text="Wordlist", bg="#23272A", fg="white")
        self.wordlist_entry = tk.Entry(self.wordlist_frame, bg="#99AAB5", fg="black")
        self.wordlist_entry.pack(fill='x', padx=5, pady=5)
        tk.Button(self.wordlist_frame, text="Browse", command=lambda: browse_file(self.wordlist_entry),
                  bg="#7289DA", fg="white").pack()

        # Brute force options (hide this unless user picks brute force - SD
        self.brute_frame = tk.LabelFrame(crack_tab, text="Brute-Force", bg="#23272A", fg="white")
        ttk.Label(self.brute_frame, text="Character Type").pack()
        self.charset_var = tk.StringVar(value="Digits (0-9)")
        charset_menu = ttk.Combobox(self.brute_frame, textvariable=self.charset_var,
                                    values=["Digits (0-9)", "Lowercase (a-z)", "Uppercase (A-Z)"])
        charset_menu.pack(fill='x', padx=5)
        ttk.Label(self.brute_frame, text="Mask Length").pack()
        self.length_entry = tk.Entry(self.brute_frame, bg="#99AAB5", fg="black")
        self.length_entry.pack(fill='x', padx=5)
        tk.Button(self.brute_frame, text="Generate mask", bg="#7289DA", fg="white", command=self.set_mask).pack()

        # Output File - SD
        self.output_frame = tk.LabelFrame(crack_tab, text="Output File (OPTIONAL)", bg="#23272A", fg="white")
        self.output_frame.place(relx=0.05, rely=0.4, relwidth=0.4, relheight=0.15)
        self.output_entry = tk.Entry(self.output_frame, bg="#99AAB5", fg="black")
        self.output_entry.pack(fill='x', padx=5, pady=5)
        tk.Button(self.output_frame, text="Browse", command=lambda: browse_file(self.output_entry),
                  bg="#7289DA", fg="white").pack()

        # Start Button - SD
        tk.Button(crack_tab, text="Start Crack!", font=("Arial", 12, "bold"),
                  bg="#43B581", fg="white", command=self.run_crack).place(relx=0.4, rely=0.6, relwidth=0.2, relheight=0.1)

        # Generated Command - SD
        self.command_label = tk.Label(crack_tab, text="Constructed command will appear here",
                                      bg="#2C2F33", fg="white", font=("Arial", 10))
        self.command_label.place(relx=0.3, rely=0.75)

    """Function to display more options based on user input"""
    def update_attack_mode(self, event):
        #get selected attack mode from the combobox - SD
        mode = self.attack_var.get()
        if mode == "0 - Wordlist Attack":
            self.wordlist_frame.place(relx=0.55, rely=0.1, relwidth=0.4, relheight=0.15)
            self.brute_frame.place_forget()
        elif mode == "3 - Brute-force Attack":
            self.brute_frame.place(relx=0.55, rely=0.1, relwidth=0.4, relheight=0.2)
            self.wordlist_frame.place_forget()
        else:
            self.wordlist_frame.place_forget()
            self.brute_frame.place_forget()

    def create_charset_tab(self):
        """Create a tab for building custom charsets."""
        charset_frame = ttk.Frame(self.notebook)
        self.notebook.add(charset_frame, text="Custom Charset")

        ttk.Label(charset_frame, text="Create Custom Charset:", font=("Arial", 12, "bold")).pack(pady=5)
        self.custom_charset_entry = ttk.Entry(charset_frame, width=50)
        self.custom_charset_entry.pack()

        ttk.Button(charset_frame, text="Save Charset", command=self.save_charset).pack(pady=5)
        self.saved_charsets_label = ttk.Label(charset_frame, text="Saved Charsets:")
        self.saved_charsets_label.pack()

    def create_status_tab(self):
        self.status_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.status_tab, text="Status")

        CTkLabel(self.status_tab, text="Status", font=("Arial", 20, "bold")).pack(pady=10)

        self.progress_bar = CTkProgressBar(self.status_tab, width=500)
        self.progress_bar.pack(pady=10)
        self.progress_bar.set(0)

        self.eta_label = CTkLabel(self.status_tab, text="ETA: --")
        self.eta_label.pack(pady=5)

        self.status_msg = CTkLabel(self.status_tab, text="Waiting...")
        self.status_msg.pack(pady=10)

        self.info_frame = CTkFrame(self.status_tab, width=700, height=250)
        self.info_frame.pack(pady=10)
        self.info_frame.grid_columnconfigure((0, 1), weight=1)
        self.info_frame.grid_rowconfigure((0, 1), weight=1)

        self.labels = {
            "Cracking mode:": "",
            "Hash file:": "",
            "Hash Type:": "",
            "Estimated finish:": ""
        }

        self.info_boxes = {}
        for idx, (title, value) in enumerate(self.labels.items()):
            frame = CTkFrame(self.info_frame, width=300, height=80, border_width=1)
            frame.grid(row=idx // 2, column=idx % 2, padx=20, pady=10)
            label = CTkLabel(frame, text=f"{title} {value}")
            label.pack(pady=10)
            self.info_boxes[title] = label

        log_frame = CTkFrame(self.status_tab)
        log_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.output_text = tk.Text(log_frame, height=10, bg="#1e1e1e", fg="lime", insertbackground="white")
        self.output_text.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(log_frame, command=self.output_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.output_text.config(yscrollcommand=scrollbar.set)

        self.quit_button = CTkButton(self.status_tab, text="Quit", command=self.stop_hashcat_process, fg_color="red")
        self.quit_button.pack(pady=5)

        # Initialize status handler
        self.status_handler = HashcatStatusHandler(self)

    def stop_hashcat_process(self):
        if self.hashcat_process and self.hashcat_process.poll() is None:
            self.hashcat_process.terminate()
            self.status_msg.configure(text="Cracking cancelled.")
            self.eta_label.configure(text="Cancelled")
            self.progress_bar.set(0)

    def save_charset(self):
        """Save the custom charset for later use."""
        charset = self.custom_charset_entry.get()
        if charset:
            with open("custom_charsets.txt", "a") as f:
                f.write(charset + "\n")
            self.saved_charsets_label.config(text=f"Saved Charsets:\n{charset}")

    def set_mask(self):
        """Generate and set the brute-force mask based on user input."""
        length = self.length_entry.get()
        if not length.isdigit() or int(length) < 1:
            messagebox.showerror("Error", "Length must be a positive number.")
            return
        mask = generate_mask(self.charset_var.get(), length)
        if mask:
            # Set the generated mask to the wordlist entry box
            self.wordlist_entry.delete(0, tk.END) # Clear the current entry
            self.wordlist_entry.insert(0, mask) # Insert the generated mask
            self.mask = mask # Store the mask

    def run_crack(self):
        self.notebook.select(self.status_tab)

        """Run Hashcat with the selected options."""
        hash_file = self.hash_entry.get()
        attack_mode = self.attack_var.get().split(" - ")[0]
        hash_mode = self.hash_mode_var.get().split(" - ")[0]
        output_file = self.output_entry.get()

        # Handle wordlist or mask properly
        if attack_mode == "3": # Brute-force mode
	    # Ensure mask is set and valid
            mask = self.mask if hasattr(self, 'mask') and self.mask else ""  # Use self.mask if set
            if not mask:
                messagebox.showerror("Error", "Please generate or provide a mask for brute-force attack.")
                return
            wordlist_or_mask = mask
        else: # Wordlist attack
            wordlist_or_mask = self.wordlist_entry.get()

        #build command from function in hashcat_runner
        command = build_hashcat_command(hash_file, wordlist_or_mask, attack_mode, hash_mode, output_file)
        #apply the created command to a label
        self.command_label.config(text=command)

	# Run hashcat and capture cracked output
        self.info_boxes["Cracking mode:"].configure(text=f"Cracking mode: {ATTACK_MODES.get(attack_mode, 'Unknown')}")
        self.info_boxes["Hash file:"].configure(text=f"Hash file: {os.path.basename(hash_file)}")
        self.info_boxes["Hash Type:"].configure(text=f"Hash Type: {HASH_MODES.get(hash_mode, hash_mode)} ({hash_mode})")
        self.info_boxes["Estimated finish:"].configure(text="Estimated finish: running...")

        self.status_msg.configure(text="Running...")
        self.eta_label.configure(text="ETA: --")
        self.output_text.delete("1.0", tk.END)
        self.progress_bar.set(0)

        self.hashcat_process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        # Start external status handler
        self.status_handler.start(self.hashcat_process, output_file)

        """# Run hashcat and capture cracked output
        cracked_hash = run_hashcat(hash_file, wordlist_or_mask, attack_mode, hash_mode, output_file)

        # Read cracked hash from captured output
        if cracked_hash:
            messagebox.showinfo("Crack Complete", f"Hash has been cracked!" f'Cracked Hash = "{cracked_hash}"')
            print(cracked_hash)
        else:
            messagebox.showinfo("Crack Complete", "Hashcat finished, but no cracked hash was found.")

        # Now call the hashcat runner function
        run_hashcat(hash_file, wordlist_or_mask, attack_mode, hash_mode, output_file)"""

    def run(self):
        """Run the main loop for the GUI."""
        self.root.mainloop()
