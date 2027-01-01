"""Cross-check mock log against the existing independent host reference."""
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] /
                       "host_protocol"))
import reference as host

packets = [bytes.fromhex(line[5:]) for line in Path("mock.log").read_text().splitlines()
           if line.startswith("WIRE ")]
assert len(packets) == 4 and packets[-1] == host.REPLY
for p, result in zip(packets, ["restarted", "stale", "fresh", "baseline"]):
    receiver = host.Receiver(6, 0x1233)
    if result in ("stale", "fresh"):
        receiver.count = 1
    assert receiver.poll(0) == host.POLL
    assert receiver.accept(p, 2) == result
    print("PASS host", host.read(p), result)


