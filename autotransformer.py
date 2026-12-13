"""
Single-Phase Autotransformer Analysis
EEE 3003 Electromechanical Energy Conversion - Design Experiment

A 25 kVA, 2400/240 V transformer is compared in two connections:
  1) normal two-winding transformer (25 kVA)
  2) step-up autotransformer, 2400 V -> 2640 V (275 kVA)

Usage:
  python autotransformer.py             print the results and open the window
  python autotransformer.py --figures   print the results and save the figures
"""
import cmath
import math
import os
import sys

# ------------------------------------------------------------ 1. given data
S_2W = 25_000                 # rating of the two-winding transformer (VA)
V_HV, V_LV = 2400, 240        # winding voltages (V)
LINE_DROP = 240               # assumed feeder voltage drop at full load (V)

# Test data (KFUPM EE 306, Homework III, Problem 1)
V_OC, I_OC, P_OC = 240, 3.2, 165     # open-circuit test, 240 V side
V_SC, I_SC, P_SC = 55, 10.4, 375     # short-circuit test, 2400 V side

# Daily load cycle: (hours, per-unit load, power factor)
DAILY_CYCLE = [(8, 0.0, 1.0), (8, 0.5, 0.8), (8, 1.0, 0.8)]

# ------------------------------------------------------------ 2. ratings
TURNS_RATIO = V_HV / V_LV
I_SERIES = S_2W / V_LV        # rated current of the 240 V (series) winding
V_OUT = V_HV + V_LV           # autotransformer output voltage
S_AUTO = V_OUT * I_SERIES     # autotransformer rating (VA)
I_IN = S_AUTO / V_HV          # input current
I_COMMON = I_IN - I_SERIES    # current in the 2400 V (common) winding

RATING = {"two-winding": S_2W, "auto": S_AUTO}
NAMES = {"two-winding": "Two-winding (25 kVA)", "auto": "Autotransformer (275 kVA)"}
COLORS = {"two-winding": "#2a78d6", "auto": "#eb6834"}


# ------------------------------------------------------------ 3. equivalent circuit
def equivalent_circuit():
    """Parameters referred to the 2400 V side (ohm)."""
    rc_lv = V_OC ** 2 / P_OC
    xm_lv = V_OC / math.sqrt(I_OC ** 2 - (P_OC / V_OC) ** 2)
    req = P_SC / I_SC ** 2
    xeq = math.sqrt((V_SC / I_SC) ** 2 - req ** 2)
    return {"Rc": TURNS_RATIO ** 2 * rc_lv, "Xm": TURNS_RATIO ** 2 * xm_lv,
            "Req": req, "Xeq": xeq}


def per_unit_impedance(kind):
    """Series R and X in per-unit on the connection's own rating."""
    eq = equivalent_circuit()
    z_base = V_HV ** 2 / S_2W
    scale = S_2W / RATING[kind]          # 1 or 1/11
    return eq["Req"] / z_base * scale, eq["Xeq"] / z_base * scale


# ------------------------------------------------------------ 4. performance
def efficiency(load, pf, kind):
    """Efficiency (%) at per-unit load and power factor."""
    p_out = load * RATING[kind] * pf
    if p_out <= 0:
        return 0.0
    losses = P_OC + load ** 2 * P_SC     # core loss + copper loss
    return 100 * p_out / (p_out + losses)


def regulation(load, pf, leading, kind):
    """Approximate voltage regulation (%)."""
    r, x = per_unit_impedance(kind)
    sin = math.sqrt(1 - pf ** 2) * (-1 if leading else 1)
    return 100 * load * (r * pf + x * sin)


def regulation_exact(load, pf, leading, kind):
    """Voltage regulation (%) from the full phasor equation."""
    r, x = per_unit_impedance(kind)
    angle = math.acos(pf) * (1 if leading else -1)
    current = cmath.rect(load, angle)    # load voltage is the reference
    return 100 * (abs(1 + current * complex(r, x)) - 1)


def max_efficiency_load():
    return math.sqrt(P_OC / P_SC)        # copper loss equals core loss


def daily_energy(kind):
    """Output energy (kWh), loss energy (kWh) and all-day efficiency (%)."""
    out = sum(h * x * RATING[kind] * pf for h, x, pf in DAILY_CYCLE) / 1000
    loss = sum(h * (P_OC + x ** 2 * P_SC) for h, x, pf in DAILY_CYCLE) / 1000
    return out, loss, 100 * out / (out + loss)


def workshop_voltage(load):
    """Voltage at the workshop, with the line drop proportional to the load."""
    return V_OUT - load * LINE_DROP


