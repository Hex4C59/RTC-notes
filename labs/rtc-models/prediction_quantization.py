"""两样本教学变换；不是 H.264 编码器。Python 3 标准库即可运行。"""
import argparse
import json
import math

def reconstruct(original, prediction, step, receiver=None):
    if not math.isfinite(step) or step <= 0:
        raise ValueError("step must be finite and positive")
    if receiver is None:
        receiver = prediction
    for pair in (original, prediction, receiver):
        if len(pair) != 2 or any(not isinstance(n, int) or not 0 <= n <= 255 for n in pair):
            raise ValueError("expected two 8-bit integer values")
    residual = [x - p for x, p in zip(original, prediction)]
    a = (residual[0] + residual[1]) / 2
    d = (residual[0] - residual[1]) / 2
    # 约定：最近整数，正负恰好一半时向远离零方向取整。
    quantized = [int(math.copysign(math.floor(abs(x / step) + .5), x)) for x in (a, d)]
    restored = [q * step for q in quantized]
    decoded_residual = [restored[0] + restored[1], restored[0] - restored[1]]
    decoded = [p + r for p, r in zip(receiver, decoded_residual)]
    errors = [y - x for x, y in zip(original, decoded)]
    return dict(original=original, prediction=prediction, residual=residual,
                coefficients=[a, d], step=step, quantized=quantized,
                restored_coefficients=restored, decoded=decoded, error=errors,
                squared_error=sum(x*x for x in errors), receiver_prediction=receiver,
                prediction_mismatch=prediction != receiver)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--step', type=float, default=2, help='教学量化步长，必须为有限正数')
    parser.add_argument('--original', type=int, nargs=2, default=[104,102])
    parser.add_argument('--prediction', type=int, nargs=2, default=[100,100])
    parser.add_argument('--receiver', type=int, nargs=2, help='optional different receiver prediction')
    args = parser.parse_args()
    if not math.isfinite(args.step) or args.step <= 0:
        parser.error('--step must be finite and positive')
    try:
        result = reconstruct(args.original, args.prediction, args.step, args.receiver)
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except (ValueError, OverflowError):
        parser.error("use finite numbers of practical size and pairs in 0..255")
