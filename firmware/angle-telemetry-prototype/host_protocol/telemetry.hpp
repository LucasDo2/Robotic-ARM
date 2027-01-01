#pragma once
#include <array>
#include <cstdint>
#include <cstddef>
#include <optional>
#include <stdexcept>

namespace telemetry {
using Byte = std::uint8_t;
using Word = std::uint16_t;
using Count = std::uint32_t;
using Time = std::uint64_t;
using Packet = std::array<Byte, 15>;
constexpr Byte poll_kind=1, reply_kind=2;
constexpr Byte valid=1, detected=2, weak=4, strong=8, reset=16;
constexpr Byte healthy=valid|detected;
constexpr Time timeout_ms=50;

inline Word crc(const Byte* bytes, std::size_t length) {
    Word value=0xffff;
    for (std::size_t i=0; i<length; ++i) {
        value ^= Word(Word(bytes[i]) << 8);
        for (int bit=0; bit<8; ++bit)
            value=Word((Count(value)<<1) ^ ((value & 0x8000) ? 0x1021u : 0u));
    }
    return value;
}

struct Frame {
    Byte kind, joint;
    Word sequence;
    Count acquisition=0;
    Word angle=0;
    Byte flags=0;
};

inline Packet encode(Frame f) {
    const auto n=f.acquisition;
    Packet p{0xa5,1,f.kind,f.joint,Byte(f.sequence),Byte(f.sequence>>8),
             Byte(n),Byte(n>>8),Byte(n>>16),Byte(n>>24),
             Byte(f.angle),Byte(f.angle>>8),f.flags,0,0};
    const Word check=crc(p.data(),13);
    p[13]=Byte(check);
    p[14]=Byte(check>>8);
    return p;
}

inline std::optional<Frame> decode(const Byte* p, std::size_t length) {
    if (!p || length!=Packet{}.size()) return {};
    auto word=[p](int i){ return Word(p[i] | (Word(p[i+1])<<8)); };
    if (crc(p,13)!=word(13) || p[0]!=0xa5 || p[1]!=1 ||
        (p[2]!=poll_kind && p[2]!=reply_kind) || p[3]<1 || p[3]>6 ||
        word(10)>4095 || (p[12]&0xe0)) return {};
    Frame f{p[2],p[3],word(4),Count(word(6)) | (Count(word(8))<<16),
            word(10),p[12]};
    if (f.kind==poll_kind && (f.acquisition || f.angle || f.flags)) return {};
    return f;
}

inline Byte checked_joint(int id) {
    if (id<1 || id>6) throw std::invalid_argument("joint outside 1..6");
    return Byte(id);
}

// An acquisition is one completed sensor attempt, independent of polls.
class Sensor {
    Byte joint;
    Count counter=0;
    Word raw=0;
    Byte status=reset;
public:
    explicit Sensor(int id): joint(checked_joint(id)) {}
    void restart() { counter=0; raw=0; status=reset; }
    void acquire(std::optional<Count> reading, bool magnet=true,
                 bool low=false, bool high=false) {
        ++counter;
        bool ok=reading && *reading<=4095 && magnet && !low && !high;
        raw=ok ? Word(*reading) : 0;
        status=Byte((status&reset) | (ok ? valid : 0) | (magnet ? detected : 0)
                    | (low ? weak : 0) | (high ? strong : 0));
    }
    std::optional<Packet> respond(const Byte* p, std::size_t size) {
        auto f=decode(p,size);
        if (!f || f->kind!=poll_kind || f->joint!=joint) return {};
        auto result=encode({reply_kind,joint,f->sequence,counter,raw,status});
        status=Byte(status & ~reset);
        return result;
    }
};

inline bool newer(Count next, Count last) {
    const Count distance=Count(next-last);
    return distance!=0 && distance<0x80000000u;
}
inline int delta(Word previous, Word current) {
    return (int(current)-int(previous)+6144)%4096-2048;
}

enum class Result { fresh, baseline, expired, unsolicited, malformed, wrong_joint,
                    wrong_sequence, restarted, sensor_fault, stale };
struct Sample { Word angle; Count acquisition; Time received; };

class Link {
    Byte joint;
    Word sequence;
    Time sent=0;
    Time last_event=0;
    bool pending=false;
    std::optional<Count> watermark;
    std::optional<Sample> latest;
public:
    explicit Link(int id, Word initial=0): joint(checked_joint(id)),sequence(initial) {}
    Packet poll(Time now) {
        sent=now;
        if (now<last_event) latest.reset();
        else last_event=now;
        pending=true;
        return encode({poll_kind,joint,++sequence});
    }
    std::optional<Sample> current(Time now) const {
        if (!latest || now<last_event || now-latest->received>=timeout_ms)
            return {};
        return latest;
    }
    Result receive(const Byte* p, std::size_t size, Time now) {
        // One candidate per poll. A failed attempt revokes the cached reading.
        latest.reset();
        const bool rollback=sent<last_event || now<last_event;
        if (now>last_event) last_event=now;
        if (!pending) return Result::unsolicited;
        pending=false;
        if (rollback || now-sent>=timeout_ms) return Result::expired;
        auto f=decode(p,size);
        if (!f || f->kind!=reply_kind) return Result::malformed;
        if (f->joint!=joint) return Result::wrong_joint;
        if (f->sequence!=sequence) return Result::wrong_sequence;
        if (f->flags & reset) {
            watermark=f->acquisition;
            return Result::restarted;
        }
        const bool first=!watermark;
        const bool advanced=first || newer(f->acquisition,*watermark);
        if (advanced) watermark=f->acquisition;
        if (f->flags!=healthy) return Result::sensor_fault;
        if (first) return Result::baseline;
        if (!advanced) return Result::stale;
        latest=Sample{f->angle,f->acquisition,now};
        return Result::fresh;
    }
};
using Cabinet=std::array<Link,6>;
inline Cabinet cabinet() {
    return {Link(1),Link(2),Link(3),Link(4),Link(5),Link(6)};
}
} // namespace telemetry
