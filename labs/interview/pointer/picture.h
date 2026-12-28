#ifndef PICTURE_H
#define PICTURE_H

#include <stdint.h>

#if defined(_WIN32)
# ifdef PICTURE_BUILD
#  define PICTURE_API __declspec(dllexport)
# else
#  define PICTURE_API __declspec(dllimport)
# endif
#else
# define PICTURE_API __attribute__((visibility("default")))
#endif

#ifdef __cplusplus
extern "C" {
#endif

typedef struct PictureRect {
    int32_t x, y, width, height;
} PictureRect;
typedef struct PicturePoint {
    int32_t x, y;
} PicturePoint;
enum { PICTURE_INVALID = -1, PICTURE_OUTSIDE = 0, PICTURE_OK = 1 };

/* Integer, top-left origins. Rectangles include their top and left edges only.
 * 'source' is the unrotated crop; the destination displays this crop rotated
 * clockwise by 0, 90, 180 or 270 degrees. Input uses destination units.
 * No reference is retained. Only PICTURE_OK writes *out. No input is injected. */
PICTURE_API int32_t picture_map_v1(const PictureRect* source, const PictureRect* destination,
                                  int32_t clockwise, int32_t x, int32_t y, PicturePoint* out);

#ifdef __cplusplus
}
#endif
#endif
