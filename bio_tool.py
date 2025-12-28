import tkinter as tk
from tkinter import messagebox, filedialog
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# --- CONFIGURATION ---
COLORS = {
    "bg": "#1e1e2e",
    "fg": "#cdd6f4",
    "accent": "#89b4fa",
    "input_bg": "#313244",
    "btn_bg": "#45475a",
    "success": "#a6e3a1",
    "clear": "#f38ba8",
    "highlight": "#f9e2af"
}

# --- 1. BACKEND LOGIC ---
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
    allowed = set("ATCGN")
    return set(dna).issubset(allowed)

def calculate_gc(dna):
    if len(dna) == 0: return 0
    return ((dna.count('G') + dna.count('C')) / len(dna)) * 100

# --- 2. NEW FEATURES (File I/O & Graphs) ---

def load_fasta():
    """Opens a file dialog to load .fasta or .txt files"""
    file_path = filedialog.askopenfilename(filetypes=[("FASTA files", "*.fasta"), ("Text files", "*.txt")])
    if not file_path: return

    try:
        with open(file_path, "r") as f:
            content = f.read()
            
        # Basic FASTA parsing: Skip the first line if it starts with '>'
        lines = content.splitlines()
        sequence = ""
        for line in lines:
            if not line.startswith(">"):
                sequence += line.strip()
        
        # Put into text box
        txt_input.delete("1.0", tk.END)
        txt_input.insert(tk.END, sequence)
        messagebox.showinfo("Success", "Sequence loaded successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Could not read file: {e}")

def save_results():
    """Saves the Output to a text file"""
    rna_text = txt_rna.get("1.0", "end-1c")
    prot_text = txt_prot.get("1.0", "end-1c")
    
    if not rna_text or not prot_text:
        messagebox.showwarning("Warning", "No results to save. Run analysis first.")
        return

    file_path = filedialog.asksaveasfilename(defaultextension=".txt", 
                                             filetypes=[("Text files", "*.txt")])
    if not file_path: return

    with open(file_path, "w") as f:
        f.write("--- BIOSEQ ANALYZER RESULTS ---\n\n")
        f.write(f"mRNA Sequence:\n{rna_text}\n\n")
        f.write(f"Protein Sequence:\n{prot_text}\n")
    
    messagebox.showinfo("Saved", "Results saved successfully.")

def draw_chart(dna):
    """Draws a Matplotlib Pie Chart embedded in Tkinter"""
    # Clear previous chart if exists
    for widget in chart_frame.winfo_children():
        widget.destroy()

    # Calculate Nucleotide Counts
    counts = [dna.count('A'), dna.count('T'), dna.count('C'), dna.count('G')]
    labels = ['A', 'T', 'C', 'G']
    colors = ['#ff9999','#66b3ff','#99ff99','#ffcc99'] # Light Red, Blue, Green, Orange

    # Create the Figure
    fig = Figure(figsize=(5, 3), dpi=100, facecolor=COLORS["bg"])
    ax = fig.add_subplot(111)
    
    # Draw Pie Chart
    # autopct='%1.1f%%' adds the percentage text inside the slices
    ax.pie(counts, labels=labels, colors=colors, autopct='%1.1f%%', textprops={'color':"white"})
    ax.set_title("Nucleotide Distribution", color="white")

    # Embed in Tkinter
    canvas = FigureCanvasTkAgg(fig, master=chart_frame)
    canvas.draw()
    canvas.get_tk_widget().pack()

# --- 3. MAIN LOGIC ---

def process_sequence():
    raw_input = txt_input.get("1.0", "end-1c")
    dna = raw_input.upper().replace("\n", "").replace(" ", "").strip()
    
    if not dna: return
    if not validate_dna(dna):
        messagebox.showerror("Error", "Invalid DNA characters found.")
        return

    # Logic
    rna = dna.replace("T", "U")
    protein = ""
    for i in range(0, len(rna), 3):
        codon = rna[i:i+3]
        if len(codon) < 3: break
        aa = codon_table.get(codon, "?")
        if aa == "_": break
        protein += aa

    # UI Updates
    txt_rna.config(state=tk.NORMAL)
    txt_rna.delete("1.0", tk.END); txt_rna.insert(tk.END, rna)
    txt_rna.config(state=tk.DISABLED)

    txt_prot.config(state=tk.NORMAL)
    txt_prot.delete("1.0", tk.END); txt_prot.insert(tk.END, protein)
    txt_prot.config(state=tk.DISABLED)

    lbl_len.config(text=f"Length: {len(dna)} bp")
    lbl_gc.config(text=f"GC Content: {calculate_gc(dna):.2f}%")
    
    # Trigger Chart Drawing
    draw_chart(dna)

