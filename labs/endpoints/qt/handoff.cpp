// Real Qt event delivery and off-screen QWidget painting. No decoder or real display.
#include <QApplication>
#include <QCoreApplication>
#include <QEvent>
#include <QImage>
#include <QMetaObject>
#include <QPainter>
#include <QThread>
#include <QWidget>
#include <array>
#include <iostream>
#include <memory>
#include <string>
#include <thread>

class Canvas final : public QWidget {
    QImage image;
public:
    int room = 8, window = 2;
    int shown = 0, skipped = 0;
    bool failed = false;
    Canvas() { resize(3, 2); }

    void arrive(int session, int surface, QImage pixels, bool accept_old) {
        if (QThread::currentThread() != thread()) {
            std::cerr << "wrong thread\n";
            failed = true;
            return;
        }
        if (!accept_old && (session != room || surface != window)) {
            ++skipped;
            std::cout << "skip " << session << " " << surface << '\n';
            return;
        }
        image = std::move(pixels);
        QImage result(size(), QImage::Format_ARGB32);
        result.fill(Qt::black);
        render(&result);
        ++shown;
        for (int y = 0; y < 2; ++y) {
            for (int x = 0; x < 3; ++x) {
                const int actual = result.pixelColor(x, y).red();
                const int want = 10 + y * 120 + x * 10;
                if (actual != want) failed = true;
            }
        }
        std::cout << "paint " << session << " " << surface << " corners="
                  << result.pixelColor(0, 0).red() << ","
                  << result.pixelColor(2, 1).red() << '\n';
    }

protected:
    void paintEvent(QPaintEvent*) override {
        QPainter draw(this);
        draw.drawImage(0, 0, image);
    }
};

int main(int argc, char** argv) {
    qputenv("QT_QPA_PLATFORM", "offscreen");
    QApplication app(argc, argv);
    const std::string mode = argc == 1 ? "safe" : argv[1];
    if (mode != "safe" && mode != "borrow" && mode != "old" && mode != "destroy")
        return 2;
    // Keep the borrowed storage alive even for the intentional wrong-image example.
    alignas(4) std::array<uchar, 8> scratch{};
    auto receiver = std::make_unique<Canvas>();
    Canvas* target = receiver.get();
    auto witness = std::make_shared<int>(1);
    std::weak_ptr<int> observer = witness;
    bool posted = true;
    std::thread decoder([&] {
        auto publish = [&](int session, int window, uchar base) {
            scratch = {base, 20, 30, 0, 130, 140, 150, 0};
            QImage view(scratch.data(), 3, 2, 4, QImage::Format_Grayscale8);
            QImage output = mode == "borrow" ? view : view.copy();
            posted &= QMetaObject::invokeMethod(target,
                [target, session, window, output, witness, old = mode == "old"] {
                    (void)witness;
                    target->arrive(session, window, output, old);
                }, Qt::QueuedConnection);
        };
        publish(7, 2, 70);
        publish(8, 1, 80);
        publish(8, 2, 10);
        scratch.fill(222); // Decoder reuses memory before the GUI reads it.
    });
    // This barrier forces the interleaving. No blocking call back to the UI in this test.
    decoder.join();
    if (!posted) return 3;
    witness.reset();
    if (observer.expired()) return 4;
    if (mode == "destroy") receiver.reset();
    else QCoreApplication::sendPostedEvents(receiver.get(), QEvent::MetaCall);
    if (!observer.expired()) {
        std::cerr << "pending event still holds a reference\n";
        return 5;
    }
    if (!receiver) {
        std::cout << "PASS receiver removed queued resources released\n";
        return 0;
    }
    std::cout << "painted=" << target->shown << " skipped=" << target->skipped
              << " released=1" << '\n';
    if (target->failed || target->shown != 1 || target->skipped != 2) {
        std::cerr << "FAIL wrong session, window or pixel\n";
        return 1;
    }
    std::cout << "PASS offscreen pixels\n";
    return 0;
}
