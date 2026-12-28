"""Independent checks of the two-pixel teaching model (no clipping)."""
from decimal import Decimal, ROUND_HALF_UP
import itertools
from pathlib import Path
import subprocess
import sys

from prediction_quantization import reconstruct


def reference(a, b, step):
    # Decimal rounding implements the specified tie rule for these exact steps.
    def quant(total):
        q = Decimal(total) / Decimal(2 * step)
        return int(q.to_integral_value(rounding=ROUND_HALF_UP)) * step
    low, high = quant(a+b), quant(a-b)
    return [low+high, low-high]


def main():
    count = 0
    for x, y, step, offset in itertools.product(range(-5, 6), range(-5, 6), [1, 2, 4], [0, -1]):
        actual = [100+x, 100+y]
        observed = reconstruct(actual, [100, 100], step, [100+offset]*2)
        expected = [v + 100 + offset for v in reference(x, y, step)]
        if (observed["decoded"] != expected
                or observed["squared_error"] != sum((a-b)**2 for a, b in zip(actual, expected))):
            raise AssertionError((x, y, step, offset, observed, expected))
        count += 1
    program = Path(__file__).with_name("prediction_quantization.py")
    for bad in (["--step", "0"], ["--step", "nan"], ["--receiver", "25", "-1"],
                ["--original", "256", "0"], ["--step", "1e-320"]):
        result = subprocess.run([sys.executable, "-B", str(program), *bad],
                                capture_output=True, timeout=8)
        if result.returncode != 2:
            raise AssertionError((bad, result.stderr))
    print(f"OK {count} pixel pairs/settings, 5 rejected arguments")


if __name__ == "__main__":
    main()
