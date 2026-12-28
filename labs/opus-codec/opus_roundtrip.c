/* Teaching lab: libopus 1.6.1, mono s16le / 16 kHz / 20 ms.
 * One persistent encoder per stream; one decoder per comparison path.
 * The driver reserves a new output directory before calling this program. */
#include <opus.h>
#include "../media-file/new_file.h"
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define RATE 16000
#define FRAME 320
#define MAX_BYTES 1500
#define MAX_FRAMES 1000

typedef struct { unsigned char data[MAX_BYTES]; int bytes; int lbrr; } Packet;
static void fail(const char *what) { fprintf(stderr, "%s\n", what); exit(1); }
static void check(int code) { if (code < 0) fail(opus_strerror(code)); }
static FILE *new_file(const char *dir, const char *name) {
    char path[4096];
    if (snprintf(path, sizeof(path), "%s/%s", dir, name) >= (int)sizeof(path)) fail("output path too long");
    FILE *f = lab_new_file(path);
    if (!f) { perror(path); exit(1); }
    return f;
}
static void write_pcm(FILE *f, const opus_int16 *pcm, int samples) {
    for (int i=0; i<samples; ++i) {
        unsigned value=(uint16_t)pcm[i];
        if (fputc(value & 255, f)==EOF || fputc(value >> 8, f)==EOF) fail("PCM write failed");
    }
}
static int encode(const opus_int16 *pcm, int count, int fec, int bitrate, Packet *packets, FILE *csv, int *lookahead) {
    int error, total=0;
    OpusEncoder *enc=opus_encoder_create(RATE, 1, OPUS_APPLICATION_VOIP, &error);
    check(error); if (!enc) fail("encoder allocation failed");
    check(opus_encoder_ctl(enc, OPUS_SET_BITRATE(bitrate)));
    check(opus_encoder_ctl(enc, OPUS_SET_SIGNAL(OPUS_SIGNAL_VOICE)));
    check(opus_encoder_ctl(enc, OPUS_SET_MAX_BANDWIDTH(OPUS_BANDWIDTH_WIDEBAND)));
    check(opus_encoder_ctl(enc, OPUS_SET_COMPLEXITY(5)));
    check(opus_encoder_ctl(enc, OPUS_SET_DTX(0)));
    check(opus_encoder_ctl(enc, OPUS_SET_PACKET_LOSS_PERC(20)));
    check(opus_encoder_ctl(enc, OPUS_SET_INBAND_FEC(fec)));
    check(opus_encoder_ctl(enc, OPUS_GET_LOOKAHEAD(lookahead)));
    for (int i=0; i<count; ++i) {
        int n=opus_encode(enc, pcm+i*FRAME, FRAME, packets[i].data, MAX_BYTES);
        check(n); packets[i].bytes=n;
        packets[i].lbrr=opus_packet_has_lbrr(packets[i].data,n);
        check(packets[i].lbrr);
        int duration=opus_packet_get_nb_samples(packets[i].data,n,RATE);
        check(duration); if (duration!=FRAME) fail("unexpected packet duration");
        total+=n;
        fprintf(csv,"encode_%s,%d,%d,%d,%d,normal,%d\n",fec ? "fec_on":"fec_off",i,FRAME,n,packets[i].lbrr,i);
    }
    opus_encoder_destroy(enc);
    return total;
}
static int decode(const Packet *packets, int count, int lost, int span, int late, int mode, const char *dir, FILE *csv) {
    const char *names[]={"normal","plc","fec_request"};
    char file[64]; snprintf(file,sizeof(file),"%s.s16le",names[mode]);
    FILE *out=new_file(dir,file);
    int error,total=0;
    OpusDecoder *dec=opus_decoder_create(RATE,1,&error);
    check(error); if (!dec) fail("decoder allocation failed");
    for (int i=0; i<count; ++i) {
        opus_int16 pcm[FRAME]; int n,input=i; const char *method="normal";
        /* In a burst only the final gap has an immediately following input.
         * "late" means too late for that gap, still on time for its own slot. */
        int missing = i>=lost && i<lost+span;
        if (missing && (mode==1 || (mode==2 && (i+1<lost+span || late)))) {
            n=opus_decode(dec,NULL,0,pcm,FRAME,0); input=-1; method="plc";
        } else if (missing && mode==2) {
            /* Decode the missing time interval first; on the next iteration
             * decode the next available packet normally with THIS SAME decoder state. */
            input=i+1;
            n=opus_decode(dec,packets[input].data,packets[input].bytes,pcm,FRAME,1);
            method=packets[input].lbrr ? "fec_from_next":"fec_request_plc_fallback";
        } else n=opus_decode(dec,packets[i].data,packets[i].bytes,pcm,FRAME,0);
        check(n); if (n!=FRAME) fail("decoded duration mismatch");
        write_pcm(out,pcm,n); total+=n;
        fprintf(csv,"decode_%s,%d,%d,%d,%d,%s,%d\n",names[mode],i,n,input<0 ? 0:packets[input].bytes,input<0 ? 0:packets[input].lbrr,method,input);
    }
    opus_decoder_destroy(dec);
    if (fclose(out)!=0) fail("PCM close failed");
    return total;
}
int main(int argc, char **argv) {
    if (argc!=4 && argc!=6 && argc!=8) fail("usage: opus_roundtrip INPUT.s16le NEW_OUTPUT_DIRECTORY LOSS_INDEX [16000|24000 on|off [1|3 before|late]]");
    int bitrate=24000, use_fec=1;
    int span=1, late=0;
    if (argc==8) {
        if (strcmp(argv[6],"3")==0) span=3;
        else if (strcmp(argv[6],"1")!=0) fail("choose 1 or 3 missing frames");
        if (strcmp(argv[7],"late")==0) late=1;
        else if (strcmp(argv[7],"before")!=0) fail("choose before or late");
    }
    if (argc>=6) {
        if (strcmp(argv[4],"16000")==0) bitrate=16000;
        else if (strcmp(argv[4],"24000")!=0) fail("choose 16000 or 24000 bit/s");
        if (strcmp(argv[5],"off")==0) use_fec=0;
        else if (strcmp(argv[5],"on")!=0) fail("choose on or off for decode source");
    }
    char *end; errno=0; long lost=strtol(argv[3],&end,10);
    if (errno || end==argv[3] || *end || lost<0 || lost>=MAX_FRAMES) fail("invalid loss index");
    FILE *input=fopen(argv[1],"rb"); if (!input) { perror(argv[1]); return 1; }
    opus_int16 *pcm=malloc(MAX_FRAMES*FRAME*sizeof(*pcm)); if (!pcm) fail("allocation failed");
    int samples=0,a,b;
    while ((a=fgetc(input))!=EOF) {
        b=fgetc(input); if (b==EOF) fail("odd PCM byte count");
        if (samples==MAX_FRAMES*FRAME) fail("input exceeds 20 second teaching limit");
        unsigned u=(unsigned)a|((unsigned)b<<8);
        pcm[samples++]=(opus_int16)(u>=32768 ? (int)u-65536:(int)u);
    }
    if (ferror(input)) fail("PCM read failed");
    if (fclose(input) != 0) fail("PCM input close failed");
    if (samples==0 || samples%FRAME) fail("PCM must contain complete 20 ms frames");
    int count=samples/FRAME; if (lost+span>=count) fail("loss index needs a following packet");
    Packet *on=calloc((size_t)count,sizeof(*on)),*off=calloc((size_t)count,sizeof(*off));
    if (!on || !off) fail("packet allocation failed");
    FILE *csv=new_file(argv[2],"frames.csv");
    fprintf(csv,"path,index,samples_per_channel,encoded_bytes,has_lbrr,method,input_packet_index\n");
    int lookahead_on,lookahead_off;
    int bytes_off=encode(pcm,count,0,bitrate,off,csv,&lookahead_off);
    int bytes_on=encode(pcm,count,1,bitrate,on,csv,&lookahead_on);
    Packet *chosen=use_fec ? on : off;
    int decoded[3];
    for (int mode=0;mode<3;++mode) decoded[mode]=decode(chosen,count,(int)lost,span,late,mode,argv[2],csv);
    if (fclose(csv)!=0) fail("CSV close failed");
    printf("{\"runtime_version\":\"%s\",\"sample_rate_hz\":%d,\"channels\":1,\"frame_samples\":%d,\"frames\":%d,\"loss_index\":%ld,\"span\":%d,\"late\":%d,\"bitrate_bit_s\":%d,\"decode_source\":\"%s\",\"fec_off_bytes\":%d,\"fec_on_bytes\":%d,\"lookahead_on_samples\":%d,\"lookahead_off_samples\":%d,\"next_packet_has_lbrr\":%d,\"decoded_samples\":[%d,%d,%d]}\n",opus_get_version_string(),RATE,FRAME,count,lost,span,late,bitrate,use_fec ? "on":"off",bytes_off,bytes_on,lookahead_on,lookahead_off,chosen[lost+span].lbrr,decoded[0],decoded[1],decoded[2]);
    free(on); free(off); free(pcm); return 0;
}
