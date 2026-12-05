
import tkinter as tk
from tkinter import ttk
import os
import time
import statistics
import matplotlib.pyplot as plt  # ty: ignore[import-not-found, unused-ignore-comment]
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # ty: ignore[import-not-found, unused-ignore-comment]
from tkinter import ttk, messagebox, filedialog
from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # ty: ignore[import-not-found, unused-ignore-comment]
from cryptography.hazmat.primitives.asymmetric import rsa, padding  # ty: ignore[import-not-found, unused-ignore-comment]
from cryptography.hazmat.primitives import hashes  # ty: ignore[import-not-found, unused-ignore-comment]
# Create main window
root = tk.Tk()
root.title("CryptoLab - Encryption Comparison")
root.geometry("1000x650")
root.configure(bg="#101827")

# Main title
title = tk.Label(
    root,
    text="CryptoLab",
    font=("Segoe UI", 28, "bold"),
    fg="white",
    bg="#101827"
)
title.pack(pady=(25, 5))

subtitle = tk.Label(
    root,
    text="Symmetric vs Asymmetric Encryption",
    font=("Segoe UI", 12),
    fg="#aab7cf",
    bg="#101827"
)
subtitle.pack(pady=(0, 20))

# Create tab navigation
notebook = ttk.Notebook(root)
notebook.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=15
)

# Create four tabs
aes_tab = ttk.Frame(notebook)
rsa_tab = ttk.Frame(notebook)
benchmark_tab = ttk.Frame(notebook)
hybrid_tab = ttk.Frame(notebook)

notebook.add(aes_tab, text="AES Encryption")
notebook.add(rsa_tab, text="RSA Encryption")
notebook.add(benchmark_tab, text="Performance Benchmark")
notebook.add(hybrid_tab, text="Hybrid Encryption")

# Temporary tab headings
ttk.Label(
    aes_tab,
    text="AES-256-GCM Encryption",
    font=("Segoe UI", 18, "bold")
).pack(pady=40)

ttk.Label(
    rsa_tab,
    text="RSA-2048 Encryption",
    font=("Segoe UI", 18, "bold")
).pack(pady=40)

ttk.Label(
    benchmark_tab,
    text="AES vs RSA Performance Comparison",
    font=("Segoe UI", 18, "bold")
).pack(pady=40)

# Hybrid heading is defined in the Hybrid Encryption interface below.


# ===== AES Encryption Interface =====

aes_key = None
aes_nonce = None
aes_ciphertext = None
aes_last_message = None

def generate_aes_key():
    global aes_key, aes_nonce, aes_ciphertext, aes_last_message

    aes_key = AESGCM.generate_key(bit_length=256)
    aes_nonce = None
    aes_ciphertext = None
    aes_last_message = None

    aes_output.delete("1.0", tk.END)

    messagebox.showinfo(
        "Success",
        "AES-256 key generated successfully!"
    )





def encrypt_aes():
    global aes_nonce, aes_ciphertext, aes_last_message

    if aes_key is None:
        messagebox.showwarning(
            "Warning",
            "Generate an AES key first."
        )
        return

    message = aes_input.get("1.0", "end-1c")

    if not message:
        messagebox.showwarning(
         "Warning",
            "Enter a message first."
        )
        return

    # If message and key are unchanged, reuse ciphertext
    if aes_ciphertext is not None and aes_last_message == message:
        encrypted = aes_ciphertext

    else:
        # Generate a fresh nonce for new encryption
        aes_nonce = os.urandom(12)

        aes = AESGCM(aes_key)

        encrypted = aes.encrypt(
            aes_nonce,
            message.encode("utf-8"),
            None
        )

        aes_ciphertext = encrypted
        aes_last_message = message

    # Display encrypted message
    aes_output.delete("1.0", tk.END)
    aes_output.insert(tk.END, encrypted.hex())




