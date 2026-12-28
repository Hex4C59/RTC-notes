/* FFmpeg 8.1.1. Keep per-channel counts separate from byte counts. */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <inttypes.h>
#include <libavutil/channel_layout.h>
#include <libavutil/error.h>
#include <libswresample/swresample.h>

enum { IN_RATE = 48000, OUT_RATE = 44100, BLOCK = 480, CAP = 1024 };

int main(int argc, char **argv) {
    const int discard_tail = argc == 2 && strcmp(argv[1], "--drop-tail") == 0;
    if (argc != 1 && !discard_tail) {
        fprintf(stderr, "usage: swr_tail [--drop-tail]\n");
        return 2;
    }
    AVChannelLayout mono = AV_CHANNEL_LAYOUT_MONO;
    SwrContext *ctx = NULL;
    int result = 1;
    int total = 0, tail = 0;
    int16_t input[BLOCK], output[CAP];
    const uint8_t *src[] = { (const uint8_t *)input };
    uint8_t *dst[] = { (uint8_t *)output };
    int rc = swr_alloc_set_opts2(&ctx, &mono, AV_SAMPLE_FMT_S16, OUT_RATE,
                                 &mono, AV_SAMPLE_FMT_S16, IN_RATE, 0, NULL);
    if (rc < 0) goto error;
    rc = swr_init(ctx);
    if (rc < 0) goto error;

    /* 100 组各 10 ms。此处只验样本总数，不评价音质。 */
    for (int block = 0; block < 100; ++block) {
        for (int i = 0; i < BLOCK; ++i)
            input[i] = (int16_t)((block * BLOCK + i) % 1000 - 500);
        int64_t delay = swr_get_delay(ctx, IN_RATE);
        rc = swr_get_out_samples(ctx, BLOCK);
        if (rc < 0) goto error;
        if (rc > CAP) {
            fprintf(stderr, "increase CAP, need %d per channel\n", rc);
            goto cleanup;
        }
        /* 返回值才是本轮产生的有效样本数。 */
        rc = swr_convert(ctx, dst, CAP, src, BLOCK);
        if (rc < 0) goto error;
        total += rc;
        if (block < 2 || block == 99)
            printf("block=%d delay_in=%" PRId64 " got=%d total=%d\n", block, delay, rc, total);
    }
    printf("without_drain=%d\n", total);
    if (!discard_tail) {
        /* 文件结束后不再提供新样本。重复读取尾部直到返回零。 */
        for (;;) {
            rc = swr_convert(ctx, dst, CAP, NULL, 0);
            if (rc < 0) goto error;
            if (rc == 0) break;
            tail += rc;
            total += rc;
        }
    }
    printf("tail=%d total=%d expected=%d\n", tail, total, OUT_RATE);
    result = total == OUT_RATE ? 0 : 1;
    goto cleanup;
error:
    fprintf(stderr, "resampler: %s\n", av_err2str(rc));
cleanup:
    swr_free(&ctx);
    return result;
}
