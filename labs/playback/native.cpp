// FFmpeg 8.x. For the 160x96 yuv420p + 48 kHz mono PCM fixtures from media.py only.
// No audio endpoint, no video window. "surface" is a copy in this process.
extern "C" {
#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/error.h>
#include <libavutil/mathematics.h>
}
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

using Clock=std::chrono::steady_clock;
static void test(bool valid,const char* reason){if(!valid)throw std::runtime_error(reason);}
static void check(int code,const char* where){
    if(code>=0)return;
    char text[AV_ERROR_MAX_STRING_SIZE]{};
    av_strerror(code,text,sizeof(text));
    throw std::runtime_error(std::string(where)+": "+text);
}
template<typename T, void (*Free)(T**)>
struct Release {void operator()(T* p)const{Free(&p);}};
using Input=std::unique_ptr<AVFormatContext,Release<AVFormatContext,avformat_close_input>>;
using Decoder=std::unique_ptr<AVCodecContext,Release<AVCodecContext,avcodec_free_context>>;
using Packet=std::unique_ptr<AVPacket,Release<AVPacket,av_packet_free>>;
using Frame=std::unique_ptr<AVFrame,Release<AVFrame,av_frame_free>>;

struct Stream {
    int id=-1;
    AVRational base{};
    Decoder codec;
    Stream(AVFormatContext* input,AVMediaType type){
        const AVCodec* decoder=nullptr;
        id=av_find_best_stream(input,type,-1,-1,&decoder,0);
        check(id,"choose stream");
        auto* s=input->streams[id];
        base=s->time_base;
        codec.reset(avcodec_alloc_context3(decoder));
        test(codec!=nullptr,"decoder allocation");
        check(avcodec_parameters_to_context(codec.get(),s->codecpar),"parameters");
        codec->pkt_timebase=base;
        codec->thread_count=1;
        check(avcodec_open2(codec.get(),decoder,nullptr),"open decoder");
    }
    // Retry the SAME packet only if send has not yet accepted it.
    template<class Visit> void submit(AVPacket* packet,AVFrame* frame,Visit visit){
        bool accepted=false;
        while(!accepted){
            int send=avcodec_send_packet(codec.get(),packet);
            if(send==0) accepted=true;
            else if(send!=AVERROR(EAGAIN))check(send,"send");
            int output=0;
            for(;;){
                int got=avcodec_receive_frame(codec.get(),frame);
                if(got==AVERROR_EOF){
                    test(!packet && accepted,"early decoder end");
                    return;
                }
                if(got==AVERROR(EAGAIN)){
                    test(accepted || output!=0,"decoder stalled");
                    test(!accepted || packet!=nullptr,"drain incomplete");
                    break;
                }
                check(got,"receive");
                ++output;
                visit(*frame);
                av_frame_unref(frame);
            }
        }
    }
    std::int64_t milliseconds(const AVFrame& f)const{
        test(f.best_effort_timestamp!=AV_NOPTS_VALUE,"missing frame timestamp");
        return av_rescale_q(f.best_effort_timestamp,base,AVRational{1,1000});
    }
};

struct Output {
    Clock::time_point start;
    int pictures=0,drained=0,samples=0,last_loud=-48000;
    std::int64_t first=-1,last=-1,longest=0;
    std::vector<int> flashes,pulses;
    std::array<std::uint8_t,160*96> surface{};
    explicit Output(Clock::time_point t):start(t){}
    std::int64_t us() const{
        return std::chrono::duration_cast<std::chrono::microseconds>(Clock::now()-start).count();
    }
    int copy(const AVFrame& f){
        test(f.format==AV_PIX_FMT_YUV420P && f.width==160 && f.height==96 &&
             std::abs(f.linesize[0])>=160,"wrong video fixture");
        for(int y=0;y<f.height;y++)
            std::memcpy(surface.data()+160*y,f.data[0]+y*f.linesize[0],160);
        int id=0;
        for(int b=0;b<8;b++){
            auto value=surface[14*160+23+16*b];
            test(value<=90 || value>=175,"ambiguous id");
            id=(id<<1)|(value>=175);
        }
        return id;
    }
    void video(const AVFrame& f,std::int64_t pts,bool drain){
        auto decoded=us();
        int id=copy(f);
        auto submitted=us();
        test(id==pictures && pts==40*id,"video id or pts changed");
        if(pictures==0)first=submitted;
        if(last>=0)longest=std::max(longest,submitted-last);
        last=submitted;
        bool flash=surface[85*160+80]>175;
        if(flash)flashes.push_back(id);
        pictures++;
        if(drain)drained++;
        std::cout<<"V "<<id<<' '<<pts<<' '<<decoded<<' '<<submitted<<' '<<int(flash)<<' '<<int(drain)<<'\n';
    }
    void audio(const AVFrame& f,std::int64_t pts){
        test(f.format==AV_SAMPLE_FMT_S16 && f.sample_rate==48000 && f.ch_layout.nb_channels==1,
             "need mono 48 kHz signed 16-bit PCM");
        test(std::abs(pts*48-samples)<=48,"audio discontinuity above 1 ms");
        for(int i=0;i<f.nb_samples;++i,++samples){
            std::int16_t value=0;
            std::memcpy(&value,f.data[0]+2*i,2);
            if(std::abs(int(value))<4000) continue;
            if(samples-last_loud>4800) pulses.push_back(samples);
            last_loud=samples;
        }
    }
};

