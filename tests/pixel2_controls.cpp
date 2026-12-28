#include "pixel2_controls.hpp"
#include <cassert>
#include <cstdio>
using namespace starlet::host;
int main(){
 Gamepad s; s.connected=true;
 auto check=[&](Input b,std::uint16_t expected){s.buttons=bit(b);s.left_trigger=s.right_trigger=0;assert(pixel2::pad(s).buttons==expected);};
 check(Input::south,pad_button::a);check(Input::east,pad_button::b);check(Input::west,pad_button::x);check(Input::north,pad_button::y);
 check(Input::left_shoulder,pad_button::l);check(Input::right_shoulder,pad_button::r);
 s.buttons=0;s.right_trigger=32767;assert(pixel2::pad(s).buttons==pad_button::z);s.right_trigger=0;
 for(unsigned m=0;m<16;++m){
  s.buttons=0; if(m&1)s.buttons|=bit(Input::dpad_right);if(m&2)s.buttons|=bit(Input::dpad_left);if(m&4)s.buttons|=bit(Input::dpad_up);if(m&8)s.buttons|=bit(Input::dpad_down);
  const int x=bool(m&1)-bool(m&2),y=bool(m&4)-bool(m&8),n=x&&y?70:100;
  s.left_trigger=0; auto p=pixel2::pad(s);assert(p.buttons==0&&p.stick_x==x*n&&p.stick_y==y*n);
  s.left_trigger=17000;p=pixel2::pad(s);assert(p.stick_x==0&&p.stick_y==0);assert((p.buttons&~0xf)==0);
  assert(p.buttons==((m&1?pad_button::right:0)|(m&2?pad_button::left:0)|(m&4?pad_button::up:0)|(m&8?pad_button::down:0)));
 }
 s.buttons=bit(Input::start)|bit(Input::back);assert(pixel2::exit_chord(s));
 s.buttons=bit(Input::start);assert(!pixel2::exit_chord(s));
 std::puts("Pixel 2 mapping and exclusive L2 directional modifier: PASS");
}
