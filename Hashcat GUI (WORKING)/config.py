# config.py - Stores configurations

# Define the path to Hashcat executable
HASHCAT_PATH = "C:\\Program Files\\hashcat-6.2.6\\hashcat.exe"

# Define supported hash modes
HASH_MODES = {
    "0": "MD5",
    "100": "SHA1",
    "1000": "NTLM",
    "2200": "WPA/WPA2",
    "3200": "bcrypt",
}

# Define supported attack modes
ATTACK_MODES = {
    "0": "Wordlist Attack",
    "3": "Brute-force Attack",
}