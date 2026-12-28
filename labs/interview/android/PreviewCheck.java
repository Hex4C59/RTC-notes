import android.graphics.Bitmap;
import android.graphics.Matrix;

/** 用原始 3×2 色块图模拟尚未校正方向的传感器图。测试里没有相机。 */
public final class PreviewCheck {
    private static final int[] COLORS = {
        0xffff0000, 0xff00ff00, 0xff0000ff, 0xffffff00, 0xffff00ff, 0xff00ffff
    };

    private static int clockwise(int sensor, int display, boolean front) {
        // 使用 Camera2 指南中的角度定义。display 已从 Display.getRotation() 的枚举换成度。
        int sign = front ? 1 : -1;
        int relative = (sensor - display * sign + 360) % 360;
        // Canvas 的 y 轴向下，Matrix 的正角在画面上看是顺时针。
        return front ? (360 - relative) % 360 : relative;
    }

    private static String map(Bitmap raw, int degrees, boolean mirror) {
        Matrix matrix = new Matrix();
        matrix.setRotate(degrees);
        // 这里假设只给本地前置预览加镜像。先转正，再左右翻。
        if (mirror) matrix.postScale(-1, 1);
        Bitmap result = Bitmap.createBitmap(raw, 0, 0, raw.getWidth(), raw.getHeight(), matrix, false);
        StringBuilder out = new StringBuilder();
        for (int y = 0; y < result.getHeight(); ++y) {
            if (y > 0) out.append('/');
            for (int x = 0; x < result.getWidth(); ++x) {
                int color = result.getPixel(x, y);
                int i = 0;
                while (i < COLORS.length && color != COLORS[i]) ++i;
                if (i == COLORS.length) throw new AssertionError("unexpected pixel");
                out.append((char)('A' + i));
            }
        }
        // 对恒等变换，createBitmap 可能直接返回原图。
        if (result != raw) result.recycle();
        return out.toString();
    }

    public static void main(String[] args) {
        try {
            verify(args);
        } catch (Throwable error) {
            // app_process 的未捕获异常可能只进入系统日志。在终端把失败位置交给学习者。
            error.printStackTrace(System.err);
            System.exit(1);
        }
    }

    private static void verify(String[] args) {
        boolean twice = args.length == 1 && "--double".equals(args[0]);
        if (args.length > 0 && !twice) throw new IllegalArgumentException("[--double]");
        Bitmap raw = Bitmap.createBitmap(COLORS, 3, 2, Bitmap.Config.ARGB_8888);
        // 这些期望值是手工把 ABC/DEF 旋转后逐行读出的，不再调用被测矩阵。
        String[] upright = {"DA/EB/FC", "FED/CBA", "CF/BE/AD", "ABC/DEF"};
        String[] mirrored = {"AD/BE/CF", "DEF/ABC", "FC/EB/DA", "CBA/FED"};
        try {
            for (int i = 0; i < 4; ++i) {
                int display = i * 90;
                int rear = clockwise(90, display, false);
                int front = clockwise(270, display, true);
                String local = map(raw, front * (twice ? 2 : 1), true);
                String remote = map(raw, front, false);
                String back = map(raw, rear, false);
                System.out.println("display=" + display + " rear=" + back
                        + " front_preview=" + local + " front_send=" + remote);
                if (!local.equals(mirrored[i]) || !remote.equals(upright[i])
                        || !back.equals(upright[i])) {
                    throw new AssertionError("unexpected preview at " + display);
                }
            }
            if (!"ABC/DEF".equals(map(raw, clockwise(0, 0, false), false))
                    || !"CF/BE/AD".equals(map(raw, clockwise(90, 0, true), false))) {
                throw new AssertionError("sensor orientation");
            }
            System.out.println("PASS preview rotations=4 alternate_sensors=2");
        } finally {
            raw.recycle();
        }
    }
}
