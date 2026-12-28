/* C11：只演示后续 FFmpeg 程序用到的对象、地址、指针和返回值。 */
#include <stdio.h>
#include <stdlib.h>
struct Frame { int width; int height; };
static int create_frame(struct Frame **out) {
    struct Frame *created = malloc(sizeof *created);
    if (created == NULL) return -1;
    created->width = 320; created->height = 180; *out = created;
    return 0;
}
int main(void) {
    struct Frame *frame = NULL;
    int ret = create_frame(&frame);
    if (ret < 0) { fprintf(stderr, "allocation failed\n"); return 1; }
    printf("width=%d height=%d\n", frame->width, frame->height);
    free(frame); frame = NULL;
    printf("released=%d\n", frame == NULL);
    return 0;
}
