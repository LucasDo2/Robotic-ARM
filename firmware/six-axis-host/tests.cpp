#include "planner.hpp"
#include <cstdlib>
#include <iostream>
#include <limits>

using namespace arm;
constexpr Inputs good{false,false,true,true};
constexpr Time t = 250000;
constexpr Frame zero{}, all{1,1,1,1,1,1}, neg{-1,-1,-1,-1,-1,-1};
constexpr Frame one{1,0,0,0,0,0}, other{0,-1,0,0,0,0};

void check(bool pass, int line) {
    if (!pass) {
        std::cerr << "Failure on line " << line << '\n';
        std::exit(1);
    }
}
#define CHECK(x) check((x), __LINE__)
void arm_at(Planner& p, Time start = 0) {
    CHECK(p.update(start,zero,good,true).state == State::guarding);
    CHECK(p.update(start+t-1,zero,good).state == State::guarding);
    CHECK(p.update(start+t,zero,good).state == State::armed);
}
void failed(const Planner& p, const Result& r, Status s) {
    CHECK(r.status == s && r.state == State::locked && r.due.empty());
    CHECK(p.pending() == 0 && p.steps() == zero && p.directions() == zero);
}
void batch(const Result& r, Time when, Line line, bool high) {
    CHECK(r.status == Status::ok && r.due.size() == 6);
    for (std::size_t i=0; i<6; ++i) {
        const auto& e = r.due[i];
        CHECK(e.axis == i && e.at == when && e.line == line && e.high == high);
    }
}
int main() {
    {
        Planner p;
        failed(p,p.update(0,one,good),Status::locked);
        failed(p,p.update(0,one,good,true),Status::zero_required);
        p.update(0,zero,good,true);
        failed(p,p.update(t-1,one,good),Status::zero_required);
        p.update(t,zero,good,true);
        failed(p,p.update(2*t,one,good),Status::zero_required);
        arm_at(p,2*t);
    }
    {
        Planner p;
        arm_at(p);
        batch(p.update(t,all,good),t,Line::direction,true);
        CHECK(p.pending()==12 && p.steps()==zero);
        CHECK(p.update(t+9,zero,good).due.empty());
        batch(p.update(t+10,zero,good),t+10,Line::step,true);
        CHECK(p.steps()==all);
        CHECK(p.update(t+19,zero,good).due.empty());
        batch(p.update(t+20,all,good),t+20,Line::step,false);
        CHECK(p.steps()==zero);
        batch(p.update(t+30,zero,good),t+30,Line::step,true);
        batch(p.update(t+40,zero,good),t+40,Line::step,false);
        batch(p.update(t+50,neg,good),t+50,Line::direction,false);
        batch(p.update(t+60,zero,good),t+60,Line::step,true);
        batch(p.update(t+70,zero,good),t+70,Line::step,false);
        CHECK(p.pending()==0);
    }
    {
        Planner p;
        arm_at(p);
        p.update(t,one,good);
        CHECK(p.update(t+1,other,good).status == Status::ok);
        const auto r=p.update(t+50,zero,good);
        CHECK(r.due.size()==4);
        constexpr Time offsets[]{10,11,20,21};
        for (std::size_t i=0;i<4;++i) {
            const auto& e=r.due[i];
            CHECK(e.at==t+offsets[i] && e.axis==i%2 && e.high==(i<2));
        }
    }
    for (Time dt : {0,19,29}) {
        Planner p;
        arm_at(p);
        Frame last{};
        last[5]=1;
        p.update(t,last,good);
        failed(p,p.update(t+dt,dt==29?neg:all,good),Status::too_fast);
        CHECK(p.update(t+100,zero,good).due.empty());
    }
    for (std::int32_t v : {2,-2,2147483647,(-2147483647-1)}) {
        Planner p;
        arm_at(p);
        Frame bad=all;
        bad[5]=v;
        failed(p,p.update(t,bad,good),Status::invalid_frame);
    }
    for (Inputs bad : {Inputs{true,false,true,true},Inputs{false,true,true,true},
                       Inputs{false,false,false,true},Inputs{false,false,true,false}}) {
        for (Time dt : {5,10,15,20}) {
            Planner p;
            arm_at(p);
            p.update(t,all,good);
            if (dt==15) CHECK(p.update(t+10,zero,good).due.size()==6);
            failed(p,p.update(t+dt,zero,bad),Status::inhibited);
            failed(p,p.update(t+21,zero,bad,true),Status::inhibited);
            failed(p,p.update(t+22,zero,good),Status::locked);
            p.update(t+23,zero,good,true);
            failed(p,p.update(t+24,zero,bad),Status::inhibited);
            arm_at(p,t+25);
            CHECK(p.update(2*t+25,zero,good).due.empty());
            batch(p.update(2*t+25,all,good),2*t+25,Line::direction,true);
        }
    }
    {
        Planner p;
        arm_at(p);
        p.update(t+10,all,good);
        failed(p,p.update(t+9,zero,good),Status::regression);
        failed(p,p.update(t+8,zero,good,true),Status::regression);
        arm_at(p,t+10);
    }
    {
        constexpr Time m=std::numeric_limits<Time>::max();
        Planner p;
        arm_at(p,m-t-20);
        CHECK(p.update(m-20,all,good).status==Status::ok);
        batch(p.update(m-10,zero,good),m-10,Line::step,true);
        batch(p.update(m,zero,good),m,Line::step,false);
        failed(p,p.update(m,one,good),Status::time_overflow);
        failed(p,p.update(m,zero,good,true),Status::time_overflow);
    }
    std::cout << "Six-axis planner tests passed\n";
}
