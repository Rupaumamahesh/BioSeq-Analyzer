import tkinter as tk
from tkinter import messagebox

# --- CONFIGURATION (The Scientific Theme) ---
# Dark mode color palette similar to VS Code or PyMOL
COLORS = {
    "bg": "#1e1e2e",        # Dark Background
    "fg": "#cdd6f4",        # Soft White Text
    "accent": "#89b4fa",    # Light Blue Headers
    "input_bg": "#313244",  # Darker Input Box
    "success": "#a6e3a1",   # Green Button
    "clear": "#f38ba8",     # Red Button
    "highlight": "#f9e2af"  # Yellow for stats
}

# --- 1. BACKEND LOGIC (Bioinformatics) ---

codon_table = {
    'AUA':'I', 'AUC':'I', 'AUU':'I', 'AUG':'M',
    'ACA':'T', 'ACC':'T', 'ACG':'T', 'ACU':'T',
    'AAC':'N', 'AAU':'N', 'AAA':'K', 'AAG':'K',
    'AGC':'S', 'AGU':'S', 'AGA':'R', 'AGG':'R',
    'CUA':'L', 'CUC':'L', 'CUG':'L', 'CUU':'L',
    'CCA':'P', 'CCC':'P', 'CCG':'P', 'CCU':'P',
    'CAC':'H', 'CAU':'H', 'CAA':'Q', 'CAG':'Q',
    'CGA':'R', 'CGC':'R', 'CGG':'R', 'CGU':'R',
    'GUA':'V', 'GUC':'V', 'GUG':'V', 'GUU':'V',
    'GCA':'A', 'GCC':'A', 'GCG':'A', 'GCU':'A',
    'GAC':'D', 'GAU':'D', 'GAA':'E', 'GAG':'E',
    'GGA':'G', 'GGC':'G', 'GGG':'G', 'GGU':'G',
    'UCA':'S', 'UCC':'S', 'UCG':'S', 'UCU':'S',
    'UUC':'F', 'UUU':'F', 'UUA':'L', 'UUG':'L',
    'UAC':'Y', 'UAU':'Y', 'UAA':'_', 'UAG':'_',
    'UGC':'C', 'UGU':'C', 'UGA':'_', 'UGG':'W',
}

def validate_dna(dna):
    """Ensures input only contains A, T, C, G, N."""
    allowed = set("ATCGN")
    return set(dna).issubset(allowed)

def calculate_gc(dna):
    """Calculates GC Content % (Important for PCR stability)."""
    if len(dna) == 0: return 0
    g_count = dna.count('G')
    c_count = dna.count('C')
    return ((g_count + c_count) / len(dna)) * 100

def process_sequence():
    raw_input = txt_input.get("1.0", "end-1c")
    # Clean: uppercase and remove newlines/spaces
    dna = raw_input.upper().replace("\n", "").replace(" ", "").strip()
    
    if not dna:
        messagebox.showwarning("Empty Input", "Please enter a DNA sequence.")
        return

    if not validate_dna(dna):
        messagebox.showerror("Invalid DNA", "Sequence contains invalid characters.\nOnly A, T, C, G, and N are allowed.")
        return

    # 1. TRANSCRIPTION
    rna = dna.replace("T", "U")

    # 2. TRANSLATION
    protein = ""
    for i in range(0, len(rna), 3):
        codon = rna[i:i+3]
        if len(codon) < 3: break
        aa = codon_table.get(codon, "?")
        if aa == "_": break # Stop Codon logic
        protein += aa

    # 3. STATS
    gc_percent = calculate_gc(dna)
    length_bp = len(dna)

    # --- UPDATE UI ---
    
    # Enable boxes to write
    txt_rna.config(state=tk.NORMAL)
    txt_prot.config(state=tk.NORMAL)
    
    # Clear and Write
    txt_rna.delete("1.0", tk.END)
    txt_rna.insert(tk.END, rna)
    
    txt_prot.delete("1.0", tk.END)
    txt_prot.insert(tk.END, protein)
    
    # Disable boxes (Read Only)
    txt_rna.config(state=tk.DISABLED)
    txt_prot.config(state=tk.DISABLED)

    # Update Stats Labels
    lbl_len.config(text=f"Length: {length_bp} bp")
    lbl_gc.config(text=f"GC Content: {gc_percent:.2f}%")

