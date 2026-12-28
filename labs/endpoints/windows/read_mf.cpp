// Exercise only. Fixed local file, no camera, audio output, URL or graphics device.
#include <windows.h>
#include <mfapi.h>
#include <mfidl.h>
#include <mfreadwrite.h>
#include <wrl/client.h>
#include <cstdint>
#include <filesystem>
#include <iostream>
#include <stdexcept>
#include <string_view>

using Microsoft::WRL::ComPtr;

static void check(HRESULT code, const char* where) {
    if (FAILED(code)) {
        std::cerr << where << " hr=0x" << std::hex << static_cast<unsigned long>(code)
                  << std::dec << '\n';
        throw std::runtime_error("Media Foundation step failed");
    }
}
struct Com {
    Com() { check(CoInitializeEx(nullptr, COINIT_MULTITHREADED), "COM startup"); }
    Com(const Com&) = delete;
    ~Com() { CoUninitialize(); }
};
struct Framework {
    Framework() { check(MFStartup(MF_VERSION, MFSTARTUP_NOSOCKET), "MFStartup"); }
    Framework(const Framework&) = delete;
    ~Framework() { MFShutdown(); }
};
struct ReadRows {
    ComPtr<IMF2DBuffer2> view;
    BYTE *first{}, *start{};
    LONG pitch{};
    DWORD length{};
    explicit ReadRows(IMFMediaBuffer* buffer) {
        check(buffer->QueryInterface(IID_PPV_ARGS(&view)), "2D system-memory view");
        check(view->Lock2DSize(MF2DBuffer_LockFlags_Read, &first, &pitch, &start, &length),
              "Lock2DSize");
    }
    ReadRows(const ReadRows&) = delete;
    ~ReadRows() { view->Unlock2D(); }
    BYTE at(int x, int y, bool ignore_pitch) const {
        if (ignore_pitch) {
            // Model the wrong calculation without reading padding or driver-private bytes.
            if (pitch < 160) throw std::runtime_error("pitch unsuitable for fault model");
            const auto wrong = y * 160 + x;
            x = wrong % pitch;
            y = wrong / pitch;
            if (x >= 160) return 16;
        }
        const auto offset = static_cast<std::int64_t>(first - start)
                          + static_cast<std::int64_t>(y) * (ignore_pitch ? 160 : pitch);
        if (x < 0 || x >= 160 || y < 0 || y >= 96 || offset < 0 || offset + 160 > length)
            throw std::runtime_error("row out of bounds");
        return start[offset + x];
    }
};

static int run(bool ignore_pitch) {
    Com com;
    Framework framework;
    auto path = std::filesystem::absolute(L"lesson.mp4");
    if (!std::filesystem::is_regular_file(path))
        throw std::runtime_error("expected a local lesson.mp4");
    ComPtr<IMFAttributes> settings;
    check(MFCreateAttributes(&settings, 2), "settings");
    check(settings->SetUINT32(MF_READWRITE_ENABLE_HARDWARE_TRANSFORMS, FALSE), "disable hardware MFT");
    check(settings->SetUINT32(MF_SOURCE_READER_DISABLE_DXVA, TRUE), "disable DXVA");
    ComPtr<IMFSourceReader> reader;
    check(MFCreateSourceReaderFromURL(path.c_str(), settings.Get(), &reader), "open local MP4");
    constexpr DWORD video = static_cast<DWORD>(MF_SOURCE_READER_FIRST_VIDEO_STREAM);
    check(reader->SetStreamSelection(static_cast<DWORD>(MF_SOURCE_READER_ALL_STREAMS), FALSE), "select none");
    check(reader->SetStreamSelection(video, TRUE), "select video");
    ComPtr<IMFMediaType> want;
    check(MFCreateMediaType(&want), "output type");
    check(want->SetGUID(MF_MT_MAJOR_TYPE, MFMediaType_Video), "major");
    check(want->SetGUID(MF_MT_SUBTYPE, MFVideoFormat_NV12), "subtype");
    check(reader->SetCurrentMediaType(video, nullptr, want.Get()), "request NV12");
    ComPtr<IMFMediaType> have;
    check(reader->GetCurrentMediaType(video, &have), "actual type");
    UINT32 w{}, h{};
    GUID format{};
    check(have->GetGUID(MF_MT_SUBTYPE, &format), "actual subtype");
    check(MFGetAttributeSize(have.Get(), MF_MT_FRAME_SIZE, &w, &h), "actual dimensions");
    if (w != 160 || h != 96 || format != MFVideoFormat_NV12)
        throw std::runtime_error("expected 160x96 NV12 fixture");

    int count = 0;
    bool eos = false;
    for (int step = 0; step < 200 && !eos; ++step) {
        ComPtr<IMFSample> sample;
        DWORD flags{}, index{};
        LONGLONG time{};
        check(reader->ReadSample(video, 0, &index, &flags, &time, &sample), "ReadSample");
        if (flags & (MF_SOURCE_READERF_ERROR | MF_SOURCE_READERF_CURRENTMEDIATYPECHANGED |
                     MF_SOURCE_READERF_NATIVEMEDIATYPECHANGED))
            throw std::runtime_error("unexpected error or format change");
        eos = (flags & MF_SOURCE_READERF_ENDOFSTREAM) != 0;
        if (!sample) {
            std::cout << "event flags=" << flags << " time=" << time << '\n';
            continue;
        }
        DWORD buffers{};
        check(sample->GetBufferCount(&buffers), "buffer count");
        if (buffers != 1) throw std::runtime_error("expected one 2D buffer");
        ComPtr<IMFMediaBuffer> buf;
        check(sample->GetBufferByIndex(0, &buf), "get buffer");
        ReadRows rows(buf.Get());
        unsigned number = 0;
        for (int bit = 0; bit < 8; ++bit) {
            BYTE y = rows.at(23 + 16 * bit, 14, ignore_pitch);
            if (y > 90 && y < 175) throw std::runtime_error("unclear ID");
            number = (number << 1) | (y >= 175);
        }
        std::cout << "frame " << number << ' ' << time << ' ' << rows.pitch
                  << ' ' << (rows.at(80, 85, ignore_pitch) > 175) << '\n';
        ++count; // Unlock the view before releasing buf and sample at block exit.
    }
    if (!eos || count != 50) throw std::runtime_error("expected 50 frames and stream end");
    std::cout << "end " << count << '\n';
    return 0;
}

int main(int argc, char** argv) {
    const bool fault = argc == 2 && std::string_view(argv[1]) == "--ignore-pitch";
    if (argc > 1 && !fault) { std::cerr << "usage: read_mf [--ignore-pitch]\n"; return 2; }
    try { return run(fault); }
    catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
}
