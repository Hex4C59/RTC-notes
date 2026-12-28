#include "picture.h"

namespace {
bool valid(const PictureRect* r) {
    if (!r || r->width <= 0 || r->height <= 0) return false;
    // Last visible cell must fit in the API's signed 32-bit coordinates.
    return int64_t(r->x) + r->width - 1 <= INT32_MAX &&
           int64_t(r->y) + r->height - 1 <= INT32_MAX;
}
}

extern "C" int32_t picture_map_v1(const PictureRect* src, const PictureRect* dst,
                                  int32_t angle, int32_t x, int32_t y, PicturePoint* out) {
    if (!out || !valid(src) || !valid(dst) ||
        (angle != 0 && angle != 90 && angle != 180 && angle != 270))
        return PICTURE_INVALID;

    // Reject a black bar before division. Negative integer division truncates toward zero.
    const int64_t dx = int64_t(x) - dst->x;
    const int64_t dy = int64_t(y) - dst->y;
    if (dx < 0 || dy < 0 || dx >= dst->width || dy >= dst->height)
        return PICTURE_OUTSIDE;

    // The image was cropped, rotated clockwise, then scaled. Undo those steps in reverse.
    const bool swapped = angle == 90 || angle == 270;
    const int32_t rw = swapped ? src->height : src->width;
    const int32_t rh = swapped ? src->width : src->height;
    // Values are nonnegative. A product of two positive int32 values fits in int64.
    const int32_t u = int32_t(dx * rw / dst->width);
    const int32_t v = int32_t(dy * rh / dst->height);
    int32_t a = 0, b = 0;
    switch (angle) {
    case 0:   a = u;                    b = v;                     break;
    case 90:  a = v;                    b = src->height - 1 - u;  break;
    case 180: a = src->width - 1 - u;   b = src->height - 1 - v;  break;
    case 270: a = src->width - 1 - v;   b = u;                     break;
    }
    out->x = src->x + a;
    out->y = src->y + b;
    return PICTURE_OK;
}
