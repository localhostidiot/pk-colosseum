#pragma once
#include <starlet/host/pad.hpp>
namespace pixel2 {
inline starlet::host::GameCubeMapping mapping() {
    using namespace starlet::host;
    GameCubeMapping m;
    m.a=bit(Input::south); m.b=bit(Input::east);
    m.x=bit(Input::west); m.y=bit(Input::north); m.start=bit(Input::start);
    m.z=bit(Input::right_trigger); m.l=bit(Input::left_shoulder); m.r=bit(Input::right_shoulder);
    m.up=bit(Input::dpad_up); m.down=bit(Input::dpad_down);
    m.left=bit(Input::dpad_left); m.right=bit(Input::dpad_right);
    m.trigger_threshold=16000;
    m.trigger_left={false,true}; m.trigger_right={false,true};
    m.main_stick={StickResponse::Shape::axial,3932,false,32768.f,false,100};
    m.c_stick=m.main_stick;
    return m;
}
inline starlet::host::GameCubePad pad(const starlet::host::Gamepad& s) {
    using namespace starlet::host;
    auto p=to_gamecube(s,mapping());
    const bool digital=pressed(s,Input::left_trigger,16000);
    const int x=int(bool(p.buttons&pad_button::right))-int(bool(p.buttons&pad_button::left));
    const int y=int(bool(p.buttons&pad_button::up))-int(bool(p.buttons&pad_button::down));
    const int magnitude=x&&y?70:100;
    if(digital) {
        p.stick_x=0; p.stick_y=0;
    } else {
        p.stick_x=static_cast<std::int8_t>(x*magnitude);
        p.stick_y=static_cast<std::int8_t>(y*magnitude);
        p.buttons &= ~(pad_button::left|pad_button::right|pad_button::up|pad_button::down);
    }
    return p;
}
inline bool exit_chord(const starlet::host::Gamepad& s) {
    using namespace starlet::host;
    const auto mask=bit(Input::start)|bit(Input::back);
    return (s.buttons&mask)==mask;
}
}
