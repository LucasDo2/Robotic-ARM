// Shared state machine. All times are modulo 65536, at 1.25 MHz.
// The adapter supplies a single owner and services this continuously.
#if __AVR__
byte frame[15], sample[3];
#else
byte[] frame = new byte[15], sample = new byte[3];
#endif
uint count;
ushort angle, lastRx, pollEnd, edge, started;
byte flags, used, phase, sent, bus;
bool online, locked;
const byte Listen=0, Quiet=1, Lead=2, Send=3, Drain=4, Hold=5;
const byte Idle=0, Address=1, Pointer=2, Read=3, Stop=6;

ushort age(ushort now, ushort then) { return (ushort)(now-then); }

void resetNode() {
    drive(false);
    receiver(false);
    twiOff();
    online=false;
    locked=false;
    count=0;
    angle=0;
    flags=16;
    phase=Listen;
    used=0;
    bus=Idle;
}

void finish(bool ok) {
    count++;
    flags=(byte)(flags & 16);
    angle=0;
    if (ok) {
        byte s=sample[0];
        if ((s&32)!=0) flags|=2;
        if ((s&16)!=0) flags|=4;
        if ((s&8)!=0) flags|=8;
        if ((s&56)==32 && sample[1]<16) {
            angle=(ushort)((sample[1]<<8)|sample[2]);
            flags|=1;
        }
    }
    bus=Idle;
}

// One transition per call. No waits, including STOP and stuck bus.
void acquire(ushort now) {
    if (bus==Idle) {
        if (age(now,started)<6250) return;
        started=now;
        if (!linesFree()) { finish(false); return; }
        beginRead();
        bus=Address;
        return;
    }
    byte eventCode=twiEvent();
    if (age(now,started)>=2500 || eventCode==3) {
        twiOff();
        finish(false);
    } else if (bus==Stop) {
        if (busIdle()) finish(true);
    } else if (bus==Address && eventCode==1) {
        pointer();
        bus=Pointer;
    } else if (bus==Pointer && eventCode==1) {
        restartRead();
        bus=Read;
    } else if (bus>=Read && eventCode==2) {
        sample[bus-Read]=takeByte(bus==5);
        bus++;
    }
}

ushort crc() {
    ushort c=65535;
    for (byte i=0;i<13;i++) {
        c^=(ushort)(frame[i]<<8);
        for (byte j=0;j<8;j++)
            c=(ushort)((c<<1)^((c&32768)!=0 ? 0x1021 : 0));
    }
    return c;
}

bool pollValid() {
    if (frame[0]!=165 || frame[1]!=1 || frame[2]!=1 ||
        frame[3]!=joint || joint<1 || joint>6) return false;
    for (byte i=6;i<=12;i++) if (frame[i]!=0) return false;
    return crc()==(ushort)(frame[13]|(frame[14]<<8));
}

void reply() {
    frame[2]=2;
    for (byte i=0;i<4;i++) frame[6+i]=(byte)(count>>(8*i));
    frame[10]=(byte)angle;
    frame[11]=(byte)(angle>>8);
    frame[12]=flags;
    ushort c=crc();
    frame[13]=(byte)c;
    frame[14]=(byte)(c>>8);
}

void service(ushort now) {
    if (locked) return;
    if (!power()) {
        if (online) {
            bool interrupted=phase>=Lead;
            resetNode();
            locked=interrupted;
        }
        return;
    }
    if (!online) {
        receiver(true);
        started=(ushort)(now-6250);
        online=true;
    }
    acquire(now);
    if (phase>=Lead) {
        if (age(now,pollEnd)>=3500) {
            drive(false);
            locked=true; // discard remaining UART state until MCU reset
            return;
        }
        if (phase==Lead && age(now,edge)>=20) phase=Send;
        if (phase==Send && ready()) {
            putByte(frame[sent++]);
            if (sent==15) phase=Drain;
        } else if (phase==Drain && complete()) {
            phase=Hold;
            edge=ticks();
        } else if (phase==Hold && age(now,edge)>=13) {
            drive(false);
            flags&=239;
            receiver(true);
            phase=Listen;
        }
        return;
    }
    if (used!=0 && age(now,lastRx)>=625) used=0;
    if (available()) {
        int b=getByte();
        if (phase==Quiet || b<0) {
            phase=Listen;
            used=0;
            return;
        }

        lastRx=now;
        if (used==0 && b!=165) return;
        frame[used++]=(byte)b;
        if (used==15) {
            used=0;
            if (pollValid() && permitted) {
                pollEnd=now;
                phase=Quiet;
            }
        }
    } else if (phase==Quiet && age(now,pollEnd)>=188) {
        reply();
        phase=Listen;
        ushort t=ticks();
        if (!power()) { resetNode(); return; }
        if (age(t,pollEnd)>=1000 || available() || !rxHigh()) return;
        receiver(false);
        if (!power()) { resetNode(); return; }
        drive(true);
        edge=ticks();
        sent=0;
        phase=Lead;
    }
}