def decrypt_aes(wrong_key=False):
    if aes_ciphertext is None or aes_nonce is None:
        messagebox.showwarning(
            "Warning",
            "Encrypt a message first."
        )
        return

    if aes_key is None:
        messagebox.showwarning(
            "Warning",
            "Generate an AES key first."
        )
        return

    key = AESGCM.generate_key(bit_length=256) if wrong_key else aes_key

    try:
        aes = AESGCM(key)

        decrypted = aes.decrypt(
            aes_nonce,
            aes_ciphertext,
            None
        )

        aes_output.delete("1.0", tk.END)
        aes_output.insert(
            tk.END,
            decrypted.decode("utf-8")
        )

    except Exception:
        messagebox.showerror(
            "Decryption Failed",
            "Invalid key or authentication failed."
        )


# Create AES page controls
ttk.Label(
    aes_tab,
    text="Enter your message:"
).pack(pady=(10, 5))

aes_input = tk.Text(aes_tab, height=4, width=75)
aes_input.pack(pady=5)

ttk.Button(
    aes_tab,
    text="Generate AES Key",
    command=generate_aes_key
).pack(pady=5)

ttk.Button(
    aes_tab,
    text="Encrypt",
    command=encrypt_aes
).pack(pady=5)

ttk.Button(
    aes_tab,
    text="Decrypt",
    command=decrypt_aes
).pack(pady=5)

ttk.Button(
    aes_tab,
    text="Use Wrong Key",
    command=lambda: decrypt_aes(wrong_key=True)
).pack(pady=5)

ttk.Label(
    aes_tab,
    text="Output:"
).pack(pady=(10, 5))

aes_output = tk.Text(aes_tab, height=5, width=75)
aes_output.pack(pady=5)




# ===== RSA Encryption Interface =====

# Generate two RSA key pairs automatically
private_key_A = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)
public_key_A = private_key_A.public_key()

private_key_B = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)
public_key_B = private_key_B.public_key()

# RSA-OAEP padding
rsa_padding = padding.OAEP(
    mgf=padding.MGF1(algorithm=hashes.SHA256()),
    algorithm=hashes.SHA256(),
    label=None
)

rsa_ciphertext = None
rsa_last_message = None
rsa_last_public_key = None

# Selected keys
encrypt_key_choice = tk.StringVar(value="A")
decrypt_key_choice = tk.StringVar(value="A")



def encrypt_rsa():
    global rsa_ciphertext, rsa_last_message, rsa_last_public_key

    message = rsa_input.get("1.0", "end-1c")
    message_bytes = message.encode("utf-8")

    if not message_bytes:
        messagebox.showwarning(
            "Warning",
            "Enter a message first."
        )
        return

    if len(message_bytes) > 190:
        messagebox.showerror(
            "Message Too Long",
            "RSA-2048 with OAEP SHA-256 supports "
            "a maximum of 190 bytes."
        )
        return

    selected_key = encrypt_key_choice.get()

    # If the message and public key are unchanged,
    # display the previously encrypted result.
    if (
        rsa_ciphertext is not None
        and rsa_last_message == message
        and rsa_last_public_key == selected_key
    ):
        encrypted = rsa_ciphertext

    else:
        if selected_key == "A":
            selected_public_key = public_key_A
        else:
            selected_public_key = public_key_B

        # Perform real RSA encryption
        encrypted = selected_public_key.encrypt(
            message_bytes,
            rsa_padding
        )

        rsa_ciphertext = encrypted
        rsa_last_message = message
        rsa_last_public_key = selected_key

    rsa_output.delete("1.0", tk.END)
    rsa_output.insert(tk.END, encrypted.hex())

    rsa_status.config(
        text="Encrypted using Public Key " + selected_key,
        foreground="blue"
    )



def decrypt_rsa():
    if rsa_ciphertext is None:
        messagebox.showwarning(
            "Warning",
            "Encrypt a message first."
        )
        return

    # Choose private key
    if decrypt_key_choice.get() == "A":
        selected_private_key = private_key_A
    else:
        selected_private_key = private_key_B

    try:
        decrypted = selected_private_key.decrypt(
            rsa_ciphertext,
            rsa_padding
        )

        rsa_output.delete("1.0", tk.END)
        rsa_output.insert(
            tk.END,
            decrypted.decode("utf-8")
        )

        rsa_status.config(
            text="SUCCESS! Correct RSA key pair.",
            foreground="green"
        )

    except ValueError:
        rsa_status.config(
            text="FAILED! Incorrect RSA private key.",
            foreground="red"
        )

        messagebox.showerror(
            "Decryption Failed",
            "This private key does not match "
            "the public key used for encryption."
        )


