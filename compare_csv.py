#!/usr/bin/env python3
"""
compare_csv_gui.py — Compară două fișiere CSV rând cu rând, coloană cu coloană.
Dependențe: pandas, tkinter (inclus în Python standard)
Instalare:  pip install pandas
Rulare:     python compare_csv_gui.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import os


# ─────────────────────────────────────────────────────────────────────────────
# Citire CSV
# ─────────────────────────────────────────────────────────────────────────────

def citeste_csv(cale: str, separator: str) -> pd.DataFrame:
    df = pd.read_csv(
        cale,
        sep=separator,
        dtype=str,
        comment='#',
        encoding='utf-8-sig',
        engine='python'
    )
    df.columns = df.columns.str.strip().str.replace('\ufeff', '', regex=False)
    return df


def coloane_comune(df1: pd.DataFrame, df2: pd.DataFrame) -> list:
    return [col for col in df1.columns if col in df2.columns]


# ─────────────────────────────────────────────────────────────────────────────
# Comparare rând cu rând
# ─────────────────────────────────────────────────────────────────────────────

def compara(df1: pd.DataFrame, df2: pd.DataFrame, cols: list) -> pd.DataFrame:
    n = min(len(df1), len(df2))
    d1 = df1[cols].head(n).reset_index(drop=True)
    d2 = df2[cols].head(n).reset_index(drop=True)

    rezultat = pd.DataFrame()
    rezultat["rand"] = range(1, n + 1)

    for col in cols:
        v1 = d1[col].fillna("").str.strip()
        v2 = d2[col].fillna("").str.strip()
        rezultat[f"{col}_F1"]      = v1
        rezultat[f"{col}_F2"]      = v2
        rezultat[f"{col}_identic"] = (v1 == v2)

    return rezultat


# ─────────────────────────────────────────────────────────────────────────────
# GUI
# ─────────────────────────────────────────────────────────────────────────────

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Comparare CSV")
        self.geometry("1150x750")
        self.minsize(900, 600)
        self.configure(bg="#1e1e2e")

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame",    background="#1e1e2e")
        style.configure("TLabel",    background="#1e1e2e", foreground="#cdd6f4", font=("Consolas", 10))
        style.configure("TButton",   background="#313244", foreground="#cdd6f4", font=("Consolas", 10), borderwidth=0)
        style.map("TButton",         background=[("active", "#45475a")])
        style.configure("Accent.TButton", background="#89b4fa", foreground="#1e1e2e", font=("Consolas", 10, "bold"))
        style.map("Accent.TButton",  background=[("active", "#b4befe")])
        style.configure("TCombobox", fieldbackground="#313244", background="#313244",
                         foreground="#cdd6f4", font=("Consolas", 10))
        style.configure("Treeview",  background="#181825", foreground="#cdd6f4",
                         fieldbackground="#181825", font=("Consolas", 9), rowheight=22)
        style.configure("Treeview.Heading", background="#313244", foreground="#89b4fa",
                         font=("Consolas", 9, "bold"))
        style.map("Treeview",        background=[("selected", "#45475a")])

        self.df1      = None
        self.df2      = None
        self.rezultat = None

        self._build_ui()

    # ── Construcție UI ────────────────────────────────────────────────────────

    def _build_ui(self):
        pad = dict(padx=12, pady=6)

        # Header
        hdr = ttk.Frame(self)
        hdr.pack(fill="x", padx=16, pady=(16, 4))
        ttk.Label(hdr, text="◈  COMPARARE CSV — rând cu rând",
                  font=("Consolas", 14, "bold"), foreground="#89b4fa").pack(side="left")

        # Selectare fișiere
        fisiere_frame = ttk.Frame(self)
        fisiere_frame.pack(fill="x", padx=16, pady=4)
        self._fisier_row(fisiere_frame, "Fișier 1:", 0)
        self._fisier_row(fisiere_frame, "Fișier 2:", 1)

        # Opțiuni
        opt = ttk.Frame(self)
        opt.pack(fill="x", padx=16, pady=4)

        ttk.Label(opt, text="Separator:").grid(row=0, column=0, sticky="w", **pad)
        self.sep_var = tk.StringVar(value=",")
        ttk.Combobox(opt, textvariable=self.sep_var, width=6,
                     values=[",", ";", "\\t", "|"], state="readonly").grid(row=0, column=1, sticky="w", **pad)

        ttk.Label(opt, text="Coloane de comparat:").grid(row=0, column=2, sticky="w", **pad)
        cols_frame = ttk.Frame(opt)
        cols_frame.grid(row=0, column=3, sticky="w", **pad)
        self.cols_listbox = tk.Listbox(cols_frame, selectmode="multiple",
                                        bg="#313244", fg="#cdd6f4",
                                        selectbackground="#89b4fa", selectforeground="#1e1e2e",
                                        font=("Consolas", 9), height=4, width=30,
                                        exportselection=False)
        self.cols_listbox.pack(side="left")
        sb = ttk.Scrollbar(cols_frame, orient="vertical", command=self.cols_listbox.yview)
        sb.pack(side="right", fill="y")
        self.cols_listbox.configure(yscrollcommand=sb.set)

        # Butoane
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", padx=16, pady=6)
        ttk.Button(btn_frame, text="⟳  Încarcă fișierele",
                   command=self._incarca).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="▶  Compară",
                   command=self._compara, style="Accent.TButton").pack(side="left", padx=4)
        ttk.Button(btn_frame, text="💾  Salvează rezultat",
                   command=self._salveaza).pack(side="left", padx=4)

        # Sumar
        self.sumar_var = tk.StringVar(value="Selectează fișierele și apasă 'Încarcă'.")
        ttk.Label(self, textvariable=self.sumar_var,
                  font=("Consolas", 10), foreground="#a6e3a1",
                  wraplength=1100, justify="left").pack(fill="x", padx=16, pady=2)

        # Filtrare
        filtru_frame = ttk.Frame(self)
        filtru_frame.pack(fill="x", padx=16, pady=2)
        ttk.Label(filtru_frame, text="Afișează:").pack(side="left", padx=4)
        self.filtru_var = tk.StringVar(value="toate")
        for val, txt in [("toate", "Toate rândurile"), ("dif", "Doar diferențe"), ("ok", "Doar identice")]:
            ttk.Radiobutton(filtru_frame, text=txt, variable=self.filtru_var,
                            value=val, command=self._aplica_filtru,
                            style="TLabel").pack(side="left", padx=8)

        # Tabel
        tbl_frame = ttk.Frame(self)
        tbl_frame.pack(fill="both", expand=True, padx=16, pady=(4, 16))
        self.tree = ttk.Treeview(tbl_frame, show="headings")
        vsb = ttk.Scrollbar(tbl_frame, orient="vertical",   command=self.tree.yview)
        hsb = ttk.Scrollbar(tbl_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        hsb.pack(side="bottom", fill="x")
        vsb.pack(side="right",  fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.tag_configure("dif", background="#45213a", foreground="#f38ba8")
        self.tree.tag_configure("ok",  background="#1e2e1e", foreground="#a6e3a1")

    def _fisier_row(self, parent, label, idx):
        pad = dict(padx=8, pady=4)
        ttk.Label(parent, text=label, width=10).grid(row=idx, column=0, sticky="w", **pad)
        var = tk.StringVar()
        setattr(self, f"cale{idx+1}_var", var)
        ttk.Entry(parent, textvariable=var, width=70,
                  font=("Consolas", 9)).grid(row=idx, column=1, sticky="ew", **pad)
        parent.columnconfigure(1, weight=1)
        ttk.Button(parent, text="Browse…",
                   command=lambda v=var: self._browse(v)).grid(row=idx, column=2, **pad)

    # ── Acțiuni ──────────────────────────────────────────────────────────────

    def _browse(self, var):
        path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if path:
            var.set(path)

    def _get_sep(self):
        s = self.sep_var.get()
        return "\t" if s == "\\t" else s

    def _incarca(self):
        c1 = self.cale1_var.get().strip()
        c2 = self.cale2_var.get().strip()
        if not c1 or not c2:
            messagebox.showwarning("Atenție", "Selectează ambele fișiere CSV.")
            return
        sep = self._get_sep()
        try:
            self.df1 = citeste_csv(c1, sep)
            self.df2 = citeste_csv(c2, sep)
        except Exception as e:
            messagebox.showerror("Eroare la citire", str(e))
            return

        cols = coloane_comune(self.df1, self.df2)
        if not cols:
            messagebox.showerror("Eroare", "Fișierele nu au nicio coloană comună.")
            return

        self.cols_listbox.delete(0, "end")
        for c in cols:
            self.cols_listbox.insert("end", c)
        self.cols_listbox.select_set(0, "end")

        self.sumar_var.set(
            f"✓ F1: {os.path.basename(c1)} ({len(self.df1)} rânduri, {len(self.df1.columns)} col.)  |  "
            f"F2: {os.path.basename(c2)} ({len(self.df2)} rânduri, {len(self.df2.columns)} col.)  |  "
            f"Coloane comune: {len(cols)}  —  selectează coloanele și apasă 'Compară'."
        )

    def _compara(self):
        if self.df1 is None or self.df2 is None:
            messagebox.showwarning("Atenție", "Încarcă mai întâi fișierele.")
            return

        sel_idx = self.cols_listbox.curselection()
        if not sel_idx:
            messagebox.showwarning("Atenție", "Selectează cel puțin o coloană.")
            return
        cols_sel = [self.cols_listbox.get(i) for i in sel_idx]

        n_total  = min(len(self.df1), len(self.df2))
        n_extra1 = max(0, len(self.df1) - n_total)
        n_extra2 = max(0, len(self.df2) - n_total)

        try:
            self.rezultat = compara(self.df1, self.df2, cols_sel)
        except Exception as e:
            messagebox.showerror("Eroare la comparare", str(e))
            return

        flag_cols   = [f"{c}_identic" for c in cols_sel]
        total_dif   = 0
        detalii     = []
        for col in cols_sel:
            flag  = f"{col}_identic"
            n_dif = int((~self.rezultat[flag]).sum())
            total_dif += n_dif
            detalii.append(f"{col}:{n_dif}dif" if n_dif else f"{col}:✓")

        status = "✅ Toate identice" if total_dif == 0 else f"⚠️ {total_dif} diferențe"
        self.sumar_var.set(
            f"Rânduri comparate: {n_total}  |  Doar în F1: {n_extra1}  |  Doar în F2: {n_extra2}  |  "
            f"{status}  →  {', '.join(detalii)}"
        )

        self._flag_cols = flag_cols
        self._populeaza_tabel(cols_sel, flag_cols, filtru="toate")

    def _aplica_filtru(self):
        if self.rezultat is None:
            return
        cols_sel   = [self.cols_listbox.get(i) for i in self.cols_listbox.curselection()]
        flag_cols  = [f"{c}_identic" for c in cols_sel]
        self._populeaza_tabel(cols_sel, flag_cols, filtru=self.filtru_var.get())

    def _populeaza_tabel(self, cols_sel, flag_cols, filtru="toate"):
        for item in self.tree.get_children():
            self.tree.delete(item)

        df = self.rezultat.copy()

        # Filtrare
        if filtru == "dif":
            mask = df[flag_cols].apply(lambda r: (~r).any(), axis=1)
            df   = df[mask]
        elif filtru == "ok":
            mask = df[flag_cols].apply(lambda r: r.all(), axis=1)
            df   = df[mask]

        cols_afisat = [c for c in df.columns if not c.endswith("_identic")]
        self.tree["columns"] = cols_afisat
        for col in cols_afisat:
            self.tree.heading(col, text=col)
            w = 60 if col == "rand" else 130
            self.tree.column(col, width=w, anchor="center", stretch=True)

        for _, row in df.iterrows():
            vals    = [row[c] for c in cols_afisat]
            are_dif = any(not row[f] for f in flag_cols if f in row)
            tag     = "dif" if are_dif else "ok"
            self.tree.insert("", "end", values=vals, tags=(tag,))

    def _salveaza(self):
        if self.rezultat is None:
            messagebox.showwarning("Atenție", "Nu există rezultate de salvat.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile="rezultat_comparare.csv"
        )
        if path:
            self.rezultat.to_csv(path, index=False)
            messagebox.showinfo("Salvat", f"Raportul salvat în:\n{path}")


# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = App()
    app.mainloop()