# ------------------------------------------------------------ 5. printed results
def print_results():
    eq = equivalent_circuit()
    print("=== Ratings ===")
    print(f"Output voltage      : {V_OUT} V")
    print(f"Output current      : {I_SERIES:.2f} A")
    print(f"Input current       : {I_IN:.2f} A")
    print(f"Common current      : {I_COMMON:.2f} A")
    print(f"Autotransformer     : {S_AUTO / 1000:.0f} kVA "
          f"({S_AUTO / S_2W:.0f} times the original)")
    print("\n=== Equivalent circuit (2400 V side) ===")
    print(f"Rc = {eq['Rc'] / 1000:.2f} kohm   Xm = {eq['Xm'] / 1000:.3f} kohm")
    print(f"Req = {eq['Req']:.3f} ohm    Xeq = {eq['Xeq']:.3f} ohm")
    for kind in RATING:
        r, x = per_unit_impedance(kind)
        print(f"\n=== {NAMES[kind]} ===")
        print(f"R = {r:.6f} pu, X = {x:.6f} pu")
        for load in (0.25, 0.5, 0.75, 1.0):
            print(f"Efficiency at {load * 100:>3.0f} % load, pf 1 : "
                  f"{efficiency(load, 1.0, kind):.3f} %")
        x_max = max_efficiency_load()
        print(f"Maximum efficiency, pf 1       : "
              f"{efficiency(x_max, 1.0, kind):.3f} % at {x_max * 100:.1f} % load")
        for label, pf, lead in (("0.8 lagging", 0.8, False), ("unity", 1.0, False),
                                ("0.8 leading", 0.8, True)):
            print(f"Regulation, full load, {label:<11}: "
                  f"{regulation(1, pf, lead, kind):.4f} % "
                  f"(exact {regulation_exact(1, pf, lead, kind):.4f} %)")
        out, loss, eta = daily_energy(kind)
        print(f"All-day efficiency             : {eta:.3f} % "
              f"({out:.0f} kWh out, {loss:.2f} kWh lost)")


# ------------------------------------------------------------ 6. plots
def style(ax, title, xlabel, ylabel):
    ax.set_title(title, fontsize=11)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, color="#e5e5e5", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def plot_efficiency(ax, pf):
    loads = [i / 100 for i in range(1, 126)]
    for kind in RATING:
        ax.plot([100 * x for x in loads], [efficiency(x, pf, kind) for x in loads],
                color=COLORS[kind], linewidth=2, label=NAMES[kind])
    style(ax, f"Efficiency vs load (pf = {pf:.2f})", "Load (% of own rating)",
          "Efficiency (%)")
    ax.set_ylim(93, 100.3)


def plot_regulation_vs_load(ax, pf, leading):
    loads = [i / 100 for i in range(0, 126)]
    for kind in RATING:
        ax.plot([100 * x for x in loads],
                [regulation(x, pf, leading, kind) for x in loads],
                color=COLORS[kind], linewidth=2, label=NAMES[kind])
    side = "leading" if leading else "lagging"
    style(ax, f"Voltage regulation vs load (pf = {pf:.2f} {side})",
          "Load (% of own rating)", "Regulation (%)")


def save_figures(folder="figures"):
    import matplotlib.pyplot as plt
    os.makedirs(folder, exist_ok=True)

    def finish(fig, name):
        fig.tight_layout()
        fig.savefig(os.path.join(folder, name), dpi=200)
        plt.close(fig)

    # efficiency curves with the four report points
    fig, ax = plt.subplots(figsize=(6.3, 3.5))
    plot_efficiency(ax, 1.0)
    for kind in RATING:
        points = (0.25, 0.5, 0.75, 1.0)
        ax.plot([100 * x for x in points], [efficiency(x, 1.0, kind) for x in points],
                "o", color=COLORS[kind], markersize=6)
    ax.legend(frameon=False, loc="lower right")
    finish(fig, "efficiency.png")

    # full-load regulation at three power factors
    cases = [("0.8 lagging", 0.8, False), ("Unity", 1.0, False),
             ("0.8 leading", 0.8, True)]
    fig, ax = plt.subplots(figsize=(6.3, 3.3))
    for offset, kind in ((-0.2, "two-winding"), (0.2, "auto")):
        values = [regulation(1, pf, lead, kind) for _, pf, lead in cases]
        bars = ax.bar([i + offset for i in range(3)], values, width=0.37,
                      color=COLORS[kind], label=NAMES[kind])
        ax.bar_label(bars, fmt="%.3f %%", fontsize=8, padding=2)
    ax.set_xticks(range(3), [c[0] for c in cases])
    style(ax, "Full-load voltage regulation", "Load power factor", "Regulation (%)")
    ax.margins(y=0.18)
    ax.legend(frameon=False)
    finish(fig, "regulation.png")

    # workshop voltage
    loads = [i / 100 for i in range(0, 101)]
    fig, ax = plt.subplots(figsize=(6.3, 3.0))
    ax.plot([100 * x for x in loads], [workshop_voltage(x) for x in loads],
            color=COLORS["auto"], linewidth=2)
    ax.axhline(V_HV, color="#666666", linewidth=1, linestyle="--")
    ax.text(2, V_HV + 6, "required 2400 V", color="#666666", fontsize=9)
    style(ax, "Workshop voltage with a fixed boost", "Load (%)", "Voltage (V)")
    finish(fig, "workshop_voltage.png")

    # phasor diagram, two-winding transformer, full load, 0.8 lagging
    r, x = per_unit_impedance("two-winding")
    current = cmath.rect(1, -math.acos(0.8))
    gain = 10                              # drops are enlarged to be visible
    v2 = complex(1, 0)
    v_r = v2 + gain * current * r
    v1 = v_r + gain * current * 1j * x
    fig, ax = plt.subplots(figsize=(6.3, 3.4))

    def arrow(start, end, color, text, dx, dy):
        ax.annotate("", xy=(end.real, end.imag), xytext=(start.real, start.imag),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.8,
                                    shrinkA=0, shrinkB=0))
        ax.text(end.real + dx, end.imag + dy, text, fontsize=10)

    arrow(0, v2, "#191919", r"$V_2$", -0.06, -0.075)
    arrow(0, 0.6 * current, "#008a17", r"$I_2$", 0.015, -0.02)
    arrow(v2, v_r, COLORS["two-winding"], r"$I_2R$", 0.01, -0.055)
    arrow(v_r, v1, COLORS["auto"], r"$jI_2X$", 0.01, 0.0)
    arrow(0, v1, "#6a4ce2", r"$V_1'$", -0.08, 0.04)
    ax.set_xlim(-0.05, 1.4)
    ax.set_ylim(-0.45, 0.22)
    ax.set_aspect("equal")
    style(ax, "Phasor diagram, full load, pf 0.8 lagging (drops x10)",
          "Real (pu)", "Imaginary (pu)")
    finish(fig, "phasor.png")
    print(f"\nFigures saved in the '{folder}' folder.")


