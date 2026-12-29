// Synthetic host SI protocol regression. No disc or guest data.
#include "gcrt/devices.hpp"
#include "gcrt/runtime.hpp"
#include "gcrt/io.hpp"
#include <cstdio>
#include <cstdlib>
#include <utility>
#include <vector>

void check(bool ok, const char* why) {
    if (!ok) {
        std::fprintf(stderr, "SI motor: %s\n", why);
        std::exit(1);
    }
}
int main() {
    using namespace gcrt;
    check(memory_init(), "initialize synthetic memory");
    io_init();
    std::vector<std::pair<int, bool>> events;
    si_init([](int port){ PadState p; p.connected = port == 0; p.buttons = 0x100; return p; });
    si_set_motor_sink([&](int port, bool on){ events.emplace_back(port,on); });
    const auto command = [](unsigned slot, std::uint32_t value) { write32(0xcc006400u + 12u*slot, value); };
    const auto send = [] { write32(0xcc006438u, 0x80000000u); };
    command(0,0x00400301);
    write32(0xcc006438u,0x0f0f0f0fu);
    check(events.empty(),"write alone doesn't start a motor");
    send();
    check(events.size()==1 && events.back()==std::make_pair(0,true),"WR starts channel 0");
    command(0,0x00400300);
    send();
    check(events.back()==std::make_pair(0,false),"stop");
    command(0,0x00400302);
    send();
    check(events.back()==std::make_pair(0,false),"hard stop");
    const auto count = events.size();
    command(0,0x00410301);
    send();
    check(events.size()==count,"other output command is ignored");
    command(1,0x00400301);
    send();
    check(events.size()==count+1 && events.back()==std::make_pair(1,true),"separate channel output");
    write32(0xcc006480u,0x40030100u);
    write32(0xcc006434u,3u<<16|8u<<8|1u);
    check(events.size()==count+1,"direct input read does not drive motor");
    check(read32(0xcc006480u)==0x01808080u,"preserve ordinary pad reply");
    si_set_motor_sink({});
    send();
    check(events.size()==count+1,"absent sink is harmless");
    std::puts("SI motor start/stop routing and ordinary pad reply: ok");
}
