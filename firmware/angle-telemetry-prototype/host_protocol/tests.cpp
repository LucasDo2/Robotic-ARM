#include "telemetry.hpp"
#include <cstdlib>
#include <iostream>
using namespace telemetry;
#define CHECK(expr) do { if (!(expr)) { std::cerr << __LINE__ << ": " #expr "\n"; std::exit(1); } } while(false)

const Packet request{0xa5,1,1,6,0x34,0x12,0,0,0,0,0,0,0,0x76,0x82};
const Packet response{0xa5,1,2,6,0x34,0x12,0xef,0xcd,0xab,0x89,0xbc,0x0a,3,0x17,0x24};
auto parse(const Packet& p) { return decode(p.data(),p.size()); }
void seal(Packet& p) {
    Word c=crc(p.data(),13);
    p[13]=Byte(c); p[14]=Byte(c>>8);
}
Result feed(Link& l,const Packet& p,Time t) { return l.receive(p.data(),p.size(),t); }
Result attempt(Link& l,Time t,Count n,Byte flags=healthy,Word angle=42) {
    auto q=parse(l.poll(t));
    CHECK(q);
    return feed(l,encode({2,q->joint,q->sequence,n,angle,flags}),t);
}

void wire() {
    const Byte digits[]={'1','2','3','4','5','6','7','8','9'};
    CHECK(crc(digits,9)==0x29b1);
    CHECK(encode({1,6,0x1234})==request);
    CHECK(encode({2,6,0x1234,0x89abcdefu,0xabc,3})==response);
    auto f=parse(response);
    CHECK(f && f->kind==2 && f->joint==6 && f->sequence==0x1234 &&
          f->acquisition==0x89abcdefu && f->angle==0xabc && f->flags==3);
    CHECK(!decode(nullptr,15));
    for (auto base:{request,response}) {
        std::array<Byte,16> extended{};
        for (std::size_t i=0;i<15;++i) {
            extended[i]=base[i];
            CHECK(!decode(base.data(),i));
            for (unsigned mask=1;mask<=255;++mask) {
                Packet p=base; p[i]^=Byte(mask);
                CHECK(!parse(p));
            }
        }
        CHECK(!decode(extended.data(),16));
        for (int i=0;i<13;++i) for (int v=0;v<256;++v) {
            Packet p=base; p[i]=Byte(v); seal(p);
            bool ok=p[0]==165 && p[1]==1 && p[3]>=1 && p[3]<=6 &&
                ((p[2]==1 && !(p[6]|p[7]|p[8]|p[9]|p[10]|p[11]|p[12])) ||
                 (p[2]==2 && p[11]<16 && p[12]<32));
            auto d=parse(p);
            CHECK(bool(d)==ok);
            if (d) CHECK(encode(*d)==p);
        }
    }
}
void state() {
    Link l(6,0x1233);
    CHECK(l.poll(0)==request);
    CHECK(feed(l,response,0)==Result::baseline && !l.current(0));
    CHECK(attempt(l,1,0x89abcdf0u)==Result::fresh);
    auto s=l.current(50);
    CHECK(s && s->angle==42 && s->received==1 && s->acquisition==0x89abcdf0u);
    l.poll(50);
    CHECK(!l.current(49) && !l.current(51));
    CHECK(feed(l,response,100)==Result::expired);
    CHECK(attempt(l,101,0x89abcdf0u)==Result::stale);
    // Half-range modular order: one backward and exactly half-range are stale; zero is a forward wrap.
    CHECK(attempt(l,102,0x89abcdefu)==Result::stale);
    CHECK(attempt(l,102,0x09abcdf0u)==Result::stale);
    CHECK(attempt(l,102,0)==Result::fresh);
    CHECK(attempt(l,103,0,reset)==Result::restarted);
    CHECK(attempt(l,104,0)==Result::stale);
    CHECK(attempt(l,105,1)==Result::fresh);
    CHECK(feed(l,response,105)==Result::unsolicited && !l.current(105));
    CHECK(attempt(l,106,2)==Result::fresh);
    l.poll(99);
    CHECK(!l.current(106) && feed(l,response,107)==Result::expired);
    l.poll(110);
    CHECK(feed(l,response,109)==Result::expired);
    Link w(1,65534);
    CHECK(attempt(w,0,0xffffffffu)==Result::baseline);
    CHECK(parse(w.poll(1))->sequence==0);
    CHECK(feed(w,encode({2,1,0,0,4095,3}),50)==Result::fresh);
    CHECK(attempt(w,51,0)==Result::stale && !w.current(51));
    CHECK(attempt(w,52,0xffffffffu)==Result::stale);
    CHECK(attempt(w,53,0x80000000u)==Result::stale);
    CHECK(attempt(w,54,0x7fffffffu)==Result::fresh);
    CHECK(delta(4095,0)==1 && delta(0,4095)==-1 && delta(0,2048)==-2048);
    for (int v=0;v<256;++v) {
        Link a(1);
        CHECK(attempt(a,0,1)==Result::baseline);
        CHECK(attempt(a,1,2)==Result::fresh);
        Result expected=v>=32 ? Result::malformed : (v&16) ? Result::restarted :
                        v==3 ? Result::fresh : Result::sensor_fault;
        CHECK(attempt(a,2,3,Byte(v))==expected);
        CHECK(bool(a.current(2))==(v==3));
        CHECK(attempt(a,3,3)==(v>=32 ? Result::fresh : Result::stale));
    }
    for (int i=0;i<6;++i) {
        Link a(1);
        CHECK(attempt(a,0,1)==Result::baseline);
        CHECK(attempt(a,1,2)==Result::fresh);
        auto q=a.poll(2);
        Packet good=encode({2,1,3,3,0,3});
        Packet bad=good;
        if (i==0) { bad[3]=2; seal(bad); }
        if (i==1) { bad[4]=2; seal(bad); }
        if (i==2) bad[14]^=1;
        if (i==3) bad=q;
        if (i==5) a.poll(2);
        CHECK(a.receive(bad.data(),i==4 ? 14 : 15,2)==
              (i==0 ? Result::wrong_joint : (i==1 || i==5) ? Result::wrong_sequence : Result::malformed));
        CHECK(!a.current(2) && feed(a,good,2)==Result::unsolicited);
        CHECK(attempt(a,3,3)==Result::fresh);
    }
}
void sensors() {
    auto links=cabinet();
    for (int id:{-1,0,7,257}) {
        try { Sensor bad(id); CHECK(false); } catch(const std::invalid_argument&) {}
        try { Link bad(id); CHECK(false); } catch(const std::invalid_argument&) {}
    }
    for (Byte id=1;id<=6;++id) {
        Sensor sensor(id);
        Link& l=links[id-1];
        auto exchange=[&](Time t,Result want) {
            auto q=l.poll(t);
            auto p=sensor.respond(q.data(),q.size());
            CHECK(p && feed(l,*p,t)==want);
            return parse(*p).value();
        };
        auto other=encode({1,Byte(id==1 ? 2 : 1),1});
        CHECK(!sensor.respond(other.data(),15) && !sensor.respond(response.data(),15));
        CHECK(!sensor.respond(nullptr,15));
        CHECK(exchange(0,Result::restarted).flags==reset);
        sensor.acquire(4095);
        CHECK(exchange(1,Result::fresh).angle==4095);
        CHECK(exchange(2,Result::stale).acquisition==1);
        for (int i=0;i<6;++i) {
            if (i==0) sensor.acquire(std::nullopt);
            else sensor.acquire(i==1 ? 4096u : 123u,i!=2,i==3 || i==5,i>=4);
            auto f=exchange(Time(i+3),Result::sensor_fault);
            const Byte expected[]={2,2,0,6,10,14};
            CHECK(f.flags==expected[i] && f.angle==0 && f.acquisition==Count(i+2));
        }
        sensor.acquire(0);
        CHECK(exchange(9,Result::fresh).angle==0);
        sensor.restart(); sensor.acquire(10);
        CHECK(exchange(10,Result::restarted).flags==19 && !l.current(10));
        exchange(11,Result::stale);
        sensor.acquire(11); exchange(12,Result::fresh);
    }
}
int main() {
    wire(); state(); sensors();
    std::cout << "PASS wire, link and sensor tests\n";
}