# ------------------------------------------------------------ 7. window
def open_window():
    import tkinter as tk
    from tkinter import ttk
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure

    root = tk.Tk()
    root.title("Single-Phase Autotransformer Analyzer")
    root.geometry("1180x720")

    panel = ttk.Frame(root, padding=14)
    panel.pack(side="left", fill="y")
    load_var = tk.DoubleVar(value=100)
    pf_var = tk.DoubleVar(value=0.80)
    leading_var = tk.BooleanVar(value=False)

    figure = Figure(figsize=(7.5, 7), dpi=100)
    ax_eff, ax_reg = figure.subplots(2, 1)
    canvas = FigureCanvasTkAgg(figure, master=root)

    def slider(text, variable, low, high, step):
        ttk.Label(panel, text=text, font=("Arial", 11, "bold")).pack(anchor="w")
        tk.Scale(panel, variable=variable, from_=low, to=high, resolution=step,
                 orient="horizontal", length=330,
                 command=lambda _: update()).pack(anchor="w", pady=(0, 10))

    slider("Load (% of rating)", load_var, 0, 125, 1)
    slider("Power factor", pf_var, 0.50, 1.00, 0.01)
    for text, value in (("Lagging (inductive load)", False),
                        ("Leading (capacitive load)", True)):
        ttk.Radiobutton(panel, text=text, variable=leading_var, value=value,
                        command=lambda: update()).pack(anchor="w")

    output = ttk.Label(panel, font=("Courier", 10), justify="left")
    output.pack(anchor="w", pady=12)
    warning = tk.Label(panel, font=("Arial", 10, "bold"), fg="#b00020",
                       justify="left", wraplength=330)
    warning.pack(anchor="w")

    def update():
        load = load_var.get() / 100
        pf = pf_var.get()
        leading = leading_var.get()
        lines = []
        for kind in RATING:
            lines += [NAMES[kind],
                      f"  output power : {load * RATING[kind] * pf / 1000:8.2f} kW",
                      f"  efficiency   : {efficiency(load, pf, kind):8.3f} %",
                      f"  regulation   : {regulation(load, pf, leading, kind):8.3f} %",
                      ""]
        voltage = workshop_voltage(load)
        lines.append(f"Workshop voltage : {voltage:.0f} V")
        output.config(text="\n".join(lines))

        messages = []
        if load > 1:
            messages.append("Warning: overload, above rated current.")
        if voltage > 1.05 * V_HV:
            messages.append("Warning: workshop voltage is more than 5 % too high.")
        warning.config(text="\n".join(messages))

        for ax in (ax_eff, ax_reg):
            ax.clear()
        plot_efficiency(ax_eff, pf)
        plot_regulation_vs_load(ax_reg, pf, leading)
        for ax in (ax_eff, ax_reg):
            ax.axvline(100 * load, color="#888888", linestyle=":", linewidth=1.2)
            ax.legend(frameon=False, fontsize=9)
        figure.tight_layout()
        canvas.draw_idle()

    def reset():
        load_var.set(100)
        pf_var.set(0.80)
        leading_var.set(False)
        update()

    ttk.Button(panel, text="Reset", command=reset).pack(anchor="w", pady=10)
    canvas.get_tk_widget().pack(side="left", fill="both", expand=True)
    update()
    root.mainloop()


if __name__ == "__main__":
    print_results()
    if "--figures" in sys.argv:
        import matplotlib
        matplotlib.use("Agg")
        save_figures()
    else:
        open_window()
