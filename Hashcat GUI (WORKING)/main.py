import tkinter as tk
from gui import HashcatGUI

def main():
    root = tk.Tk()  # Create a Tkinter root window
    app = HashcatGUI(root)  # Pass root to HashcatGUI
    root.mainloop()  # Start the Tkinter event loop

if __name__ == "__main__":
    main()