def clear_app():
    txt_input.delete("1.0", tk.END)
    txt_rna.config(state=tk.NORMAL); txt_rna.delete("1.0", tk.END); txt_rna.config(state=tk.DISABLED)
    txt_prot.config(state=tk.NORMAL); txt_prot.delete("1.0", tk.END); txt_prot.config(state=tk.DISABLED)
    lbl_len.config(text="Length: 0 bp")
    lbl_gc.config(text="GC Content: 0%")
    # Clear Chart
    for widget in chart_frame.winfo_children(): widget.destroy()

# --- 4. GUI LAYOUT ---

root = tk.Tk()
root.title("BioSeq Analyzer v2.0")
root.geometry("700x900") # Taller window for the graph
root.configure(bg=COLORS["bg"])

# Header
tk.Label(root, text="GENOMIC SEQUENCE ANALYZER PRO", font=("Verdana", 16, "bold"), bg=COLORS["bg"], fg=COLORS["accent"]).pack(pady=10)

# Input Frame
input_frame = tk.LabelFrame(root, text=" Input (Manual or FASTA) ", bg=COLORS["bg"], fg="white")
input_frame.pack(fill="x", padx=10)

# File Import Button (Small button inside Input Frame)
btn_import = tk.Button(input_frame, text="📂 Load FASTA File", command=load_fasta, bg=COLORS["btn_bg"], fg="white")
btn_import.pack(anchor="ne", padx=5, pady=2)

txt_input = tk.Text(input_frame, height=4, bg=COLORS["input_bg"], fg="white", insertbackground="white")
txt_input.pack(fill="x", padx=5, pady=5)

# Buttons
btn_frame = tk.Frame(root, bg=COLORS["bg"])
btn_frame.pack(pady=5)
tk.Button(btn_frame, text="RUN ANALYSIS", command=process_sequence, bg=COLORS["success"], font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)
tk.Button(btn_frame, text="RESET", command=clear_app, bg=COLORS["clear"]).pack(side=tk.LEFT, padx=5)
tk.Button(btn_frame, text="💾 Save Results", command=save_results, bg=COLORS["btn_bg"], fg="white").pack(side=tk.LEFT, padx=5)

# Stats
stats_frame = tk.Frame(root, bg=COLORS["input_bg"])
stats_frame.pack(fill="x", padx=10, pady=5)
lbl_len = tk.Label(stats_frame, text="Length: 0 bp", bg=COLORS["input_bg"], fg=COLORS["highlight"], font=("Consolas", 11, "bold"))
lbl_len.pack(side=tk.LEFT, expand=True)
lbl_gc = tk.Label(stats_frame, text="GC Content: 0%", bg=COLORS["input_bg"], fg=COLORS["highlight"], font=("Consolas", 11, "bold"))
lbl_gc.pack(side=tk.LEFT, expand=True)

# Output
output_frame = tk.LabelFrame(root, text=" Analysis Results ", bg=COLORS["bg"], fg="white")
output_frame.pack(fill="x", padx=10, pady=5)

tk.Label(output_frame, text="mRNA:", bg=COLORS["bg"], fg=COLORS["accent"]).pack(anchor="w")
txt_rna = tk.Text(output_frame, height=3, bg=COLORS["bg"], fg="#a6adc8", state=tk.DISABLED)
txt_rna.pack(fill="x")

tk.Label(output_frame, text="Protein:", bg=COLORS["bg"], fg=COLORS["accent"]).pack(anchor="w")
txt_prot = tk.Text(output_frame, height=3, bg=COLORS["bg"], fg="#f9e2af", state=tk.DISABLED)
txt_prot.pack(fill="x")

# Chart Area
chart_frame = tk.Frame(root, bg=COLORS["bg"])
chart_frame.pack(fill="both", expand=True, padx=10, pady=10)

root.mainloop()