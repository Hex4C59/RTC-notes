/* FFmpeg 8.1.1, libx264, C17。
 * 每张画面用 pts=0..23 标识。只写到本次新建的输出文件，保留每次送帧的返回值。 */
#include <inttypes.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <libavcodec/avcodec.h>
#include <libavutil/error.h>
#include <libavutil/opt.h>

enum { N = 24, W = 160, H = 96 };

struct stats {
    FILE *file;
    int packets, accepted, again, tail, seen[N];
};

static int paint(AVFrame *f, int n) {
    /* 已经送进去的图可能还被编码器引用。写下一张前先要可写的缓冲。 */
    int r = av_frame_make_writable(f);
    if (r < 0) return r;
    f->pts = n;
    for (int plane = 0; plane < 3; ++plane) {
        int width = plane ? W/2 : W, height = plane ? H/2 : H;
        for (int y = 0; y < height; ++y) {
            uint8_t *row = f->data[plane] + y * f->linesize[plane];
            memset(row, plane ? 128 : 24 + n * 8, (size_t)width);
        }
    }
    return 0;
}

/* 返回值保留 EAGAIN 与 EOF 的区别，调用方据此决定下一步。 */
static int pull(AVCodecContext *c, AVPacket *pkt, struct stats *s, int ending) {
    for (;;) {
        int r = avcodec_receive_packet(c, pkt);
        if (r < 0) return r;
        /* 此处只验证本例设置下的一图一包。不能把这个条件推广到所有编码器。 */
        if (pkt->pts < 0 || pkt->pts >= N || s->seen[pkt->pts] || pkt->size <= 0) {
            av_packet_unref(pkt);
            return AVERROR_INVALIDDATA;
        }
        if (fwrite(pkt->data, 1, (size_t)pkt->size, s->file) != (size_t)pkt->size) {
            av_packet_unref(pkt);
            return AVERROR(EIO);
        }
        s->seen[pkt->pts] = 1;
        ++s->packets;
        s->tail += ending;
        printf("%s pts=%" PRId64 " dts=%" PRId64 "\n", ending ? "tail" : "data",
               pkt->pts, pkt->dts);
        av_packet_unref(pkt); /* 本轮输出已写完，归还包内引用 */
    }
}

static int encode(AVCodecContext *c, AVFrame *f, AVPacket *pkt, struct stats *s,
                  int deferred, int no_tail, int skip) {
    for (int n = 0; n < N; ++n) {
        int r = paint(f, n);
        if (r < 0) return r;
        for (;;) {
            r = avcodec_send_frame(c, f);
            if (r == 0) {
                ++s->accepted;
                break;
            }
            if (r != AVERROR(EAGAIN)) return r;
            ++s->again;
            printf("input waiting pts=%d\n", n);
            int before = s->packets;
            r = pull(c, pkt, s, 0);
            if (r != AVERROR(EAGAIN)) return r;
            if (s->packets == before) return AVERROR_BUG; /* 两边都无进展 */
            if (skip && s->again == 1) {
                printf("deliberately skipped unaccepted pts=%d\n", n);
                break;
            }
            /* 正常路径保留 f 不动，重试同一张。 */
        }
        if (!deferred) {
            r = pull(c, pkt, s, 0);
            if (r != AVERROR(EAGAIN)) return r;
        }
    }
    /* 先取走可以立即拿到的包，单独统计真正需要结束信号才出来的部分。 */
    int r = pull(c, pkt, s, 0);
    if (r != AVERROR(EAGAIN)) return r;
    if (no_tail) return 0; /* 教学故障。没有送结束，也没有真正完成。 */
    r = avcodec_send_frame(c, NULL);
    if (r < 0) return r;
    r = pull(c, pkt, s, 1);
    if (r == AVERROR_EOF) {
        puts("encoder EOF");
        return 0;
    }
    return r;
}

int main(int argc, char **argv) {
    int late = argc == 3 && !strcmp(argv[2], "--defer");
    int no_tail = argc == 3 && !strcmp(argv[2], "--no-tail");
    int skip = argc == 3 && !strcmp(argv[2], "--skip");
    if (argc != 2 && !late && !no_tail && !skip) {
        fprintf(stderr, "usage: encode_tail NEW.h264 [--defer|--no-tail|--skip]\n");
        return 2;
    }
    av_log_set_level(AV_LOG_ERROR);
    const AVCodec *codec = avcodec_find_encoder_by_name("libx264");
    if (!codec) {
        fprintf(stderr, "libx264 encoder unavailable\n");
        return 2;
    }
    AVCodecContext *c = avcodec_alloc_context3(codec);
    AVPacket *pkt = av_packet_alloc();
    AVFrame *f = av_frame_alloc();
    struct stats s = {0};
    int result = 2, r = 0;
    if (!c || !pkt || !f) {
        r = AVERROR(ENOMEM);
        goto done;
    }
    c->width = W;
    c->height = H;
    c->pix_fmt = AV_PIX_FMT_YUV420P;
    c->time_base = (AVRational){1, 25};
    c->framerate = (AVRational){25, 1};
    c->gop_size = 12;
    c->max_b_frames = 2;
    c->thread_count = 1;
    r = av_opt_set(c->priv_data, "preset", "veryfast", 0);
    if (r < 0) goto done;
    r = av_opt_set(c->priv_data, "x264-params", "b-adapt=0:scenecut=0:rc-lookahead=6", 0);
    if (r < 0) goto done;
    r = avcodec_open2(c, codec, NULL);
    if (r < 0) goto done;
    f->format = c->pix_fmt;
    f->width = c->width;
    f->height = c->height;
    r = av_frame_get_buffer(f, 32);
    if (r < 0) goto done;
    s.file = fopen(argv[1], "wbx");
    if (!s.file) {
        perror("need a new output path");
        goto done;
    }
    r = encode(c, f, pkt, &s, late || skip, no_tail, skip);
    if (r < 0) goto done;
    int missing = 0;
    for (int i = 0; i < N; ++i) {
        if (!s.seen[i]) {
            printf("missing pts=%d\n", i);
            ++missing;
        }
    }
    printf("generated=%d accepted=%d packets=%d tail=%d send_again=%d missing=%d\n",
           N, s.accepted, s.packets, s.tail, s.again, missing);
    result = (missing || s.accepted != N || no_tail) ? 1 : 0;
    if ((late || skip) && !s.again) {
        fprintf(stderr, "this build did not exercise send EAGAIN\n");
        result = 2;
    }
done:
    if (r < 0) {
        char text[AV_ERROR_MAX_STRING_SIZE];
        av_strerror(r, text, sizeof(text));
        fprintf(stderr, "encode error: %s\n", text);
    }
    if (s.file && fclose(s.file) != 0) result = 2;
    av_packet_free(&pkt);
    av_frame_free(&f);
    avcodec_free_context(&c);
    return result;
}
