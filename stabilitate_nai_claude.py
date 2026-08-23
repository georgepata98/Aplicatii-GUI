"""
Stabilitate NaI-LMRI
Conversie din C++ / FLTK in Python / tkinter.

Aplicatie pentru calculul stabilitatii unui detector NaI, pe baza
masuratorilor de fond si a unei surse etalon de 137Cs, la momentul
initial T0 (valori fixe, masurate in trecut) si la momentul curent T1
(introduse de utilizator).
"""

import math
import tkinter as tk
from tkinter import ttk


# ---------------------------------------------------------------------------
# Date fixe la T0 (identice cu cele din codul C++ original)
# ---------------------------------------------------------------------------
F0 = [4705.0, 4550.0, 4574.0, 4499.0, 4391.0, 4442.0, 4582.0, 4571.0, 4565.0, 4620.0]  # fond la t0
M0 = [9386.0, 9542.0, 9498.0, 9379.0, 9316.0, 9539.0, 9404.0, 9413.0, 9345.0, 9380.0]  # sursa la t0
T_F0 = 300  # timp de masurare fond t0 (s)
T_M0 = 60   # timp de masurare sursa t0 (s)

ACTIVITATE_0 = 3220.21     # activitatea sursei la T0 [Bq]
INC_ACTIVITATE_0 = 96.06   # incertitudinea activitatii la T0, k=2 [Bq]


# ---------------------------------------------------------------------------
# Functii de calcul statistic (identice cu avg()/stdev() din C++)
# ---------------------------------------------------------------------------
def avg(nums):
    """Media aritmetica."""
    return sum(nums) / len(nums)


def stdev(nums):
    """Abaterea standard individuala s_(n-1)."""
    m = avg(nums)
    s = sum((x - m) ** 2 for x in nums)
    return math.sqrt(s / (len(nums) - 1))


def fmt(x):
    """Formateaza un numar similar cu std::to_string (6 zecimale)."""
    return f"{x:.6f}"


class StabilitateNaiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Stabilitate NaI-LMRI")
        self.root.geometry("1150x700")

        # ------------------------------------------------------------------
        # Canvas + scrollbar, ca sa reproducem Fl_Scroll din original
        # ------------------------------------------------------------------
        outer = ttk.Frame(root)
        outer.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(outer, borderwidth=0, highlightthickness=0)
        vscroll = ttk.Scrollbar(outer, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vscroll.set)

        vscroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.content = ttk.Frame(self.canvas)
        self.content_id = self.canvas.create_window((0, 0), window=self.content, anchor="nw")

        self.content.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self._bind_mousewheel()

        # Dictionare care tin widgeturile Output (rezultate) pentru acces usor
        self.out = {}
        # Inputurile pentru fond/sursa la t1
        self.fond_t1_entries = []
        self.sursa_t1_entries = []

        self._build_header()
        self._build_t0_section()
        self._build_t0_results()
        self._build_t1_section()
        self._build_t1_results()
        self._build_footer()

    # ------------------------------------------------------------------
    # Scroll helpers
    # ------------------------------------------------------------------
    def _on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.content_id, width=event.width)

    def _bind_mousewheel(self):
        def _on_mousewheel(event):
            delta = -1 * int(event.delta / 120) if event.delta else 0
            self.canvas.yview_scroll(delta, "units")

        # Windows/macOS
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)
        # Linux
        self.canvas.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

    # ------------------------------------------------------------------
    # Construire interfata
    # ------------------------------------------------------------------
    def _build_header(self):
        frame = ttk.Frame(self.content, padding=10)
        frame.pack(fill="x")

        blue = {"foreground": "blue"}

        row = ttk.Frame(frame)
        row.pack(anchor="w", pady=4)
        ttk.Label(row, text="Data masurarii stabilitatii: ", **blue).pack(side="left")
        self.data_masurare = ttk.Entry(row, width=15)
        self.data_masurare.pack(side="left")

        ttk.Label(frame, text="Sursa etalon: 137Cs SEG7-508, punctiforma", **blue).pack(anchor="w", pady=4)
        ttk.Label(
            frame,
            text="Activitatea la T0(23.10.2025): 3220 +/- 96 (k=2) [Bq]",
            **blue,
        ).pack(anchor="w", pady=4)

    def _build_t0_section(self):
        frame = ttk.Frame(self.content, padding=10)
        frame.pack(fill="x")

        # ---- Fond la T0 (coloana stanga) ----
        left = ttk.LabelFrame(frame, text="Fondul la T0:")
        left.grid(row=0, column=0, sticky="nw", padx=10)
        for i, val in enumerate(F0):
            ttk.Label(left, text=fmt(val), width=12, anchor="center", relief="groove").grid(
                row=i, column=0, padx=2, pady=1
            )

        # ---- Sursa la T0 (coloana dreapta) ----
        right = ttk.LabelFrame(frame, text="Sursa la T0:")
        right.grid(row=0, column=1, sticky="nw", padx=60)
        for i, val in enumerate(M0):
            ttk.Label(right, text=fmt(val), width=12, anchor="center", relief="groove").grid(
                row=i, column=0, padx=2, pady=1
            )

    def _add_result_row(self, parent, row, label_text, key, extra_text=None):
        """Adauga un rand 'eticheta: [rezultat]' intr-un grid, si retine Entry-ul rezultat in self.out[key]."""
        ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky="w", pady=2)
        var = tk.StringVar()
        entry = ttk.Entry(parent, textvariable=var, state="readonly", width=14)
        entry.grid(row=row, column=1, sticky="w", pady=2, padx=4)
        self.out[key] = var
        if extra_text is not None:
            ttk.Label(parent, text=extra_text).grid(row=row, column=2, sticky="w", padx=6)

    def _build_t0_results(self):
        frame = ttk.Frame(self.content, padding=10)
        frame.pack(fill="x")

        # ==== 1. Rezultate fond la T0 ====
        left = ttk.LabelFrame(frame, text="Rezultate fond la T0")
        left.grid(row=0, column=0, sticky="nw", padx=10, pady=6)
        self._add_result_row(left, 0, "Media fond: ", "medie_fond_t0")
        self._add_result_row(left, 1, "Abaterea s_(n-1): ", "s_individual_fond_t0")
        self._add_result_row(left, 2, "Abaterea medie s_(n): ", "s_mediu_fond_t0")
        ttk.Label(left, text="Timp de masurare: 300 s").grid(row=3, column=0, sticky="w", pady=2)
        self._add_result_row(left, 4, "Rata fond (imp./s): ", "rata_fond_t0")
        self._add_result_row(left, 5, "s_(n) procentual %: ", "s_mediu_procentual_fond_t0")

        # ==== 2. Rezultate sursa la T0 ====
        right = ttk.LabelFrame(frame, text="Rezultate sursa la T0")
        right.grid(row=0, column=1, sticky="nw", padx=60, pady=6)
        self._add_result_row(right, 0, "Media sursa: ", "medie_sursa_t0")
        self._add_result_row(right, 1, "Abaterea s_(n-1): ", "s_individual_sursa_t0")
        self._add_result_row(right, 2, "Abaterea medie s_(n): ", "s_mediu_sursa_t0")
        ttk.Label(right, text="Timp de masurare: 60 s").grid(row=3, column=0, sticky="w", pady=2)
        self._add_result_row(right, 4, "Rata sursa (imp./s): ", "rata_sursa_t0")
        self._add_result_row(right, 5, "s_(n) procentual %: ", "s_mediu_procentual_sursa_t0")
        self._add_result_row(right, 6, "u_fond procentual %: ", "u_fond_t0")

    def _build_t1_section(self):
        frame = ttk.Frame(self.content, padding=10)
        frame.pack(fill="x")

        # ---- Fond la T1 (input-uri) ----
        left = ttk.LabelFrame(frame, text="Fondul la T1:")
        left.grid(row=0, column=0, sticky="nw", padx=10)
        for i in range(10):
            e = ttk.Entry(left, width=12)
            e.grid(row=i, column=0, padx=2, pady=1)
            self.fond_t1_entries.append(e)

        # ---- Sursa la T1 (input-uri) ----
        right = ttk.LabelFrame(frame, text="Sursa la T1:")
        right.grid(row=0, column=1, sticky="nw", padx=60)
        for i in range(10):
            e = ttk.Entry(right, width=12)
            e.grid(row=i, column=0, padx=2, pady=1)
            self.sursa_t1_entries.append(e)

    def _build_t1_results(self):
        frame = ttk.Frame(self.content, padding=10)
        frame.pack(fill="x")

        # ==== 3. Rezultate fond la T1 ====
        left = ttk.LabelFrame(frame, text="Rezultate fond la T1")
        left.grid(row=0, column=0, sticky="nw", padx=10, pady=6)
        self._add_result_row(left, 0, "Media fond: ", "medie_fond_t1")
        self._add_result_row(left, 1, "Abaterea s_(n-1): ", "s_individual_fond_t1")
        self._add_result_row(left, 2, "Abaterea medie s_(n): ", "s_mediu_fond_t1")

        ttk.Label(left, text="Timp de masurare (sec.): ").grid(row=3, column=0, sticky="w", pady=2)
        self.timp_fond_t1 = ttk.Entry(left, width=14)
        self.timp_fond_t1.grid(row=3, column=1, sticky="w", pady=2, padx=4)

        self._add_result_row(left, 4, "Rata fond (imp./s): ", "rata_fond_t1")
        self._add_result_row(left, 5, "s_(n) procentual %: ", "s_mediu_procentual_fond_t1")

        # ==== 4. Rezultate sursa la T1 ====
        right = ttk.LabelFrame(frame, text="Rezultate sursa la T1")
        right.grid(row=0, column=1, sticky="nw", padx=60, pady=6)
        self._add_result_row(right, 0, "Media sursa: ", "medie_sursa_t1")
        self._add_result_row(right, 1, "Abaterea s_(n-1): ", "s_individual_sursa_t1")
        self._add_result_row(right, 2, "Abaterea medie s_(n): ", "s_mediu_sursa_t1")

        ttk.Label(right, text="Timp de masurare (sec.): ").grid(row=3, column=0, sticky="w", pady=2)
        self.timp_sursa_t1 = ttk.Entry(right, width=14)
        self.timp_sursa_t1.grid(row=3, column=1, sticky="w", pady=2, padx=4)

        self._add_result_row(right, 4, "Rata sursa (imp./s): ", "rata_sursa_t1")
        self._add_result_row(right, 5, "s_(n) procentual %: ", "s_mediu_procentual_sursa_t1")
        self._add_result_row(right, 6, "u_fond procentual %: ", "u_fond_t1")

    def _build_footer(self):
        frame = ttk.Frame(self.content, padding=10)
        frame.pack(fill="x")

        row = ttk.Frame(frame)
        row.pack(anchor="w", pady=6)
        ttk.Label(row, text="Activitatea care se trece in NaI.csv: ").pack(side="left")

        self.activitate_var = tk.StringVar()
        activitate_entry = tk.Entry(
            row, textvariable=self.activitate_var, state="readonly", width=14, readonlybackground="yellow"
        )
        activitate_entry.pack(side="left", padx=4)

        ttk.Label(row, text=" +/- ").pack(side="left")

        self.inc_activitate_var = tk.StringVar()
        inc_entry = tk.Entry(
            row, textvariable=self.inc_activitate_var, state="readonly", width=14, readonlybackground="yellow"
        )
        inc_entry.pack(side="left", padx=4)

        ttk.Label(row, text=" (k=2) [Bq]").pack(side="left")

        btn = ttk.Button(frame, text="CALCULEAZA", command=self.calculate)
        btn.pack(anchor="w", pady=10)

        self.warning_var = tk.StringVar()
        ttk.Label(frame, textvariable=self.warning_var, foreground="red").pack(anchor="w")

    # ------------------------------------------------------------------
    # Logica de calcul (echivalenta functiei calculate() din C++)
    # ------------------------------------------------------------------
    def calculate(self):
        self.warning_var.set("")
        aux_warning = 0

        # Data masuratorii (doar verificam ca e completata, e string)
        data_masuratorii = self.data_masurare.get()
        if data_masuratorii.strip() != "":
            aux_warning += 1

        # ---- Calcule fond si sursa la T0 (folosind valorile fixe) ----
        f_med0 = avg(F0)
        f_snindiv0 = stdev(F0)
        f_snmed0 = stdev(F0) / math.sqrt(10)
        f_r0 = f_med0 / T_F0
        f_snproc0 = f_snmed0 / f_med0

        m_med0 = avg(M0)
        m_snindiv0 = stdev(M0)
        m_snmed0 = stdev(M0) / math.sqrt(10)
        m_r0 = m_med0 / T_M0
        m_snproc0 = m_snmed0 / m_med0
        m_ufond0 = (f_r0 / (m_r0 - f_r0)) * f_snproc0

        # ---- Citire input-uri fond si sursa la T1 ----
        f1 = [0.0] * 10
        m1 = [0.0] * 10
        for i in range(10):
            aux_f1 = self.fond_t1_entries[i].get()
            aux_m1 = self.sursa_t1_entries[i].get()
            if aux_f1.strip() != "":
                try:
                    f1[i] = float(aux_f1)
                    aux_warning += 1
                except ValueError:
                    pass
            if aux_m1.strip() != "":
                try:
                    m1[i] = float(aux_m1)
                    aux_warning += 1
                except ValueError:
                    pass

        aux_t_f1 = self.timp_fond_t1.get()
        aux_t_m1 = self.timp_sursa_t1.get()
        t_f1 = t_m1 = None
        if aux_t_f1.strip() != "":
            try:
                t_f1 = int(float(aux_t_f1))
                aux_warning += 1
            except ValueError:
                pass
        if aux_t_m1.strip() != "":
            try:
                t_m1 = int(float(aux_t_m1))
                aux_warning += 1
            except ValueError:
                pass

        # Daca toate cele 23 de campuri sunt completate, se fac calculele
        if aux_warning == 23:
            # ---- Calcule fond la T1 ----
            f_med1 = avg(f1)
            f_snindiv1 = stdev(f1)
            f_snmed1 = stdev(f1) / math.sqrt(10)
            f_r1 = f_med1 / t_f1
            f_snproc1 = f_snmed1 / f_med1

            # ---- Calcule sursa la T1 ----
            m_med1 = avg(m1)
            m_snindiv1 = stdev(m1)
            m_snmed1 = stdev(m1) / math.sqrt(10)
            m_r1 = m_med1 / t_m1
            m_snproc1 = m_snmed1 / m_med1
            m_ufond1 = (f_r1 / (m_r1 - f_r1)) * f_snproc1

            # ---- Activitatea care se trece in NaI.csv ----
            activitate1 = (
                (m_r1 / (1 - 0.00001 * m_r1) - f_r1) * ACTIVITATE_0
            ) / (m_r0 / (1 - 0.00001 * m_r0) - f_r0)

            inc_activitate1 = activitate1 * 2 * math.sqrt(
                ((INC_ACTIVITATE_0 / ACTIVITATE_0) / 2) ** 2
                + m_snproc1 ** 2
                + m_ufond1 ** 2
                + m_snproc0 ** 2
                + m_ufond0 ** 2
            )

            # ---- Completare campuri rezultat ----
            self.out["medie_fond_t0"].set(fmt(f_med0))
            self.out["s_individual_fond_t0"].set(fmt(f_snindiv0))
            self.out["s_mediu_fond_t0"].set(fmt(f_snmed0))
            self.out["s_mediu_procentual_fond_t0"].set(fmt(f_snproc0))
            self.out["rata_fond_t0"].set(fmt(f_r0))

            self.out["medie_sursa_t0"].set(fmt(m_med0))
            self.out["s_individual_sursa_t0"].set(fmt(m_snindiv0))
            self.out["s_mediu_sursa_t0"].set(fmt(m_snmed0))
            self.out["s_mediu_procentual_sursa_t0"].set(fmt(m_snproc0))
            self.out["rata_sursa_t0"].set(fmt(m_r0))
            self.out["u_fond_t0"].set(fmt(m_ufond0))

            self.out["medie_fond_t1"].set(fmt(f_med1))
            self.out["s_individual_fond_t1"].set(fmt(f_snindiv1))
            self.out["s_mediu_fond_t1"].set(fmt(f_snmed1))
            self.out["s_mediu_procentual_fond_t1"].set(fmt(f_snproc1))
            self.out["rata_fond_t1"].set(fmt(f_r1))

            self.out["medie_sursa_t1"].set(fmt(m_med1))
            self.out["s_individual_sursa_t1"].set(fmt(m_snindiv1))
            self.out["s_mediu_sursa_t1"].set(fmt(m_snmed1))
            self.out["s_mediu_procentual_sursa_t1"].set(fmt(m_snproc1))
            self.out["rata_sursa_t1"].set(fmt(m_r1))
            self.out["u_fond_t1"].set(fmt(m_ufond1))

            self.activitate_var.set(fmt(activitate1))
            self.inc_activitate_var.set(fmt(inc_activitate1))
        else:
            self.warning_var.set("COMPLETATI TOATE CAMPURILE !!")


def main():
    root = tk.Tk()
    app = StabilitateNaiApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()