int main(int argc,char** argv){
    try{
        test(argc==2 || argc==3,"usage: native LOCAL_CLIP [seek_ms]");
        test(std::filesystem::is_regular_file(argv[1]),"expected a local fixture");
        Output out(Clock::now());
        AVFormatContext* opened=nullptr;
        AVDictionary* options=nullptr;
        av_dict_set(&options,"protocol_whitelist","file",0);
        int opened_code=avformat_open_input(&opened,argv[1],nullptr,&options);
        av_dict_free(&options);
        check(opened_code,"open file");
        Input in(opened);
        check(avformat_find_stream_info(in.get(),nullptr),"stream info");
        Stream video(in.get(),AVMEDIA_TYPE_VIDEO);
        Stream audio(in.get(),AVMEDIA_TYPE_AUDIO);
        Packet packet(av_packet_alloc());
        Frame frame(av_frame_alloc());
        test(packet && frame,"buffers");
        int r;
        while((r=av_read_frame(in.get(),packet.get()))>=0){
            if(packet->stream_index==video.id){
                video.submit(packet.get(),frame.get(),[&](const AVFrame& f){out.video(f,video.milliseconds(f),false);});
            }else if(packet->stream_index==audio.id){
                audio.submit(packet.get(),frame.get(),[&](const AVFrame& f){out.audio(f,audio.milliseconds(f));});
            }
            av_packet_unref(packet.get());
        }
        if(r!=AVERROR_EOF)check(r,"input");
        video.submit(nullptr,frame.get(),[&](const AVFrame& f){out.video(f,video.milliseconds(f),true);});
        audio.submit(nullptr,frame.get(),[&](const AVFrame& f){out.audio(f,audio.milliseconds(f));});
        test(out.pictures==50 && out.flashes==std::vector<int>({10,35}),"wrong frame or flash count");
        test(out.samples==96000 && out.pulses.size()==2,"wrong sample or pulse count");
        std::cout<<"SUMMARY frames="<<out.pictures<<" drain="<<out.drained<<" samples="<<out.samples
                 <<" first_surface_us="<<out.first<<" longest_copy_gap_us="<<out.longest
                 <<" pulse_samples="<<out.pulses[0]<<','<<out.pulses[1]
                 <<" audio_minus_video_ms="<<out.pulses[0]/48.0-400<<','<<out.pulses[1]/48.0-1400
                 <<" screen=unmeasured\n";
        if(argc==3){
            const int target=std::stoi(argv[2]);
            test(target>=0 && target<=1960,"seek in 0..1960 ms");
            const auto at=av_rescale_q(target,AVRational{1,1000},video.base);
            check(av_seek_frame(in.get(),video.id,at,AVSEEK_FLAG_BACKWARD),"seek");
            avcodec_flush_buffers(video.codec.get());
            avcodec_flush_buffers(audio.codec.get());
            int first=-1,dismissed=0;
            auto seek_frame=[&](const AVFrame& f){
                if(first>=0)return;
                auto pts=video.milliseconds(f);
                if(pts<target){++dismissed;return;}
                first=out.copy(f);
                test(pts==40*first,"wrong seek pixels");
            };
            // This second pass verifies the video landing frame only.
            while(first<0 && (r=av_read_frame(in.get(),packet.get()))>=0){
                if(packet->stream_index==video.id)video.submit(packet.get(),frame.get(),seek_frame);
                av_packet_unref(packet.get());
            }
            if(first<0) {
                if(r!=AVERROR_EOF)check(r,"seek read");
                video.submit(nullptr,frame.get(),seek_frame);
            }
            test(first==(target+39)/40,"wrong landing frame");
            std::cout<<"SEEK target_ms="<<target<<" skipped="<<dismissed<<" id="<<first
                     <<" pts_ms="<<40*first<<" audio_after_seek=unmeasured\n";
        }
    }catch(const std::exception& e){
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
