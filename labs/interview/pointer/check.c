#include "picture.h"
#include <stdio.h>
#include <string.h>

/* A failed conversion must not return a coordinate that looks usable. */
static int probe(const PictureRect* src, const PictureRect* dst, int32_t angle,
                 int32_t x, int32_t y, int32_t result, int32_t want_x, int32_t want_y) {
    PicturePoint answer = {-7, -9};
    int32_t status = picture_map_v1(src, dst, angle, x, y, &answer);
    if (status == result && answer.x == want_x && answer.y == want_y) return 1;
    fprintf(stderr, "FAIL angle=%d input=%d,%d status=%d point=%d,%d wanted=%d %d,%d\n",
            (int)angle, (int)x, (int)y, (int)status, (int)answer.x, (int)answer.y,
            (int)result, (int)want_x, (int)want_y);
    return 0;
}

int main(int argc, char** argv) {
    int stretch = argc == 2 && strcmp(argv[1], "--stretch") == 0;
    if (argc != 1 && !stretch) return 2;
    PictureRect image = {0, 0, 1920, 1080};
    PictureRect fit = {0, 120, 1280, 720};
    if (stretch) { fit.y = 0; fit.height = 960; }
    if (!probe(&image, &fit, 0, 640, 480, PICTURE_OK, 960, 540) ||
        !probe(&image, &fit, 0, 640, 119, PICTURE_OUTSIDE, -7, -9) ||
        !probe(&image, &fit, 0, 0, 120, PICTURE_OK, 0, 0) ||
        !probe(&image, &fit, 0, 1280, 120, PICTURE_OUTSIDE, -7, -9) ||
        !probe(&image, &fit, 0, 0, 840, PICTURE_OUTSIDE, -7, -9) ||
        !probe(&image, &fit, 0, 1279, 839, PICTURE_OK, 1918, 1078)) return 1;

    PictureRect bad = {INT32_MAX, 0, 2, 1};
    PictureRect empty = {0, 0, 1, 0};
    PictureRect huge = {INT32_MIN, 0, INT32_MAX, 1};
    if (!probe(&bad, &fit, 0, 0, 120, PICTURE_INVALID, -7, -9) ||
        !probe(&image, &empty, 0, 0, 0, PICTURE_INVALID, -7, -9) ||
        !probe(&image, &fit, 45, 0, 120, PICTURE_INVALID, -7, -9) ||
        !probe(NULL, &fit, 0, 5, 205, PICTURE_INVALID, -7, -9) ||
        !probe(&huge, &huge, 0, -2, 0, PICTURE_OK, -2, 0) ||
        !probe(&huge, &huge, 0, INT32_MAX, 0, PICTURE_OUTSIDE, -7, -9) ||
        picture_map_v1(&image, &fit, 0, 10, 200, NULL) != PICTURE_INVALID) return 1;

    /* Expected labels after clockwise rotation of
         0 1 2
         3 4 5
       Each cell is drawn as a 2 by 2 square. Use a table, not the implementation formula. */
    const int labels[4][6] = {{0,1,2,3,4,5}, {3,0,4,1,5,2}, {5,4,3,2,1,0}, {2,5,1,4,0,3}};
    PictureRect crop = {-50, 8, 3, 2};
    for (int turn = 0; turn < 4; ++turn) {
        int cols = turn % 2 ? 2 : 3;
        PictureRect screen = {12, -6, cols * 2, (6 / cols) * 2};
        for (int row = 0; row < screen.height; ++row) {
            for (int col = 0; col < screen.width; ++col) {
                int id = labels[turn][(row / 2) * cols + col / 2];
                if (!probe(&crop, &screen, turn * 90, screen.x + col, screen.y + row,
                           PICTURE_OK, crop.x + id % 3, crop.y + id / 3)) return 1;
            }
        }
    }
    puts("PASS center=960,540 bars=outside rotations=4 points=96 boundaries=ok");
    return 0;
}
