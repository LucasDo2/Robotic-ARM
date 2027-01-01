using System;
using System.Collections.Generic;
public class Mock {
    // CORE
    byte joint=6;
    bool permitted=true, good=true, idle=true, rx, de, done, dre=true, free=true;
    ushort time;
    int input=-2, rises, pos;
    byte evt;
    byte[] data={32,10,188};
    List<byte> output=new List<byte>();
    static readonly byte[] q=Convert.FromHexString("A50101063412000000000000007682");
    static void check(bool valid) { if (!valid) throw new Exception("mock assertion failed"); }
    bool power(){return good;}
    ushort ticks(){return time;}
    bool rxHigh(){return idle;}
    void drive(bool v){if(v){check(!de && good && permitted && !rx); rises++;} de=v;}
    void receiver(bool v){rx=v;}
    bool available(){return input!=-2;}
    int getByte(){check(rx); int value=input; input=-2; return value;}
    bool ready(){return dre;}
    bool complete(){return done;}
    void putByte(byte b){check(de && good); output.Add(b); done=false;}
    bool linesFree(){return free;}
    void twiOff(){evt=0;}
    void beginRead(){pos=0;}
    void pointer(){check(bus==Address);}
    void restartRead(){check(bus==Pointer);}
    byte twiEvent(){return evt;}
    bool busIdle(){return idle;}
    byte takeByte(bool last){check(last==(pos==2));return data[pos++];}
    Mock(){resetNode(); step(0);}
    void step(int dt,byte e=0){time=(ushort)(time+dt);evt=e;service(time);}
    void read(){
        step(110,1); step(110,1);
        for(int i=0;i<3;i++) step(110,2);
        step(30);
        check(bus==Idle);
    }
    void feed(byte[] p){
        foreach(byte b in p){input=b;step(109);}
    }
    void start(){
        feed(q); step(187); check(!de); step(1); check(de && !rx);
        step(19); check(output.Count==0);
    }
    void exchange(){
        output.Clear(); done=true; start();
        for(int i=0;i<15;i++) step(i==0?1:109);
        check(output.Count==15 && de && !done);
        step(109);check(de);done=true;step(1);step(12);check(de);
        step(1);check(!de && rx && !locked && (flags&16)==0);
        Console.WriteLine("WIRE "+Convert.ToHexString(output.ToArray()));
    }
    static void reject(byte[] p){
        var m=new Mock();m.feed(p);m.step(190);m.step(40);
        check(m.rises==0 && m.output.Count==0 && m.flags==16);
    }
    public static void Run(){
        for(int i=0;i<15;i++){
            reject(q[..i]);
            for(int v=1;v<256;v++){
                byte[] p=(byte[])q.Clone();p[i]^=(byte)v;reject(p);
            }
        }
        for(int i=0;i<13;i++){
            if(i==4 || i==5)continue;
            var x=new Mock();q.CopyTo(x.frame,0);x.frame[i]^=1;
            ushort c=x.crc();x.frame[13]=(byte)c;x.frame[14]=(byte)(c>>8);
            reject(x.frame);
        }
        var m=new Mock();m.permitted=false;m.feed(q);m.step(190);check(m.rises==0);
        m=new Mock();m.good=false;m.step(1);check(!m.online && !m.de && !m.rx);
        m=new Mock();m.feed(q[..8]);m.step(630);m.feed(q[8..]);m.step(200);check(m.rises==0);
        m=new Mock();m.feed(q);m.input=1;m.step(109);m.step(200);check(m.rises==0);
        m=new Mock();m.feed(q);m.step(1000);check(m.rises==0);
        m=new Mock();m.feed(q);m.idle=false;m.step(200);check(m.rises==0);
        m=new Mock();m.feed(q[..8]);m.input=-1;m.step(109);m.feed(q[8..]);m.step(200);check(m.rises==0);
        Console.WriteLine("PASS silent, 3825 corruptions, truncation, resealed invalid fields, gap, errors, busy/late");
        m=new Mock();m.read();check(m.flags==19 && m.angle==2748 && m.count==1);
        m.exchange();m.exchange();check(m.count==1);
        m=new Mock();m.count=1;m.flags=3;m.read();m.exchange();
        m=new Mock();m.flags=0;m.count=0x89abcdee;m.read();m.exchange();
        check(Convert.ToHexString(m.output.ToArray())=="A50102063412EFCDAB89BC0A031724");
        for(int i=0;i<8;i++){
            m=new Mock();m.data[0]=(byte)(i*8);m.read();
            check(m.flags==16+new int[]{0,8,4,12,3,10,6,14}[i]);
            check(m.angle==(i==4?2748:0));
        }
        m=new Mock();m.data[1]=16;m.read();check(m.flags==18 && m.angle==0);
        m=new Mock();m.count=uint.MaxValue;m.data[1]=15;m.data[2]=255;m.read();
        check(m.count==0 && m.angle==4095);
        m.good=false;m.step(1);check(m.flags==16 && m.angle==0 && !m.rx);
        m.good=true;m.step(1);m.read();check(m.count==1 && m.flags==19);
        Console.WriteLine("PASS golden frame, repeated poll, magnet combinations, range, rollover, reset");
        for(int i=0;i<=5;i++){
            m=new Mock();m.angle=123;m.flags=3;
            for(int j=0;j<i;j++)m.step(110,(byte)(j<2?1:2));
            m.step(2500-110*i);check(m.count==1 && m.angle==0 && m.flags==0 && m.bus==Idle);
            m.step(3750);m.read();check(m.count==2 && m.flags==3);
        }
        m=new Mock();m.step(1,3);check(m.count==1 && m.flags==16);
        m.free=false;m.step(6250);check(m.count==2 && m.bus==Idle);
        m=new Mock();m.time=65000;m.started=65000;m.read();check(m.flags==19);
        Console.WriteLine("PASS I2C stall at all six stages, retry, bus error, lines held, timer wrap");
        m=new Mock();m.start();m.step(1);m.good=false;m.step(1);m.good=true;m.step(1);
        check(!m.de && m.locked && m.flags==16);
        for(int i=0;i<2;i++){
            m=new Mock();m.start();m.dre=i==1;
            for(int j=0;j<15;j++)m.step(110);
            m.step(3500-207-1650);check(m.locked && !m.de && m.flags==16);
        }
        Console.WriteLine("PASS power interruption, stalled DRE and TXC, guard and hold");
    }
}


