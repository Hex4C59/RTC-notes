// Same 2 s input, followed by 2 s of zeroes. No RTP transport here.
#include <opus.h>
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <memory>
#include <stdexcept>
#include <vector>

using Samples = std::vector<opus_int16>;
using Clock = std::chrono::steady_clock;
constexpr int rate = 16000;
struct Plan {
    const char *name;
    int ms, complexity, dtx, vbr;
};
constexpr Plan plans[] = {
    {"base", 20, 5, 0, 1}, {"short", 10, 5, 0, 1},
    {"simple", 20, 1, 0, 1}, {"complex", 20, 10, 0, 1},
    {"quiet", 20, 5, 1, 1}, {"fixed", 20, 5, 0, 0},
};

static Samples load() {
    std::ifstream file("input.s16le", std::ios::binary);
    if (!file) throw std::runtime_error("missing input.s16le");
    Samples pcm(4 * rate);
    for (int i = 0; i < 2 * rate; ++i) {
        int lo = file.get(), hi = file.get();
        if (lo < 0 || hi < 0) throw std::runtime_error("short input");
        int v = lo + hi * 256;
        pcm[i] = static_cast<opus_int16>(v < 32768 ? v : v - 65536);
    }
    if (file.get() >= 0 || file.bad()) throw std::runtime_error("input length or I/O");
    return pcm;  // vector filled the last 32000 samples with zeros
}

static void check(int rc) {
    if (rc < 0) throw std::runtime_error(opus_strerror(rc));
}

static void run(const Samples& pcm, Plan p, int trial) {
    int error = 0;
    std::unique_ptr<OpusEncoder, decltype(&opus_encoder_destroy)> encoder(
        opus_encoder_create(rate, 1, OPUS_APPLICATION_VOIP, &error), opus_encoder_destroy);
    check(error);
    auto *e = encoder.get();
    if (!e) throw std::runtime_error("encoder");
    check(opus_encoder_ctl(e, OPUS_SET_BITRATE(24000)));
    check(opus_encoder_ctl(e, OPUS_SET_SIGNAL(OPUS_SIGNAL_VOICE)));
    check(opus_encoder_ctl(e, OPUS_SET_MAX_BANDWIDTH(OPUS_BANDWIDTH_WIDEBAND)));
    check(opus_encoder_ctl(e, OPUS_SET_PACKET_LOSS_PERC(20)));
    check(opus_encoder_ctl(e, OPUS_SET_INBAND_FEC(1)));
    check(opus_encoder_ctl(e, OPUS_SET_COMPLEXITY(p.complexity)));
    check(opus_encoder_ctl(e, OPUS_SET_DTX(p.dtx)));
    check(opus_encoder_ctl(e, OPUS_SET_VBR(p.vbr)));
    opus_int32 ahead = 0;
    check(opus_encoder_ctl(e, OPUS_GET_LOOKAHEAD(&ahead)));
    const int step = rate * p.ms / 1000;
    std::array<unsigned char, 4000> packet{};
    for (int start = 0; start < int(pcm.size()); start += step) {
        auto begin = Clock::now();
        int size = opus_encode(e, pcm.data()+start, step, packet.data(), int(packet.size()));
        auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-begin);
        check(size);
        if (size == 0 || opus_packet_get_nb_samples(packet.data(), size, rate) != step)
            throw std::runtime_error("packet duration");
        opus_int32 in_dtx = 0;
        check(opus_encoder_ctl(e, OPUS_GET_IN_DTX(&in_dtx)));
        std::cout << p.name << ',' << trial << ',' << p.ms << ',' << p.complexity << ','
                  << p.dtx << ',' << p.vbr << ',' << start << ',' << step << ','
                  << ahead << ',' << size << ',' << in_dtx << ',' << ns.count() << '\n';
    }
}

int main() try {
    const Samples pcm = load();
    std::cerr << opus_get_version_string() << '\n';
    std::cout << "plan,trial,ms,complexity,dtx,vbr,first_sample,samples,ahead,bytes,in_dtx,ns\n";
    for (int trial = 0; trial < 3; ++trial)
        for (const auto& plan : plans) run(pcm, plan, trial);
    return std::cout.flush() ? 0 : 1;
} catch (const std::exception& e) {
    std::cerr << e.what() << '\n';
    return 1;
}
