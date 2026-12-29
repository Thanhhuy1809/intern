import os

import m5
from m5.objects import *


binary = os.path.abspath(os.environ["GEM5_BINARY"])
cpu_kind = os.environ.get("GEM5_CPU", "timing").lower()

cpu_classes = {
    "timing": RiscvTimingSimpleCPU,
    "minor": RiscvMinorCPU,
}

if cpu_kind not in cpu_classes:
    raise ValueError("GEM5_CPU must be timing or minor")

if not os.path.isfile(binary):
    raise FileNotFoundError(binary)

system = System()
system.clk_domain = SrcClockDomain(
    clock="1GHz",
    voltage_domain=VoltageDomain()
)
system.mem_mode = "timing"
system.mem_ranges = [AddrRange("8GiB")]

system.cpu = cpu_classes[cpu_kind]()
system.membus = SystemXBar()

system.cpu.icache = Cache(
    size="16KiB",
    assoc=2,
    tag_latency=2,
    data_latency=2,
    response_latency=2,
    mshrs=4,
    tgts_per_mshr=20,
)
system.cpu.dcache = Cache(
    size="64KiB",
    assoc=2,
    tag_latency=2,
    data_latency=2,
    response_latency=2,
    mshrs=4,
    tgts_per_mshr=20,
)

system.cpu.icache.cpu_side = system.cpu.icache_port
system.cpu.icache.mem_side = system.membus.cpu_side_ports
system.cpu.dcache.cpu_side = system.cpu.dcache_port
system.cpu.dcache.mem_side = system.membus.cpu_side_ports

system.cpu.createInterruptController()

system.mem_ctrl = MemCtrl()
system.mem_ctrl.dram = DDR3_1600_8x8()
system.mem_ctrl.dram.range = system.mem_ranges[0]
system.mem_ctrl.port = system.membus.mem_side_ports
system.system_port = system.membus.cpu_side_ports

system.workload = SEWorkload.init_compatible(binary)
process = Process()
process.cmd = [binary]
system.cpu.workload = process
system.cpu.createThreads()

root = Root(full_system=False, system=system)

m5.instantiate()
print(f"Running {binary} with {cpu_kind} CPU")
exit_event = m5.simulate()
print(f"Exited at tick {m5.curTick()}: {exit_event.getCause()}")