# ===== RSA Page Controls =====

ttk.Label(
    rsa_tab,
    text="Enter your message:"
).pack(pady=(10, 5))

rsa_input = tk.Text(rsa_tab, height=3, width=75)
rsa_input.pack(pady=5)

# Public key selection
ttk.Label(
    rsa_tab,
    text="Choose Public Key for Encryption:"
).pack(pady=(10, 5))

ttk.Radiobutton(
    rsa_tab,
    text="Public Key A",
    variable=encrypt_key_choice,
    value="A"
).pack()

ttk.Radiobutton(
    rsa_tab,
    text="Public Key B",
    variable=encrypt_key_choice,
    value="B"
).pack()

ttk.Button(
    rsa_tab,
    text="Encrypt",
    command=encrypt_rsa
).pack(pady=10)

# Private key selection
ttk.Label(
    rsa_tab,
    text="Choose Private Key for Decryption:"
).pack(pady=(10, 5))

ttk.Radiobutton(
    rsa_tab,
    text="Private Key A",
    variable=decrypt_key_choice,
    value="A"
).pack()

ttk.Radiobutton(
    rsa_tab,
    text="Private Key B",
    variable=decrypt_key_choice,
    value="B"
).pack()

ttk.Button(
    rsa_tab,
    text="Decrypt",
    command=decrypt_rsa
).pack(pady=10)

rsa_status = ttk.Label(
    rsa_tab,
    text="Ready for RSA encryption.",
    font=("Segoe UI", 11, "bold")
)
rsa_status.pack(pady=10)

ttk.Label(
    rsa_tab,
    text="Output:"
).pack(pady=5)

rsa_output = tk.Text(rsa_tab, height=5, width=75)
rsa_output.pack(pady=5)


# ===== Performance Benchmark =====

def run_benchmark():
    message = benchmark_input.get("1.0", "end-1c")
    data = message.encode("utf-8")

    if not data:
        messagebox.showwarning(
            "Warning",
            "Enter a message first."
        )
        return

    if len(data) > 190:
        messagebox.showerror(
            "Message Too Long",
            "Use a message of 190 bytes or less for RSA."
        )
        return

    runs = int(benchmark_runs.get())

    # Prepare AES
    aes_test_key = AESGCM.generate_key(bit_length=256)
    aes_test = AESGCM(aes_test_key)

    # Prepare RSA
    rsa_test_private = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    rsa_test_public = rsa_test_private.public_key()

    results = {
        "AES Encryption": [],
        "AES Decryption": [],
        "RSA Encryption": [],
        "RSA Decryption": []
    }

    # Warm up both algorithms
    warm_nonce = os.urandom(12)
    warm_aes = aes_test.encrypt(warm_nonce, data, None)
    aes_test.decrypt(warm_nonce, warm_aes, None)

    warm_rsa = rsa_test_public.encrypt(data, rsa_padding)
    rsa_test_private.decrypt(warm_rsa, rsa_padding)

    # Run timed tests
    for _ in range(runs):

        # AES Encryption
        nonce = os.urandom(12)
        start = time.perf_counter_ns()
        aes_encrypted = aes_test.encrypt(nonce, data, None)
        end = time.perf_counter_ns()
        results["AES Encryption"].append((end - start) / 1_000_000)

        # AES Decryption
        start = time.perf_counter_ns()
        aes_decrypted = aes_test.decrypt(nonce, aes_encrypted, None)
        end = time.perf_counter_ns()
        results["AES Decryption"].append((end - start) / 1_000_000)

        # RSA Encryption
        start = time.perf_counter_ns()
        rsa_encrypted = rsa_test_public.encrypt(data, rsa_padding)
        end = time.perf_counter_ns()
        results["RSA Encryption"].append((end - start) / 1_000_000)

        # RSA Decryption
        start = time.perf_counter_ns()
        rsa_decrypted = rsa_test_private.decrypt(rsa_encrypted, rsa_padding)
        end = time.perf_counter_ns()
        results["RSA Decryption"].append((end - start) / 1_000_000)

        # Verify correctness
        if aes_decrypted != data or rsa_decrypted != data:
            messagebox.showerror("Error", "Decryption verification failed.")
            return

    # Calculate averages
    averages = {
        name: statistics.mean(times)
        for name, times in results.items()
    }
    show_benchmark_chart(averages)

    benchmark_output.delete("1.0", tk.END)

    benchmark_output.insert(
        tk.END,
        f"Message size: {len(data)} bytes\n"
        f"Repetitions: {runs}\n\n"
        "AVERAGE EXECUTION TIME (milliseconds)\n"
        "-------------------------------------\n"
    )

    for name, avg in averages.items():
        benchmark_output.insert(
            tk.END,
            f"{name}: {avg:.6f} ms\n"
        )

    benchmark_output.insert(
        tk.END,
        "\nAll encryption/decryption tests passed!"
    )


