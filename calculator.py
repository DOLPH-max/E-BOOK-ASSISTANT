"""Expanded electronics calculator. Uses SymPy for symbolic calculations."""

import sympy as sp


def _one_missing(**values):
    missing = [name for name, value in values.items() if value is None]
    if len(missing) != 1:
        raise ValueError("Provide exactly two known values.")
    return missing[0]


def _result(formula, unknown, substitution, value, unit, source):
    return {
        "formula": formula,
        "unknown": unknown,
        "substitution": substitution,
        "result": str(sp.N(value, 8)),
        "unit": unit,
        "source": source,
    }


def solve_ohms_law(voltage=None, current=None, resistance=None):
    missing = _one_missing(voltage=voltage, current=current, resistance=resistance)
    V, I, R = sp.symbols("V I R")
    values = {"voltage": voltage, "current": current, "resistance": resistance}
    symbols = {"voltage": V, "current": I, "resistance": R}
    answer = sp.solve(sp.Eq(V, I * R).subs(
        {symbols[k]: v for k, v in values.items() if v is not None}
    ), symbols[missing])[0]
    names = {"voltage": "Voltage (V)", "current": "Current (I)", "resistance": "Resistance (R)"}
    units = {"voltage": "V", "current": "A", "resistance": "Ω"}
    given = ", ".join(f"{names[k]} = {v}" for k, v in values.items() if v is not None)
    return _result("V = I × R", names[missing], given, answer, units[missing],
                   "DC Electrical Circuit Analysis (Fiore), PDF page 79")


def solve_power(voltage=None, current=None, power=None):
    missing = _one_missing(voltage=voltage, current=current, power=power)
    P, V, I = sp.symbols("P V I")
    values = {"power": power, "voltage": voltage, "current": current}
    symbols = {"power": P, "voltage": V, "current": I}
    answer = sp.solve(sp.Eq(P, V * I).subs(
        {symbols[k]: v for k, v in values.items() if v is not None}
    ), symbols[missing])[0]
    names = {"power": "Power (P)", "voltage": "Voltage (V)", "current": "Current (I)"}
    units = {"power": "W", "voltage": "V", "current": "A"}
    given = ", ".join(f"{names[k]} = {v}" for k, v in values.items() if v is not None)
    return _result("P = V × I", names[missing], given, answer, units[missing],
                   "DC Electrical Circuit Analysis (Fiore), Appendix E, PDF page 372")


def series_resistance(resistances):
    values = [sp.sympify(v) for v in resistances]
    if not values or any(v <= 0 for v in values):
        raise ValueError("Enter one or more positive resistor values.")
    answer = sum(values)
    return _result("Rtotal = R1 + R2 + ... + Rn", "Equivalent resistance (Rtotal)",
                   " + ".join(f"{v} Ω" for v in values), answer, "Ω",
                   "DC Electrical Circuit Analysis (Fiore), Equation 3.2, PDF page 77")


def parallel_resistance(resistances):
    values = [sp.sympify(v) for v in resistances]
    if not values or any(v <= 0 for v in values):
        raise ValueError("Enter one or more positive resistor values.")
    answer = 1 / sum(1 / v for v in values)
    given = "1 / (" + " + ".join(f"1/{v}" for v in values) + ")"
    return _result("1/Rtotal = 1/R1 + 1/R2 + ... + 1/Rn",
                   "Equivalent resistance (Rtotal)", given, answer, "Ω",
                   "DC Electrical Circuit Analysis (Fiore), Chapter 4, parallel resistor analysis")


def rc_time_constant(resistance_ohms, capacitance_farads):
    if resistance_ohms < 0 or capacitance_farads < 0:
        raise ValueError("Resistance and capacitance must be non-negative.")
    answer = sp.sympify(resistance_ohms) * sp.sympify(capacitance_farads)
    return _result("τ = R × C", "Time constant (τ)",
                   f"{resistance_ohms} Ω × {capacitance_farads} F",
                   answer, "s", "Semiconductor Devices (Fiore), PDF page 68")


def jfet_drain_current(idss_ma, vgs, vgs_off):
    if idss_ma < 0 or vgs_off == 0:
        raise ValueError("IDSS must be non-negative and VGS(off) must not be zero.")
    answer = sp.sympify(idss_ma) * (1 - sp.sympify(vgs) / sp.sympify(vgs_off)) ** 2
    return _result("ID = IDSS × (1 − VGS/VGS(off))²", "JFET drain current (ID)",
                   f"{idss_ma} mA × (1 − ({vgs})/({vgs_off}))²",
                   answer, "mA",
                   "Semiconductor Devices (Fiore), Equation 10.1, worked Example 10.4, PDF page 282")


def jfet_common_source_gain(gm_s, load_ohms, source_resistance_ohms=0):
    gm, rl, rs = sp.symbols("gm RL RS")
    expression = -(gm * rl) / (gm * rs + 1)
    answer = expression.subs({
        gm: gm_s, rl: load_ohms, rs: source_resistance_ohms
    })
    return _result("Av = −(gm × RL) / (gm × RS + 1)", "Voltage gain (Av)",
                   f"−({gm_s} × {load_ohms}) / ({gm_s} × {source_resistance_ohms} + 1)",
                   answer, "V/V",
                   "Semiconductor Devices (Fiore), Equation 13.1, PDF page 349")


if __name__ == "__main__":
    print("Ohm's law:", solve_ohms_law(current=2, resistance=10))
    print("Power:", solve_power(voltage=12, current=2))
    print("Series resistance:", series_resistance([10, 20, 30]))
    print("Parallel resistance:", parallel_resistance([10, 20, 30]))
    print("RC time constant:", rc_time_constant(1000, 0.0001))
    print("JFET drain current:", jfet_drain_current(20, -2, -4))
    print("JFET gain:", jfet_common_source_gain(0.005, 1000, 100))
