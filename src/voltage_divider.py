# Exercise L9.E1 - Voltage divider resistor selection (Part 1) and load-resistance plot (Part 2)
import sys
from pathlib import Path


def read_divider_input(filepath):
    with open(filepath, "r", encoding="utf-8") as infile:
        lines = [line.strip() for line in infile if line.strip()]
    first = [x.strip() for x in lines[0].split(",")]
    v_in = int(first[0])
    v_target = int(first[1])
    tolerance = float(first[2])
    resistors = [int(x.strip()) for x in lines[1].split(",")]
    return v_in, v_target, tolerance, resistors


def select_best_pair(v_in, v_target, tolerance, resistors):
    """Select (R1, R2) within [v_target - tolerance, v_target + tolerance] minimizing power dissipation."""
    best_pair = None
    min_power = None

    for i, r1 in enumerate(resistors):
        for j, r2 in enumerate(resistors):
            if i == j:
                continue
            v_out = v_in * r2 / (r1 + r2)
            if abs(v_out - v_target) <= tolerance + 1e-12:
                power = (v_in ** 2) / (r1 + r2)
                if min_power is None or power < min_power:
                    min_power = power
                    best_pair = (r1, r2)

    return best_pair


def compute_loaded_voltages(v_in, r1, r2, loads):
    """Compute Vnew across load resistances RL connected in parallel with R2."""
    voltages = []
    for rl in loads:
        r_par = (r2 * rl) / (r2 + rl)
        v_new = v_in * r_par / (r1 + r_par)
        voltages.append(v_new)
    return voltages


def write_svg_plot(loads, voltages, svg_path):
    """Write a clean standalone SVG plot of Vnew vs load resistance RL."""
    width, height = 720, 440
    left, right, top, bottom = 75, 30, 45, 60
    plot_w = width - left - right
    plot_h = height - top - bottom

    max_x = max(loads) if loads else 1000.0
    max_y = max(voltages) * 1.1 if voltages else 5.0

    def sx(x):
        return left + (x / max_x) * plot_w

    def sy(y):
        return top + plot_h - (y / max_y) * plot_h

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{left + plot_w / 2:.1f}" y="26" text-anchor="middle" font-family="sans-serif" font-size="15" font-weight="bold">Voltage vs Resistance</text>',
        f'<rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" fill="none" stroke="#333333" stroke-width="1"/>',
    ]

    for tick in range(0, 1001, 200):
        tx = sx(tick)
        lines.append(f'<line x1="{tx:.1f}" y1="{top}" x2="{tx:.1f}" y2="{top + plot_h}" stroke="#e5e5e5" stroke-width="1"/>')
        lines.append(f'<text x="{tx:.1f}" y="{top + plot_h + 18}" text-anchor="middle" font-family="sans-serif" font-size="11">{tick}</text>')

    y_tick = 1
    while y_tick <= max_y:
        ty = sy(y_tick)
        lines.append(f'<line x1="{left}" y1="{ty:.1f}" x2="{left + plot_w}" y2="{ty:.1f}" stroke="#e5e5e5" stroke-width="1"/>')
        lines.append(f'<text x="{left - 10}" y="{ty + 4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11">{y_tick}</text>')
        y_tick += 1

    pts = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in zip(loads, voltages))
    lines.append(f'<polyline fill="none" stroke="#1f77b4" stroke-width="2.2" points="{pts}"/>')
    lines.append(f'<text x="{left + plot_w / 2:.1f}" y="{height - 14}" text-anchor="middle" font-family="sans-serif" font-size="12">Resistance (ohms)</text>')
    lines.append(
        f'<text x="20" y="{top + plot_h / 2:.1f}" text-anchor="middle" font-family="sans-serif" font-size="12" '
        f'transform="rotate(-90 20 {top + plot_h / 2:.1f})">Voltage (V)</text>'
    )
    lines.append("</svg>")
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def generate_plot(loads, voltages, plots_dir):
    write_svg_plot(loads, voltages, plots_dir / "voltage_vs_resistance.svg")
    try:
        import matplotlib.pyplot as plt

        plt.figure(figsize=(8, 5))
        plt.plot(loads, voltages)
        plt.title("Voltage vs Resistance")
        plt.xlabel("Resistance (ohms)")
        plt.ylabel("Voltage (V)")
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(plots_dir / "voltage_vs_resistance.png", dpi=150)
        plt.close()
    except ImportError:
        pass


def main():
    repo_root = Path(__file__).resolve().parent.parent
    input_path = Path(sys.argv[1]) if len(sys.argv) >= 2 else repo_root / "data" / "input.txt"
    output_path = Path(sys.argv[2]) if len(sys.argv) >= 3 else input_path.parent / "output.txt"
    plots_dir = repo_root / "plots"

    v_in, v_target, tolerance, resistors = read_divider_input(input_path)
    best = select_best_pair(v_in, v_target, tolerance, resistors)
    if best is None:
        raise ValueError("No valid resistor pair found within the specified tolerance")

    r1, r2 = best
    output_path.write_text(f"{r1}, {r2}\n", encoding="utf-8")

    loads = list(range(10, 1001, 10))
    voltages = compute_loaded_voltages(v_in, r1, r2, loads)
    generate_plot(loads, voltages, plots_dir)
    print(f"Selected pair: R1={r1}, R2={r2} (written to {output_path})")


if __name__ == "__main__":
    main()