def show_benchmark_chart(averages):
    global benchmark_chart_canvas

    # Remove previous chart if one exists
    if benchmark_chart_canvas is not None:
        benchmark_chart_canvas.get_tk_widget().destroy()
        plt.close(benchmark_chart_canvas.figure)
        benchmark_chart_canvas = None

    names = list(averages.keys())
    times = list(averages.values())

    # Create chart
    fig, ax = plt.subplots(figsize=(8, 2.3))

    colors = ["#3498db", "#5dade2", "#e67e22", "#f5b041"]

    bars = ax.bar(names, times, color=colors)

    ax.set_title("AES vs RSA Performance Comparison")
    ax.set_ylabel("Average Time (ms)")

    ax.tick_params(axis="x", labelsize=8)

    # Display exact time above each bar
    for bar, value in zip(bars, times):
        ax.annotate(
            f"{value:.4f}",
            xy=(bar.get_x() + bar.get_width() / 2, value),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            fontsize=8
        )

    fig.tight_layout(pad=1.5)

    # Embed chart in Tkinter
    benchmark_chart_canvas = FigureCanvasTkAgg(
        fig,
        master=benchmark_chart_frame
    )

    benchmark_chart_canvas.draw()

    benchmark_chart_canvas.get_tk_widget().pack(
        fill="both",
        expand=True
    )

# ===== Benchmark Page Controls =====

ttk.Label(
    benchmark_tab,
    text="Enter a message for the benchmark:"
).pack(pady=(10, 5))

benchmark_input = tk.Text(
    benchmark_tab,
    height=3,
    width=75
)
benchmark_input.pack(pady=5)
benchmark_input.insert("1.0", "Hello Doctor! This is CryptoLab.")

ttk.Label(
    benchmark_tab,
    text="Number of repetitions:"
).pack(pady=(10, 5))

benchmark_runs = ttk.Combobox(
    benchmark_tab,
    values=["10", "100", "500", "1000"],
    state="readonly",
    width=15
)
benchmark_runs.set("100")
benchmark_runs.pack(pady=5)

ttk.Button(
    benchmark_tab,
    text="Run Benchmark",
    command=run_benchmark
).pack(pady=15)

ttk.Label(
    benchmark_tab,
    text="Benchmark Results:"
).pack(pady=5)

benchmark_output = tk.Text(
    benchmark_tab,
    height=5,
    width=75
)
benchmark_output.pack(pady=5)
# Frame for benchmark chart
benchmark_chart_canvas = None

benchmark_chart_frame = ttk.Frame(benchmark_tab)
benchmark_chart_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)

# ===== HYBRID FILE ENCRYPTION =====

import json
import base64
from pathlib import Path

hybrid_selected_file = None
hybrid_encrypted_file = None

hybrid_public_choice = tk.StringVar(value="A")
hybrid_private_choice = tk.StringVar(value="A")


def hybrid_update_status(message):
    hybrid_status.config(text=message)


def hybrid_select_file():
    global hybrid_selected_file

    path = filedialog.askopenfilename(
        title="Select a File to Encrypt"
    )

    if not path:
        return

    hybrid_selected_file = path

    hybrid_file_label.config(
        text=f"Selected: {Path(path).name}"
    )

    hybrid_update_status("File selected. Ready to encrypt.")


