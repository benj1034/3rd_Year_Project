import subprocess
import os
import platform
import threading
import time
import tkinter as tk
import re
from tkinter import filedialog, messagebox
from config import HASHCAT_PATH


class HashcatStatusHandler:
    def __init__(self, gui_instance):
        self.gui = gui_instance
        self.process = None

    def set_process(self, process):
        self.process = process

    def update_status_loop(self, duration=1353):
        start = time.time()
        while self.process and self.process.poll() is None:
            elapsed = time.time() - start
            remaining = max(duration - elapsed, 0)
            self.gui.progress_bar.set(min(elapsed / duration, 1.0))
            mins, secs = divmod(int(remaining), 60)
            self.gui.eta_label.configure(text=f"ETA: {mins} mins {secs} secs")
            time.sleep(1)

        self.gui.progress_bar.set(1.0)
        self.gui.eta_label.configure(text="ETA: Done")
        self.gui.status_msg.configure(text="Finished.")

    def read_output(self):
        while True:
            line = self.process.stdout.readline()
            if not line:
                break
            self.gui.output_text.insert(tk.END, line)
            self.gui.output_text.see(tk.END)

    def wait_for_finish(self, output_file):
        self.process.wait()
        if os.path.exists(output_file):
            with open(output_file, "r") as f:
                cracked = extract_cracked_hash(f.read())
            if cracked:
                self.gui.status_msg.configure(text=f"Cracked: {cracked}")
                self.gui.info_boxes["Estimated finish:"].configure(text=f"Cracked: {cracked}")
                messagebox.showinfo("Success", f"Cracked hash: {cracked}")
            else:
                self.gui.status_msg.configure(text="No hash cracked.")
                self.gui.info_boxes["Estimated finish:"].configure(text="No hash cracked.")
                messagebox.showinfo("Done", "Hashcat finished, but no cracked hash found.")

    def start(self, process, output_file, duration=1353):
        """Starts the threads to monitor status, read output, and wait for finish."""
        self.set_process(process)
        threading.Thread(target=self.update_status_loop, args=(duration,), daemon=True).start()
        threading.Thread(target=self.read_output, daemon=True).start()
        threading.Thread(target=self.wait_for_finish, args=(output_file,), daemon=True).start()

    def stop(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self.gui.status_msg.configure(text="Cracking cancelled.")
            self.gui.eta_label.configure(text="Cancelled")
            self.gui.progress_bar.set(0)



def browse_file(entry):
    """Open a file dialog and insert the selected file path into the entry widget."""
    filename = filedialog.askopenfilename()
    if filename:
        entry.delete(0, "end")
        entry.insert(0, filename)


def generate_mask(charset, length):
    """Generate a brute-force mask based on user input."""
    charsets = {
        "digits": "?d",
        "lowercase": "?l",
        "uppercase": "?u",
        "symbols": "?s",
        "mixed": "?a",
    }
    if not length.isdigit():
        messagebox.showerror("Error", "Length must be a number.")
        return None
    return charsets.get(charset, "?d") * int(length)


def get_hashcat_path():
    """Get the path to Hashcat based on the operating system."""
    os_choice = input("Are you using (1) Linux or (2) Windows? [1/2]: ")
    if os_choice == "1":
        return "/usr/bin/hashcat"
    elif os_choice == "2":
        return "C:\\Program Files\\hashcat-6.2.6\\hashcat.exe"
    else:
        print("Invalid input. Defaulting to Linux.")
        return "/usr/bin/hashcat"


HASHCAT_PATH = get_hashcat_path()

def build_hashcat_command(hash_file, wordlist_or_mask, attack_mode, hash_mode, output_file):
    """Constructs and returns the hashcat command as a string."""
    command = [
        # HASHCAT_PATH, -- looks very long including path.. SD
        HASHCAT_PATH,
        "-a", str(attack_mode),
        "-m", str(hash_mode),
        hash_file,
        wordlist_or_mask
    ]
    if output_file:
        command.extend(["--outfile", output_file])
    return command  #  return list, not string

    """# join the list onto a single command string
    return " ".join(command)"""

    

def extract_cracked_hash(output):
    # always in output
    ignore_prefixes = (
        "OpenCL", "=", "Session", "Status", "Hash.Mode", "Time.",
        "Kernel.Feature", "Progress", "Candidates", "Hardware.Mon",
        "Started:", "Stopped:", "INFO:", "/home/", "C:\\", "Minimum password",
        "Maximum password", "Bitmaps:", "Rules:", "Watchdog:", "Host memory",
        "* Filename", "* Passwords", "* Bytes", "* Keyspace", "* Device"
    )

    for line in output.splitlines():
        line = line.strip()  # removes leading & trailing spaces
        print(f"DEBUG: Checking line -> {repr(line)}")

        if not line:
            continue  # Skip empty lines

        if any(line.startswith(prefix) for prefix in ignore_prefixes):
            print(f"DEBUG: Ignored line -> {repr(line)}")
            continue  # Skip always outputted info

        #look for cracked hash in "hash:password" format
        if ":" in line:
            parts = line.split(":", 1)  # Split only at the first colon
            if len(parts) == 2:
                hash_part, password_part = parts[0].strip(), parts[1].strip()
                print(f"DEBUG: Found cracked hash -> {repr(f'{hash_part}:{password_part}')}")
                return f"{hash_part}:{password_part}"  # Return the cracked hash
            
    print("DEBUG: No cracked hash found.")
    return None  # No hash found


def run_hashcat(hash_file, wordlist_or_mask, attack_mode, hash_mode, output_file):
    """Runs Hashcat with the selected parameters and returns the cracked hash (if any)."""
    command = [
        HASHCAT_PATH,
        "--show", # Regex fucks up without this because it can't find it in the CLI - SD
        "-a", str(attack_mode),
        "-m", str(hash_mode),
        hash_file,
        wordlist_or_mask
    ]
    
    if output_file:
        command.extend(["--outfile", output_file])
    
    try:
        #run hashcat
        subprocess.run(command, check=True)

        if output_file:
            try:
                with open(output_file, "r") as f:
                    file_content = f.read().strip()
                # Extract cracked hash from file content
                cracked_hash = extract_cracked_hash(file_content)
                return cracked_hash
            except Exception as e:
                messagebox.showerror("Error", f"Could not read the output file: {e}")
                return None
        else:
            #capture stdout directly from CLI
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            output = result.stdout
            cracked_hash = extract_cracked_hash(output)
            return cracked_hash
        
    except FileNotFoundError:
        messagebox.showerror("Error", f"Hashcat not found at {HASHCAT_PATH}. Check your installation.")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Hashcat Error", f"Hashcat error: {e}")
    except Exception as e:
        messagebox.showerror("Unexpected Error", f"An unexpected error occurred: {e}")
    
    return None
