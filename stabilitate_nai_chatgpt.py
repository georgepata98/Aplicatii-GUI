import tkinter as tk
from tkinter import ttk, messagebox
import math


# ============================================================
# DATE FIXE / MASURATORI LA T0
# ============================================================

FOND_T0 = [4705.0, 4550.0, 4574.0, 4499.0, 4391.0,
           4442.0, 4582.0, 4571.0, 4565.0, 4620.0]

SURSA_T0 = [9386.0, 9542.0, 9498.0, 9379.0, 9316.0,
            9539.0, 9404.0, 9413.0, 9345.0, 9380.0]

T_FOND_T0 = 300
T_SURSA_T0 = 60

ACTIVITATE_T0 = 3220.21
INC_ACTIVITATE_T0 = 96.06


# ============================================================
# FUNCTII DE CALCUL
# ============================================================

def avg(nums):
    """Media aritmetica pentru 10 valori."""
    return sum(nums) / 10.0


def stdev(nums):
    """Abaterea standard individuala s_(n-1)."""
    average = avg(nums)
    s = sum((x - average) ** 2 for x in nums)
    return math.sqrt(s / 9.0)


def fmt(value):
    """Asemanator cu afisarea to_string() din C++."""
    return f"{value:.6f}"


# ============================================================
# APLICATIA TKINTER
# ============================================================

class StabilitateNaIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Stabilitate NaI-LMRI")
        self.root.geometry("1200x760")
        self.root.minsize(900, 600)

        self.build_style()
        self.build_variables()
        self.build_gui()
        self.calculate_t0()

    def build_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Title.TLabel", font=("Arial", 14, "bold"))
        style.configure("Header.TLabel", font=("Arial", 11, "bold"))
        style.configure("Blue.TLabel", foreground="blue")
        style.configure("Red.TLabel", foreground="red", font=("Arial", 10, "bold"))
        style.configure("Result.TEntry", padding=3)
        style.configure("Calculate.TButton", font=("Arial", 11, "bold"))

    def build_variables(self):
        self.data_masurare = tk.StringVar()

        self.fond_t1_vars = [tk.StringVar() for _ in range(10)]
        self.sursa_t1_vars = [tk.StringVar() for _ in range(10)]

        self.timp_fond_t1 = tk.StringVar()
        self.timp_sursa_t1 = tk.StringVar()

        self.results = {}

    # --------------------------------------------------------
    # UTILITARE GUI
    # --------------------------------------------------------

    def add_label(self, parent, text, row, column=0, **kwargs):
        label = ttk.Label(parent, text=text, **kwargs)
        label.grid(row=row, column=column, sticky="w", padx=8, pady=5)
        return label

    def add_result(self, parent, name, label, row, column=0):
        self.add_label(parent, label, row, column)
        var = tk.StringVar()
        entry = ttk.Entry(parent, textvariable=var, state="readonly", width=16)
        entry.grid(row=row, column=column + 1, sticky="w", padx=8, pady=5)
        self.results[name] = var
        return entry

    def build_gui(self):
        # Canvas + scrollbar, pentru a pastra structura lunga a programului C++
        outer = ttk.Frame(self.root)
        outer.pack(fill="both", expand=True)

        canvas = tk.Canvas(outer, highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.content = ttk.Frame(canvas, padding=20)
        window_id = canvas.create_window((0, 0), window=self.content, anchor="nw")

        def on_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def on_canvas_configure(event):
            canvas.itemconfigure(window_id, width=max(event.width, 900))

        self.content.bind("<Configure>", on_configure)
        canvas.bind("<Configure>", on_canvas_configure)

        # Scroll cu mouse wheel
        def wheel(event):
            canvas.yview_scroll(int(-event.delta / 120), "units")

        canvas.bind_all("<MouseWheel>", wheel)

        # ====================================================
        # HEADER
        # ====================================================

        header = ttk.LabelFrame(self.content, text="Date masurare", padding=12)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        header.columnconfigure(1, weight=1)

        ttk.Label(
            header,
            text="Data masurarii stabilitatii:",
            style="Blue.TLabel"
        ).grid(row=0, column=0, sticky="w", padx=8, pady=6)

        ttk.Entry(
            header,
            textvariable=self.data_masurare,
            width=25
        ).grid(row=0, column=1, sticky="w", padx=8, pady=6)

        ttk.Label(
            header,
            text="Sursa etalon: 137Cs SEG7-508, punctiforma",
            style="Blue.TLabel"
        ).grid(row=1, column=0, columnspan=2, sticky="w", padx=8, pady=6)

        ttk.Label(
            header,
            text="Activitatea la T0(23.10.2025): 3220 +/- 96 (k=2) [Bq]",
            style="Blue.TLabel"
        ).grid(row=2, column=0, columnspan=2, sticky="w", padx=8, pady=6)

        # ====================================================
        # T0
        # ====================================================

        t0_frame = ttk.Frame(self.content)
        t0_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        t0_frame.columnconfigure(0, weight=1)
        t0_frame.columnconfigure(1, weight=1)

        fond0_frame = ttk.LabelFrame(t0_frame, text="Fondul la T0", padding=10)
        fond0_frame.grid(row=0, column=0, sticky="nsew", padx=5)

        sursa0_frame = ttk.LabelFrame(t0_frame, text="Sursa la T0", padding=10)
        sursa0_frame.grid(row=0, column=1, sticky="nsew", padx=5)

        for i, value in enumerate(FOND_T0, start=1):
            ttk.Label(fond0_frame, text=f"{value:.1f}", width=14).grid(
                row=i, column=0, sticky="w", padx=8, pady=3
            )

        for i, value in enumerate(SURSA_T0, start=1):
            ttk.Label(sursa0_frame, text=f"{value:.1f}", width=14).grid(
                row=i, column=0, sticky="w", padx=8, pady=3
            )

        # ====================================================
        # REZULTATE FOND T0 / SURSA T0
        # ====================================================

        results_t0 = ttk.Frame(self.content)
        results_t0.grid(row=2, column=0, columnspan=2, sticky="ew", padx=5, pady=8)
        results_t0.columnconfigure(0, weight=1)
        results_t0.columnconfigure(1, weight=1)

        fond_results = ttk.LabelFrame(
            results_t0, text="1. Rezultate fond la T0", padding=10
        )
        fond_results.grid(row=0, column=0, sticky="nsew", padx=5)

        sursa_results = ttk.LabelFrame(
            results_t0, text="2. Rezultate sursa la T0", padding=10
        )
        sursa_results.grid(row=0, column=1, sticky="nsew", padx=5)

        self.add_result(fond_results, "medie_fond_t0", "Media fond:", 0)
        self.add_result(fond_results, "s_individual_fond_t0",
                        "Abaterea s_(n-1):", 1)
        self.add_result(fond_results, "s_mediu_fond_t0",
                        "Abaterea medie s_(n):", 2)
        self.add_result(fond_results, "rata_fond_t0",
                        "Rata fond (imp./s):", 4)
        self.add_result(fond_results, "s_mediu_procentual_fond_t0",
                        "s_(n) procentual:", 5)

        ttk.Label(
            fond_results, text="Timp de masurare: 300 s"
        ).grid(row=3, column=0, columnspan=2, sticky="w", padx=8, pady=5)

        self.add_result(sursa_results, "medie_sursa_t0", "Media sursa:", 0)
        self.add_result(sursa_results, "s_individual_sursa_t0",
                        "Abaterea s_(n-1):", 1)
        self.add_result(sursa_results, "s_mediu_sursa_t0",
                        "Abaterea medie s_(n):", 2)

        ttk.Label(
            sursa_results, text="Timp de masurare: 60 s"
        ).grid(row=3, column=0, columnspan=2, sticky="w", padx=8, pady=5)

        self.add_result(sursa_results, "rata_sursa_t0",
                        "Rata sursa (imp./s):", 4)
        self.add_result(sursa_results, "s_mediu_procentual_sursa_t0",
                        "s_(n) procentual:", 5)
        self.add_result(sursa_results, "u_fond_t0",
                        "u_fond procentual:", 6)

        # ====================================================
        # T1 INPUT
        # ====================================================

        t1_input = ttk.Frame(self.content)
        t1_input.grid(row=3, column=0, columnspan=2, sticky="ew", padx=5, pady=8)
        t1_input.columnconfigure(0, weight=1)
        t1_input.columnconfigure(1, weight=1)

        fond1_frame = ttk.LabelFrame(t1_input, text="Fondul la T1", padding=10)
        fond1_frame.grid(row=0, column=0, sticky="nsew", padx=5)

        sursa1_frame = ttk.LabelFrame(t1_input, text="Sursa la T1", padding=10)
        sursa1_frame.grid(row=0, column=1, sticky="nsew", padx=5)

        for i in range(10):
            ttk.Label(fond1_frame, text=f"Masurarea {i + 1}:").grid(
                row=i, column=0, sticky="w", padx=5, pady=3
            )
            ttk.Entry(
                fond1_frame, textvariable=self.fond_t1_vars[i], width=16
            ).grid(row=i, column=1, sticky="w", padx=5, pady=3)

        for i in range(10):
            ttk.Label(sursa1_frame, text=f"Masurarea {i + 1}:").grid(
                row=i, column=0, sticky="w", padx=5, pady=3
            )
            ttk.Entry(
                sursa1_frame, textvariable=self.sursa_t1_vars[i], width=16
            ).grid(row=i, column=1, sticky="w", padx=5, pady=3)

        # ====================================================
        # REZULTATE T1
        # ====================================================

        results_t1 = ttk.Frame(self.content)
        results_t1.grid(row=4, column=0, columnspan=2, sticky="ew", padx=5, pady=8)
        results_t1.columnconfigure(0, weight=1)
        results_t1.columnconfigure(1, weight=1)

        fond1_results = ttk.LabelFrame(
            results_t1, text="3. Rezultate fond la T1", padding=10
        )
        fond1_results.grid(row=0, column=0, sticky="nsew", padx=5)

        sursa1_results = ttk.LabelFrame(
            results_t1, text="4. Rezultate sursa la T1", padding=10
        )
        sursa1_results.grid(row=0, column=1, sticky="nsew", padx=5)

        self.add_result(fond1_results, "medie_fond_t1", "Media fond:", 0)
        self.add_result(fond1_results, "s_individual_fond_t1",
                        "Abaterea s_(n-1):", 1)
        self.add_result(fond1_results, "s_mediu_fond_t1",
                        "Abaterea medie s_(n):", 2)

        ttk.Label(
            fond1_results, text="Timp de masurare (sec.):"
        ).grid(row=3, column=0, sticky="w", padx=8, pady=5)

        ttk.Entry(
            fond1_results, textvariable=self.timp_fond_t1, width=16
        ).grid(row=3, column=1, sticky="w", padx=8, pady=5)

        self.add_result(fond1_results, "rata_fond_t1",
                        "Rata fond (imp./s):", 4)
        self.add_result(fond1_results, "s_mediu_procentual_fond_t1",
                        "s_(n) procentual:", 5)

        self.add_result(sursa1_results, "medie_sursa_t1", "Media sursa:", 0)
        self.add_result(sursa1_results, "s_individual_sursa_t1",
                        "Abaterea s_(n-1):", 1)
        self.add_result(sursa1_results, "s_mediu_sursa_t1",
                        "Abaterea medie s_(n):", 2)

        ttk.Label(
            sursa1_results, text="Timp de masurare (sec.):"
        ).grid(row=3, column=0, sticky="w", padx=8, pady=5)

        ttk.Entry(
            sursa1_results, textvariable=self.timp_sursa_t1, width=16
        ).grid(row=3, column=1, sticky="w", padx=8, pady=5)

        self.add_result(sursa1_results, "rata_sursa_t1",
                        "Rata sursa (imp./s):", 4)
        self.add_result(sursa1_results, "s_mediu_procentual_sursa_t1",
                        "s_(n) procentual:", 5)
        self.add_result(sursa1_results, "u_fond_t1",
                        "u_fond procentual:", 6)

        # ====================================================
        # ACTIVITATE FINALĂ + BUTON
        # ====================================================

        final_frame = ttk.LabelFrame(
            self.content, text="Activitatea care se trece in NaI.csv",
            padding=12
        )
        final_frame.grid(
            row=5, column=0, columnspan=2, sticky="ew", padx=5, pady=10
        )

        ttk.Label(final_frame, text="Activitatea:").grid(
            row=0, column=0, sticky="w", padx=8, pady=5
        )

        self.activitate_t1 = tk.StringVar()
        self.inc_activitate_t1 = tk.StringVar()

        e1 = ttk.Entry(
            final_frame, textvariable=self.activitate_t1,
            state="readonly", width=18
        )
        e1.grid(row=0, column=1, sticky="w", padx=8, pady=5)

        ttk.Label(final_frame, text="+/-").grid(
            row=0, column=2, padx=4
        )

        e2 = ttk.Entry(
            final_frame, textvariable=self.inc_activitate_t1,
            state="readonly", width=18
        )
        e2.grid(row=0, column=3, sticky="w", padx=8, pady=5)

        ttk.Label(final_frame, text="(k=2) [Bq]").grid(
            row=0, column=4, sticky="w", padx=8
        )

        button = ttk.Button(
            final_frame,
            text="CALCULEAZA",
            style="Calculate.TButton",
            command=self.calculate
        )
        button.grid(row=1, column=0, columnspan=5, pady=12, ipadx=15, ipady=5)

        self.warning_msg = tk.StringVar()
        ttk.Label(
            final_frame,
            textvariable=self.warning_msg,
            style="Red.TLabel"
        ).grid(row=2, column=0, columnspan=5, sticky="w", padx=8, pady=5)

    # --------------------------------------------------------
    # CALCULE T0
    # --------------------------------------------------------

    def calculate_t0(self):
        f_med0 = avg(FOND_T0)
        f_snindiv0 = stdev(FOND_T0)
        f_snmed0 = f_snindiv0 / math.sqrt(10)
        f_r0 = f_med0 / T_FOND_T0
        f_snproc0 = f_snmed0 / f_med0

        m_med0 = avg(SURSA_T0)
        m_snindiv0 = stdev(SURSA_T0)
        m_snmed0 = m_snindiv0 / math.sqrt(10)
        m_r0 = m_med0 / T_SURSA_T0
        m_snproc0 = m_snmed0 / m_med0

        m_ufond0 = (f_r0 / (m_r0 - f_r0)) * f_snproc0

        self.results["medie_fond_t0"].set(fmt(f_med0))
        self.results["s_individual_fond_t0"].set(fmt(f_snindiv0))
        self.results["s_mediu_fond_t0"].set(fmt(f_snmed0))
        self.results["s_mediu_procentual_fond_t0"].set(fmt(f_snproc0))
        self.results["rata_fond_t0"].set(fmt(f_r0))

        self.results["medie_sursa_t0"].set(fmt(m_med0))
        self.results["s_individual_sursa_t0"].set(fmt(m_snindiv0))
        self.results["s_mediu_sursa_t0"].set(fmt(m_snmed0))
        self.results["s_mediu_procentual_sursa_t0"].set(fmt(m_snproc0))
        self.results["rata_sursa_t0"].set(fmt(m_r0))
        self.results["u_fond_t0"].set(fmt(m_ufond0))

    # --------------------------------------------------------
    # CALCUL T1 + ACTIVITATE
    # --------------------------------------------------------

    def calculate(self):
        self.warning_msg.set("")

        # C++ verifica 23 campuri:
        # data + 10 fond T1 + 10 sursa T1 + 2 timpi = 23
        fields = [self.data_masurare.get().strip()]
        fields += [v.get().strip() for v in self.fond_t1_vars]
        fields += [v.get().strip() for v in self.sursa_t1_vars]
        fields += [
            self.timp_fond_t1.get().strip(),
            self.timp_sursa_t1.get().strip()
        ]

        if any(value == "" for value in fields):
            self.warning_msg.set("COMPLETATI TOATE CAMPURILE !!")
            return

        try:
            f1 = [float(v.get()) for v in self.fond_t1_vars]
            m1 = [float(v.get()) for v in self.sursa_t1_vars]
            t_f1 = int(self.timp_fond_t1.get())
            t_m1 = int(self.timp_sursa_t1.get())

            if t_f1 <= 0 or t_m1 <= 0:
                raise ValueError("Timpii trebuie sa fie pozitivi.")

        except ValueError:
            self.warning_msg.set(
                "Introduceti valori numerice valide. Timpii trebuie sa fie intregi pozitivi."
            )
            return

        # ----------------------------------------------------
        # Rezultate T0 (recalculate exact ca in C++)
        # ----------------------------------------------------

        f_med0 = avg(FOND_T0)
        f_snindiv0 = stdev(FOND_T0)
        f_snmed0 = f_snindiv0 / math.sqrt(10)
        f_r0 = f_med0 / T_FOND_T0
        f_snproc0 = f_snmed0 / f_med0

        m_med0 = avg(SURSA_T0)
        m_snindiv0 = stdev(SURSA_T0)
        m_snmed0 = m_snindiv0 / math.sqrt(10)
        m_r0 = m_med0 / T_SURSA_T0
        m_snproc0 = m_snmed0 / m_med0
        m_ufond0 = (f_r0 / (m_r0 - f_r0)) * f_snproc0

        # ----------------------------------------------------
        # Calcule fond T1
        # ----------------------------------------------------

        f_med1 = avg(f1)
        f_snindiv1 = stdev(f1)
        f_snmed1 = f_snindiv1 / math.sqrt(10)
        f_r1 = f_med1 / t_f1
        f_snproc1 = f_snmed1 / f_med1

        # ----------------------------------------------------
        # Calcule sursa T1
        # ----------------------------------------------------

        m_med1 = avg(m1)
        m_snindiv1 = stdev(m1)
        m_snmed1 = m_snindiv1 / math.sqrt(10)
        m_r1 = m_med1 / t_m1
        m_snproc1 = m_snmed1 / m_med1

        m_ufond1 = (f_r1 / (m_r1 - f_r1)) * f_snproc1

        # ----------------------------------------------------
        # Activitate T1
        # Formula este pastrata din programul C++.
        # ----------------------------------------------------

        activitate1 = (
            (m_r1 / (1 - 0.00001 * m_r1) - f_r1)
            * ACTIVITATE_T0
        ) / (
            m_r0 / (1 - 0.00001 * m_r0) - f_r0
        )

        inc_activitate1 = (
            activitate1 * 2 * math.sqrt(
                ((INC_ACTIVITATE_T0 / ACTIVITATE_T0) / 2) ** 2
                + m_snproc1 ** 2
                + m_ufond1 ** 2
                + m_snproc0 ** 2
                + m_ufond0 ** 2
            )
        )

        # ----------------------------------------------------
        # Afisare rezultate
        # ----------------------------------------------------

        self.results["medie_fond_t0"].set(fmt(f_med0))
        self.results["s_individual_fond_t0"].set(fmt(f_snindiv0))
        self.results["s_mediu_fond_t0"].set(fmt(f_snmed0))
        self.results["s_mediu_procentual_fond_t0"].set(fmt(f_snproc0))
        self.results["rata_fond_t0"].set(fmt(f_r0))

        self.results["medie_sursa_t0"].set(fmt(m_med0))
        self.results["s_individual_sursa_t0"].set(fmt(m_snindiv0))
        self.results["s_mediu_sursa_t0"].set(fmt(m_snmed0))
        self.results["s_mediu_procentual_sursa_t0"].set(fmt(m_snproc0))
        self.results["rata_sursa_t0"].set(fmt(m_r0))
        self.results["u_fond_t0"].set(fmt(m_ufond0))

        self.results["medie_fond_t1"].set(fmt(f_med1))
        self.results["s_individual_fond_t1"].set(fmt(f_snindiv1))
        self.results["s_mediu_fond_t1"].set(fmt(f_snmed1))
        self.results["rata_fond_t1"].set(fmt(f_r1))
        self.results["s_mediu_procentual_fond_t1"].set(fmt(f_snproc1))

        self.results["medie_sursa_t1"].set(fmt(m_med1))
        self.results["s_individual_sursa_t1"].set(fmt(m_snindiv1))
        self.results["s_mediu_sursa_t1"].set(fmt(m_snmed1))
        self.results["rata_sursa_t1"].set(fmt(m_r1))
        self.results["s_mediu_procentual_sursa_t1"].set(fmt(m_snproc1))
        self.results["u_fond_t1"].set(fmt(m_ufond1))

        self.activitate_t1.set(fmt(activitate1))
        self.inc_activitate_t1.set(fmt(inc_activitate1))

        self.warning_msg.set("Calcul finalizat.")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = StabilitateNaIApp(root)
    root.mainloop()