def hybrid_encrypt_file():
    global hybrid_encrypted_file

    if hybrid_selected_file is None:
        messagebox.showwarning(
            "No File",
            "Please select a file first."
        )
        return

    try:
        # Read original file
        with open(hybrid_selected_file, "rb") as file:
            original_data = file.read()

        # Generate a fresh AES-256 key
        file_aes_key = AESGCM.generate_key(
            bit_length=256
        )

        file_aes = AESGCM(file_aes_key)

        # Generate random nonce
        nonce = os.urandom(12)

        # Encrypt file contents using AES-GCM
        encrypted_data = file_aes.encrypt(
            nonce,
            original_data,
            None
        )

        # Select RSA public key
        selected_key = hybrid_public_choice.get()

        if selected_key == "A":
            selected_public_key = public_key_A
        else:
            selected_public_key = public_key_B

        # Encrypt AES key using RSA
        encrypted_aes_key = selected_public_key.encrypt(
            file_aes_key,
            rsa_padding
        )

        # Package encrypted information
        package = {
            "format": "CryptoLab-Hybrid-v1",
            "filename": Path(hybrid_selected_file).name,
            "rsa_key": selected_key,
            "nonce": base64.b64encode(
                nonce
            ).decode("ascii"),
            "encrypted_aes_key": base64.b64encode(
                encrypted_aes_key
            ).decode("ascii"),
            "encrypted_data": base64.b64encode(
                encrypted_data
            ).decode("ascii")
        }

        # Ask where to save encrypted file
        output_path = filedialog.asksaveasfilename(
            title="Save Encrypted File",
            defaultextension=".cryptolab",
            initialfile=(
                Path(hybrid_selected_file).name
                + ".cryptolab"
            ),
            filetypes=[
                ("CryptoLab Encrypted Files", "*.cryptolab")
            ]
        )

        if not output_path:
            hybrid_update_status("Encryption cancelled.")
            return

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(package, file, indent=2)

        hybrid_encrypted_file = output_path

        hybrid_update_status(
            f"SUCCESS: File encrypted using AES + RSA Public Key {selected_key}"
        )

        messagebox.showinfo(
            "Encryption Successful",
            "Your encrypted file has been saved successfully!"
        )

    except Exception as error:
        messagebox.showerror(
            "Encryption Error",
            str(error)
        )


def hybrid_select_encrypted_file():
    global hybrid_encrypted_file

    path = filedialog.askopenfilename(
        title="Select Encrypted CryptoLab File",
        filetypes=[
            ("CryptoLab Encrypted Files", "*.cryptolab"),
            ("All Files", "*.*")
        ]
    )

    if not path:
        return

    hybrid_encrypted_file = path

    hybrid_encrypted_label.config(
        text=f"Encrypted file: {Path(path).name}"
    )

    hybrid_update_status(
        "Encrypted file selected. Ready to decrypt."
    )


