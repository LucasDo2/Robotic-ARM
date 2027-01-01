"""Independent exhaustive functional input decode review; synthetic host data only."""
from field_inputs import _decode, Observer, Bus, Read, Status
pins=[0,1,2,3,4,5,8,9,10,16,17,18,19,20,21,24,25,26]
for n in range(1<<18):
    packed=0
    expected=[0,0,0]
    for i,pin in enumerate(pins):
        bit=(n>>i)&1
        packed|=bit<<pin
        expected[i%3]|=bit<<(i//3)
    raw=packed.to_bytes(4,'little')
    assert _decode(raw[:2],raw[2:])==tuple(expected),n
print('Independent exhaustive decode: all 262144 possible 18-switch patterns passed')

def make(n,t,b=0):
    return (Read(Bus.FIELD,0x20,n,t,Status.OK,b'\0\0'),
            Read(Bus.FIELD,0x21,n,t,Status.OK,bytes([0,b])))
for base in [0,17,0xfffffffc]:
    o=Observer(max_age=5,samples=3)
    for i in range(1,4):
        assert not o.acquire((base+i)&0xffffffff,*make(i,(base+i)&0xffffffff)).valid
    assert o.acknowledge((base+3)&0xffffffff).valid
    assert o.acquire((base+4)&0xffffffff,*make(4,(base+4)&0xffffffff,8)).diagnostic_requested
    for i in range(5,8):
        assert not o.acquire((base+i)&0xffffffff,*make(i,(base+i)&0xffffffff)).valid
    assert o.acknowledge((base+7)&0xffffffff).valid
    print('Independent recovery sequence base',hex(base),'passed')
