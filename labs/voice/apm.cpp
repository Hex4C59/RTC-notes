// Ubuntu 24.04 libwebrtc-audio-processing-dev 0.3.1 only.
// One offline synthetic test per process. No stream or device I/O.
#include <webrtc/modules/audio_processing/include/audio_processing.h>
#include <webrtc/modules/interface/module_common_types.h>
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>

static void check(int code, const char* op) {
    if (code != webrtc::AudioProcessing::kNoError)
        throw std::runtime_error(std::string(op) + " code=" + std::to_string(code));
}

int main(int argc, char** argv) {
    try {
        if (argc != 2) throw std::runtime_error("choose vad/aec/wrong/ns/agc/all");
        std::string mode(argv[1]);
        bool aec = mode == "aec" || mode == "wrong" || mode == "all";
        bool ns = mode == "ns" || mode == "all";
        bool agc = mode == "agc" || mode == "all";
        if (!aec && !ns && !agc && mode != "vad") throw std::runtime_error("mode");
        using APM = webrtc::AudioProcessing;
        std::unique_ptr<APM> apm(APM::Create());
        if (!apm) throw std::runtime_error("create APM");
        if (aec) {
            check(apm->echo_cancellation()->enable_drift_compensation(false), "drift");
            check(apm->echo_cancellation()->Enable(true), "AEC");
        }
        if (ns) {
            check(apm->noise_suppression()->set_level(webrtc::NoiseSuppression::kHigh), "NS level");
            check(apm->noise_suppression()->Enable(true), "NS");
        }
        if (agc) {
            auto* gain = apm->gain_control();
            check(gain->set_mode(webrtc::GainControl::kAdaptiveDigital), "AGC mode");
            check(gain->set_target_level_dbfs(6), "target");
            check(gain->set_compression_gain_db(12), "gain");
            check(gain->enable_limiter(true), "limiter");
            check(gain->Enable(true), "AGC");
        }
        check(apm->voice_detection()->Enable(true), "VAD");
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        for (int n=0; n<1200; ++n) {
            std::array<int16_t,160> ref{}, mic{};
            for (auto& v : ref) if (!(std::cin>>v)) throw std::runtime_error("short reference");
            for (auto& v : mic) if (!(std::cin>>v)) throw std::runtime_error("short input");
            if (mode=="wrong") ref.fill(0); // same microphone, no useful reference
            webrtc::AudioFrame render, capture;
            render.UpdateFrame(1, n*160, ref.data(), 160, 16000, webrtc::AudioFrame::kNormalSpeech,
                               webrtc::AudioFrame::kVadUnknown);
            capture.UpdateFrame(2, n*160, mic.data(), 160, 16000, webrtc::AudioFrame::kNormalSpeech,
                                webrtc::AudioFrame::kVadUnknown);
            check(apm->ProcessReverseStream(&render), "playback reference");
            if (aec) check(apm->set_stream_delay_ms(40), "combined device delay");
            check(apm->ProcessStream(&capture), "capture");
            if (capture.samples_per_channel_ != 160 || capture.num_channels_ != 1)
                throw std::runtime_error("unexpected output format");
            std::cout << n << ' ' << int(apm->voice_detection()->stream_has_voice());
            for (int i=0; i<160; ++i) std::cout << ' ' << capture.data_[i];
            std::cout << '\n';
        }
        std::string extra;
        if (std::cin>>extra) throw std::runtime_error("extra input");
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