def hybrid_decrypt_file():
    if hybrid_encrypted_file is None:
        messagebox.showwarning(
            "No Encrypted File",
            "Please select an encrypted file first."
        )
        return

    try:
        # Load encrypted package
        with open(
            hybrid_encrypted_file,
            "r",
            encoding="utf-8"
        ) as file:
            package = json.load(file)

        if package.get("format") != "CryptoLab-Hybrid-v1":
            raise ValueError(
                "This is not a supported CryptoLab encrypted file."
            )

        # Decode encrypted information
        nonce = base64.b64decode(
            package["nonce"],
            validate=True
        )

        encrypted_aes_key = base64.b64decode(
            package["encrypted_aes_key"],
            validate=True
        )

        encrypted_data = base64.b64decode(
            package["encrypted_data"],
            validate=True
        )

        # Select RSA private key
        selected_key = hybrid_private_choice.get()

        if selected_key == "A":
            selected_private_key = private_key_A
        else:
            selected_private_key = private_key_B

        # Recover AES key using RSA
        file_aes_key = selected_private_key.decrypt(
            encrypted_aes_key,
            rsa_padding
        )

        # Recover original file using AES
        file_aes = AESGCM(file_aes_key)

        original_data = file_aes.decrypt(
            nonce,
            encrypted_data,
            None
        )

        # Use the original filename safely
        original_name = Path(
            package["filename"]
        ).name

        # Ask where to save recovered file
        output_path = filedialog.asksaveasfilename(
            title="Save Decrypted File",
            initialfile="decrypted_" + original_name
        )

        if not output_path:
            hybrid_update_status("Decryption cancelled.")
            return

        # Avoid overwriting the encrypted package
        if (
            Path(output_path).resolve()
            == Path(hybrid_encrypted_file).resolve()
        ):
            raise ValueError(
                "Choose a different output filename."
            )

        with open(output_path, "wb") as file:
            file.write(original_data)

        hybrid_update_status(
            f"SUCCESS: File decrypted using RSA Private Key {selected_key}"
        )

        messagebox.showinfo(
            "Decryption Successful",
            "Original file recovered successfully!"
        )

    except Exception:
        hybrid_update_status(
            "FAILED: Wrong private key or invalid encrypted file."
        )

        messagebox.showerror(
            "Decryption Failed",
            "Decryption failed.\n\n"
            "Possible reasons:\n"
            "- Incorrect RSA private key\n"
            "- Damaged encrypted file\n"
            "- Invalid CryptoLab file"
        )


# ===== HYBRID ENCRYPTION INTERFACE =====

ttk.Label(
    hybrid_tab,
    text="Hybrid File Encryption: AES-256-GCM + RSA-2048",
    font=("Segoe UI", 15, "bold")
).pack(pady=(5, 5))

ttk.Label(
    hybrid_tab,
    text="AES encrypts the file. RSA protects the AES key."
).pack(pady=5)


# ----- ENCRYPTION SECTION -----

ttk.Label(
    hybrid_tab,
    text="STEP 1: Encrypt a File",
    font=("Segoe UI", 12, "bold")
).pack(pady=(5, 3))

ttk.Button(
    hybrid_tab,
    text="Select Original File",
    command=hybrid_select_file
).pack(pady=5)

hybrid_file_label = ttk.Label(
    hybrid_tab,
    text="No file selected"
)
hybrid_file_label.pack(pady=5)

ttk.Label(
    hybrid_tab,
    text="Encrypt AES key with:"
).pack(pady=5)

ttk.Radiobutton(
    hybrid_tab,
    text="RSA Public Key A",
    variable=hybrid_public_choice,
    value="A"
).pack()

ttk.Radiobutton(
    hybrid_tab,
    text="RSA Public Key B",
    variable=hybrid_public_choice,
    value="B"
).pack()

ttk.Button(
    hybrid_tab,
    text="Encrypt File",
    command=hybrid_encrypt_file
).pack(pady=4)


# ----- DECRYPTION SECTION -----

ttk.Separator(
    hybrid_tab,
    orient="horizontal"
).pack(fill="x", padx=100, pady=4)

ttk.Label(
    hybrid_tab,
    text="STEP 2: Decrypt a File",
    font=("Segoe UI", 12, "bold")
).pack(pady=3)

ttk.Button(
    hybrid_tab,
    text="Select Encrypted File",
    command=hybrid_select_encrypted_file
).pack(pady=5)

hybrid_encrypted_label = ttk.Label(
    hybrid_tab,
    text="No encrypted file selected"
)
hybrid_encrypted_label.pack(pady=5)

ttk.Label(
    hybrid_tab,
    text="Decrypt AES key with:"
).pack(pady=5)

ttk.Radiobutton(
    hybrid_tab,
    text="RSA Private Key A",
    variable=hybrid_private_choice,
    value="A"
).pack()

ttk.Radiobutton(
    hybrid_tab,
    text="RSA Private Key B",
    variable=hybrid_private_choice,
    value="B"
).pack()

ttk.Button(
    hybrid_tab,
    text="Decrypt File",
    command=hybrid_decrypt_file
).pack(pady=4)


# ----- STATUS -----

hybrid_status = ttk.Label(
    hybrid_tab,
    text="Ready for hybrid file encryption.",
    font=("Segoe UI", 10, "bold")
)
hybrid_status.pack(pady=4)

# Run application
root.mainloop()
