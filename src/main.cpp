#include "gcrt/frontend.hpp"
#include "gcrt/runtime.hpp"
#include <cstdlib>
#include <cmath>
#include "starlet/disc/image.hpp"
#include "starlet/disc/sha1.hpp"
#include <cstdio>
#include <cstring>
namespace {
bool ram_range(std::uint32_t a, unsigned n) { return (a >= 0x80000000u && a <= 0x81800000u-n) || (a >= 0xe0000000u && a <= 0xe0010000u-n); }
void colo_clock(std::uint64_t field) {
    // Exact USA Rev 0 GSgfxGetFrameStep / GSgfxGetVsyncRate / GSgfxWaitRetrace.
    // mainRetraceLogic adds this same frame step / vsync rate to persistent playtime.
    if (!gcrt::memory_ready()) return;
    const auto p = gcrt::read32(0x8047aa80u);
    const auto rate = gcrt::read32(0x8047aa94u);
    if (!ram_range(p,0x60) || rate<25 || rate>120) return;
    const auto last = gcrt::read32(p+0x50), step = gcrt::read32(p+0x54);
    static std::uint32_t prev=0, prevp=0;
    static std::uint64_t sum=0, waits=0, retraces=0, start=0;
    static float prev_play=-1;
    const auto now=gcrt::now_ns();
    const auto data=gcrt::read32(0x8047adb8u);
    float play=-1;
    if (ram_range(data,0x24)) {
        const auto bits=gcrt::read32(data+0x20);
        std::memcpy(&play,&bits,sizeof(play));
        if (!std::isfinite(play) || play<0 || play>359940) play=-1;
    }
    if (p!=prevp || !start) {
        prevp=p;prev=last;sum=waits=retraces=0;start=now;prev_play=play;return;
    }
    if (last!=prev) {
        const auto delta=last-prev;
        if (step<=delta && delta<=120) { sum+=step;retraces+=delta;++waits; }
        prev=last;
    }
    if (now-start>=5000000000ull) {
        const double sec=(now-start)/1e9;
        std::printf("colo-clock: step=%llu wait=%llu retraces=%llu rate=%u, %.2f%% game-step clock, playtime delta %.3f sec / %.3f wall\n",
            (unsigned long long)sum,(unsigned long long)waits,(unsigned long long)retraces,rate,
            100.0*sum/(rate*sec),prev_play>=0&&play>=prev_play?play-prev_play:-1.f,sec);
        std::fflush(stdout);sum=waits=retraces=0;start=now;prev_play=play;
    }
}
}
int main(int argc, char** argv) {
    const bool check = argc == 3 && std::strcmp(argv[1],"--verify-disc")==0;
    if(!check && argc<4) { std::fprintf(stderr,"usage: %s DISC SAVES CACHE [options]\n",argv[0]); return 2; }
    try {
        auto disc=starlet::disc::open_disc_image(argv[check ? 2 : 1]);
        starlet::disc::GameVolume vol(*disc);
        auto hdr=vol.boot();
        auto dol=vol.main_dol();
        if(std::memcmp(hdr.data(),"GC6E01",6)!=0 || hdr[6]!=0 || hdr[7]!=0 ||
          starlet::disc::sha1_hex(dol.data(),dol.size())!="870e8b9693ca780782d80f22a6a4572d8ba9458f") {
            std::fprintf(stderr,"Unsupported Pokémon Colosseum disc revision; expected USA Rev 0.\n"); return 2;
        }
    } catch(const std::exception& e) { std::fprintf(stderr,"Disc check: %s\n",e.what()); return 2; }
    if (check) { std::puts("USA GC6E01 revision 0 and main executable SHA-1 verified."); return 0; }
    gcrt::GameInfo game{"PK Colosseum", 480, {}};
    game.config="colosseum.cfg";
    if (std::getenv("COLO_CLOCK_PROBE")) game.retrace=colo_clock;
    return gcrt::run_frontend(game, argc, argv);
}
