/* FFmpeg 8.1 练习：选定视频流的 send/receive 与 EOF drain。
 * 默认统计解码帧；--yuv PATH 可导出紧密排列的 yuv420p。
 * 不渲染、不播放音频，不处理实时网络恢复。 */
#include <errno.h>
#include <inttypes.h>
#include "../media-file/new_file.h"
#include <stdio.h>
#include <string.h>
#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/error.h>
#include <libavutil/pixdesc.h>
#include <libavutil/imgutils.h>
#include <libavutil/mem.h>

static FILE *raw_output = NULL;
static int raw_width = 0, raw_height = 0;

/* align=1 去除每行填充；不把 width*height 当作 data[0] 的连续大小。 */
static int write_yuv(AVFrame *frame) {
    if (!raw_output) return 0;
    if (frame->format != AV_PIX_FMT_YUV420P || frame->width % 2 || frame->height % 2)
        return AVERROR(EINVAL);
    if (raw_width && (raw_width != frame->width || raw_height != frame->height))
        return AVERROR(EINVAL);
    raw_width = frame->width; raw_height = frame->height;
    int size = av_image_get_buffer_size(AV_PIX_FMT_YUV420P, raw_width, raw_height, 1);
    if (size < 0) return size;
    uint8_t *buffer = av_malloc((size_t)size);
    if (!buffer) return AVERROR(ENOMEM);
    const uint8_t *planes[4] = {frame->data[0], frame->data[1], frame->data[2], frame->data[3]};
    int ret = av_image_copy_to_buffer(buffer, size, planes, frame->linesize,
                                     AV_PIX_FMT_YUV420P, raw_width, raw_height, 1);
    if (ret >= 0 && fwrite(buffer, 1, (size_t)ret, raw_output) != (size_t)ret)
        ret = AVERROR(EIO);
    av_free(buffer);
    return ret < 0 ? ret : 0;
}

static int receive_available(AVCodecContext *codec, AVFrame *frame,
                             int *total, const char *phase) {
    for (;;) {
        int ret = avcodec_receive_frame(codec, frame);
        if (ret < 0) return ret;
        const char *format = av_get_pix_fmt_name((enum AVPixelFormat)frame->format);
        printf("phase=%s frame=%d pts=%" PRId64 " size=%dx%d format=%s\n",
               phase, ++*total, frame->best_effort_timestamp,
               frame->width, frame->height, format ? format : "unknown");
        int written = write_yuv(frame);
        av_frame_unref(frame);
        if (written < 0) return written;
    }
}

/* EAGAIN 时保留同一个 packet，先取输出，再重试原输入。 */
static int submit(AVCodecContext *codec, AVPacket *packet, AVFrame *frame,
                  int *total, const char *phase) {
    for (;;) {
        int ret = avcodec_send_packet(codec, packet);
        if (ret != AVERROR(EAGAIN)) return ret;
        printf("send_eagain phase=%s pending_input_preserved=1\n", phase);
        int before = *total;
        ret = receive_available(codec, frame, total, phase);
        if (ret != AVERROR(EAGAIN)) return ret;
        if (*total == before) return AVERROR(EINVAL); /* 状态不推进则明确失败。 */
    }
}

int main(int argc, char **argv) {
    AVFormatContext *input = NULL;
    AVCodecContext *codec = NULL;
    AVPacket *packet = NULL;
    AVFrame *frame = NULL;
    const AVCodec *decoder = NULL;
    const char *stage = "arguments";
    int ret = 0, stream = -1, total = 0, before_drain = 0;
    int defer_receive = 0;
    const char *output_path = NULL;
    if (argc < 2) {
        fprintf(stderr, "usage: %s INPUT [--defer-receive] [--yuv PATH]\n", argv[0]);
        return 2;
    }
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "--defer-receive")) defer_receive = 1;
        else if (!strcmp(argv[i], "--yuv") && i + 1 < argc) output_path = argv[++i];
        else { fprintf(stderr, "invalid argument: %s\n", argv[i]); return 2; }
    }
    if (output_path && !strcmp(output_path, argv[1])) {
        fprintf(stderr, "input and output paths must differ\n"); return 2;
    }
    stage = "open_yuv_output";
    /* 只新建文件。若错误退出，保留不完整的输出供排查，下一次另选新名字。 */
    if (output_path && !(raw_output = lab_new_file(output_path))) {
        ret = AVERROR(errno); goto done;
    }
    printf("runtime_ffmpeg=%s\n", av_version_info());
    stage = "open_input";
    if ((ret = avformat_open_input(&input, argv[1], NULL, NULL)) < 0) goto done;
    stage = "stream_info";
    if ((ret = avformat_find_stream_info(input, NULL)) < 0) goto done;
    stage = "select_video";
    stream = av_find_best_stream(input, AVMEDIA_TYPE_VIDEO, -1, -1, &decoder, 0);
    if (stream < 0) { ret = stream; goto done; }
    codec = avcodec_alloc_context3(decoder);
    packet = av_packet_alloc();
    frame = av_frame_alloc();
    stage = "allocate";
    if (!codec || !packet || !frame) { ret = AVERROR(ENOMEM); goto done; }
    stage = "copy_parameters";
    if ((ret = avcodec_parameters_to_context(codec, input->streams[stream]->codecpar)) < 0) goto done;
    stage = "open_decoder";
    if ((ret = avcodec_open2(codec, decoder, NULL)) < 0) goto done;
    printf("video_stream=%d decoder=%s time_base=%d/%d\n", stream, decoder->name,
           input->streams[stream]->time_base.num, input->streams[stream]->time_base.den);
    while ((ret = av_read_frame(input, packet)) >= 0) {
        if (packet->stream_index == stream) {
            stage = "send_packet";
            ret = submit(codec, packet, frame, &total, "input");
            if (ret < 0) goto done;
            /* 此处 send 已接受，才解除调用方的 packet 引用。 */
            av_packet_unref(packet);
            if (!defer_receive) {
                stage = "receive_frame";
                ret = receive_available(codec, frame, &total, "input");
                if (ret != AVERROR(EAGAIN)) goto done;
            }
        } else av_packet_unref(packet);
    }
    stage = "read_input";
    if (ret != AVERROR_EOF) goto done;
    before_drain = total;
    printf("input_eof frames_before_drain=%d\n", before_drain);
    stage = "send_drain";
    ret = submit(codec, NULL, frame, &total, "drain");
    if (ret < 0) goto done;
    stage = "receive_drain";
    ret = receive_available(codec, frame, &total, "drain");
    if (ret != AVERROR_EOF) {
        if (ret == AVERROR(EAGAIN)) ret = AVERROR(EINVAL);
        goto done;
    }
    printf("output_eof total_frames=%d frames_after_input_eof=%d\n", total, total - before_drain);
    ret = 0;
done:
    if (raw_output) {
        if (fclose(raw_output) != 0 && ret == 0) { stage = "close_yuv_output"; ret = AVERROR(errno); }
        raw_output = NULL;
    }
    if (ret < 0) {
        char error[AV_ERROR_MAX_STRING_SIZE];
        av_strerror(ret, error, sizeof error);
        fprintf(stderr, "stage=%s error=%s\n", stage, error);
    }
    av_frame_free(&frame);
    av_packet_free(&packet);
    avcodec_free_context(&codec);
    avformat_close_input(&input);
    return ret < 0 ? 1 : 0;
}