def clear_app():
    txt_input.delete("1.0", tk.END)
    
    txt_rna.config(state=tk.NORMAL)
    txt_prot.config(state=tk.NORMAL)
    txt_rna.delete("1.0", tk.END)
    txt_prot.delete("1.0", tk.END)
    txt_rna.config(state=tk.DISABLED)
    txt_prot.config(state=tk.DISABLED)
    
    lbl_len.config(text="Length: 0 bp")
    lbl_gc.config(text="GC Content: 0%")

# --- 2. GUI SETUP (Frontend) ---

root = tk.Tk()
root.title("BioSeq Analyzer Pro")
root.geometry("600x750")
root.configure(bg=COLORS["bg"])

# --- HEADER ---
header_frame = tk.Frame(root, bg=COLORS["bg"], pady=20)
header_frame.pack(fill="x")

tk.Label(header_frame, text="GENOMIC SEQUENCE ANALYZER", 
         font=("Verdana", 16, "bold"), bg=COLORS["bg"], fg=COLORS["accent"]).pack()
tk.Label(header_frame, text="Transcription | Translation | Statistics", 
         font=("Arial", 10, "italic"), bg=COLORS["bg"], fg="gray").pack()

# --- INPUT SECTION ---
input_frame = tk.LabelFrame(root, text=" Input: DNA Coding Strand (5' -> 3') ", 
                            bg=COLORS["bg"], fg=COLORS["fg"], font=("Arial", 10, "bold"), padx=15, pady=15)
input_frame.pack(fill="x", padx=20, pady=10)

txt_input = tk.Text(input_frame, height=4, bg=COLORS["input_bg"], fg="white", 
                    insertbackground="white", borderwidth=0, font=("Consolas", 11))
txt_input.pack(fill="x")

# --- ACTION BUTTONS ---
btn_frame = tk.Frame(root, bg=COLORS["bg"], pady=5)
btn_frame.pack()

btn_run = tk.Button(btn_frame, text="ANALYZE SEQUENCE", command=process_sequence,
                    bg=COLORS["success"], fg="#1e1e2e", font=("Arial", 11, "bold"), 
                    padx=20, pady=5, borderwidth=0, cursor="hand2")
btn_run.pack(side=tk.LEFT, padx=10)

btn_clr = tk.Button(btn_frame, text="RESET", command=clear_app,
                    bg=COLORS["clear"], fg="#1e1e2e", font=("Arial", 11, "bold"), 
                    padx=20, pady=5, borderwidth=0, cursor="hand2")
btn_clr.pack(side=tk.LEFT, padx=10)

# --- STATS PANEL (New Feature) ---
stats_frame = tk.Frame(root, bg=COLORS["input_bg"], pady=10)
stats_frame.pack(fill="x", padx=20, pady=10)

lbl_len = tk.Label(stats_frame, text="Length: 0 bp", bg=COLORS["input_bg"], 
                   fg=COLORS["highlight"], font=("Consolas", 12, "bold"))
lbl_len.pack(side=tk.LEFT, expand=True)

lbl_gc = tk.Label(stats_frame, text="GC Content: 0%", bg=COLORS["input_bg"], 
                  fg=COLORS["highlight"], font=("Consolas", 12, "bold"))
lbl_gc.pack(side=tk.LEFT, expand=True)

# --- OUTPUT SECTION ---
output_frame = tk.LabelFrame(root, text=" Results ", 
                             bg=COLORS["bg"], fg=COLORS["fg"], font=("Arial", 10, "bold"), padx=15, pady=15)
output_frame.pack(fill="both", expand=True, padx=20, pady=10)

# RNA
tk.Label(output_frame, text="mRNA Sequence:", bg=COLORS["bg"], fg=COLORS["accent"], anchor="w").pack(fill="x")
txt_rna = tk.Text(output_frame, height=3, bg=COLORS["bg"], fg="#a6adc8", 
                  state=tk.DISABLED, borderwidth=1, relief="flat", font=("Consolas", 10))
txt_rna.pack(fill="x", pady=(0, 10))

# Protein
tk.Label(output_frame, text="Peptide Chain (Amino Acids):", bg=COLORS["bg"], fg=COLORS["accent"], anchor="w").pack(fill="x")
txt_prot = tk.Text(output_frame, height=3, bg=COLORS["bg"], fg="#f9e2af", 
                   state=tk.DISABLED, borderwidth=1, relief="flat", font=("Consolas", 10))
txt_prot.pack(fill="x")

# --- FOOTER ---
tk.Label(root, text="© 2025 BioComp Module v1.0", bg=COLORS["bg"], fg="#585b70", font=("Arial", 8)).pack(pady=10)

root.mainloop()