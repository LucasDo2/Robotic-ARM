#include <avr/io.h>
#include <avr/cpufunc.h>
#include <stdint.h>
#ifndef __AVR_ATtiny1604__
#error Exact device required
#endif
#ifndef ALLOW_REPLY
#define ALLOW_REPLY 0
#endif
#ifndef NODE_ID
#if ALLOW_REPLY
#error Select a joint explicitly
#endif
#define NODE_ID 1
#endif
static_assert(NODE_ID>=1 && NODE_ID<=6 && (ALLOW_REPLY==0 || ALLOW_REPLY==1),"configuration");
using byte=uint8_t;
using ushort=uint16_t;
using uint=uint32_t;

struct Node {
    static constexpr byte joint=NODE_ID;
    static constexpr bool permitted=ALLOW_REPLY;
    ushort ticks() { return TCA0.SINGLE.CNT; }
    bool power() {
        if (PORTA.INTFLAGS & PIN5_bm) {
            PORTA.INTFLAGS=PIN5_bm;
            return false;
        }
        return VPORTA.IN & PIN5_bm;
    }
    bool rxHigh() { return VPORTA.IN & PIN2_bm; }
    void drive(bool on) {
        if (permitted && on) PORTA.OUTSET=PIN4_bm;
        else PORTA.OUTCLR=PIN4_bm;
    }
    void receiver(bool enable) {
        USART0.CTRLB=(permitted ? USART_TXEN_bm : 0) | (enable ? USART_RXEN_bm : 0);
    }
    bool available() { return USART0.STATUS & USART_RXCIF_bm; }
    int getByte() {
        byte status=USART0.RXDATAH;
        byte data=USART0.RXDATAL;
        return (status & (USART_BUFOVF_bm|USART_FERR_bm|USART_PERR_bm)) ? -1 : data;
    }
    bool ready() { return USART0.STATUS & USART_DREIF_bm; }
    void putByte(byte b) {
        USART0.TXDATAL=b;
        USART0.STATUS=USART_TXCIF_bm; // W1C after enqueue, including final byte
    }
    bool complete() { return USART0.STATUS & USART_TXCIF_bm; }
    void twiOff() { TWI0.MCTRLA=0; }
    bool linesFree() { return (VPORTB.IN & 3)==3; }
    void beginRead() {
        twiOff();
        TWI0.MBAUD=45;
        TWI0.MCTRLA=TWI_ENABLE_bm;
        TWI0.MSTATUS=TWI_BUSSTATE_IDLE_gc|TWI_BUSERR_bm|TWI_ARBLOST_bm;
        TWI0.MADDR=0x36<<1;
    }
    byte twiEvent() {
        byte s=TWI0.MSTATUS;
        if (s & (TWI_BUSERR_bm|TWI_ARBLOST_bm)) return 3;
        if (s & TWI_WIF_bm) return (s&TWI_RXACK_bm) ? 3 : 1;
        return (s&TWI_RIF_bm) ? 2 : 0;
    }
    void pointer() { TWI0.MDATA=0x0b; }
    void restartRead() { TWI0.MADDR=(0x36<<1)|1; }
    byte takeByte(bool last) {
        byte b=TWI0.MDATA;
        TWI0.MCTRLB=last ? (TWI_ACKACT_bm|TWI_MCMD_STOP_gc) : TWI_MCMD_RECVTRANS_gc;
        return b;
    }
    bool busIdle() {
        return (TWI0.MSTATUS & TWI_BUSSTATE_gm)==TWI_BUSSTATE_IDLE_gc && linesFree();
    }
    #include "core.inc"
};

static Node node;
int main() {
    PORTA.OUTCLR=PIN4_bm;
    PORTA.OUTSET=PIN1_bm;
    PORTA.DIRCLR=PIN5_bm|PIN2_bm;
    PORTA.PIN5CTRL=PORT_ISC_FALLING_gc; // latch dips, global interrupts remain off
    PORTA.DIRSET=PIN4_bm|PIN1_bm;
    // Assume OSC20M selected at reset, 20 MHz fuse. Leave UPDI alone.
    _PROTECTED_WRITE(CLKCTRL.MCLKCTRLB,CLKCTRL_PEN_bm|CLKCTRL_PDIV_2X_gc);
    PORTMUX.CTRLB=PORTMUX_USART0_ALTERNATE_gc;
    USART0.CTRLA=USART_RS485_OFF_gc; // PA4 under explicit GPIO control
    USART0.CTRLC=USART_CHSIZE_8BIT_gc;
    USART0.BAUD=347;
    TCA0.SINGLE.PER=65535;
    TCA0.SINGLE.CTRLA=TCA_SINGLE_CLKSEL_DIV8_gc|TCA_SINGLE_ENABLE_bm;
    node.resetNode();
    for (;;) node.service(node.ticks());
}

