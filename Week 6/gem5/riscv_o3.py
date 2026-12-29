import os
import m5
from m5.objects import *

binary = os.path.abspath(os.environ["GEM5_BINARY"])
use_l2 = os.environ.get("GEM5_L2", "0") == "1"

if not os.path.isfile(binary):
    raise FileNotFoundError(binary)

# System configuration
system = System()
system.clk_domain = SrcClockDomain(
    clock="1GHz",
    voltage_domain=VoltageDomain()
)
system.mem_mode = "timing"
system.mem_ranges = [AddrRange("8GiB")]

# O3 CPU configuration
system.cpu = RiscvO3CPU()

system.cpu.fetchWidth = 4
system.cpu.decodeWidth = 4
system.cpu.renameWidth = 4
system.cpu.dispatchWidth = 4
system.cpu.issueWidth = 4
system.cpu.wbWidth = 4
system.cpu.commitWidth = 4
system.cpu.numROBEntries = 128

# Main memory bus
system.membus = SystemXBar()

# L1 Instruction Cache
system.cpu.icache = Cache(
    size="16KiB",
    assoc=2,
    tag_latency=2,
    data_latency=2,
    response_latency=2,
    mshrs=4,
    tgts_per_mshr=20,
)

# L1 Data Cache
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
system.cpu.dcache.cpu_side = system.cpu.dcache_port

# Optional L2 Cache
if use_l2:
    system.l2bus = L2XBar()

    system.cpu.icache.mem_side = system.l2bus.cpu_side_ports
    system.cpu.dcache.mem_side = system.l2bus.cpu_side_ports

    system.l2cache = Cache(
        size="256KiB",
        assoc=8,
        tag_latency=12,
        data_latency=12,
        response_latency=12,
        mshrs=20,
        tgts_per_mshr=12,
    )

    system.l2cache.cpu_side = system.l2bus.mem_side_ports
    system.l2cache.mem_side = system.membus.cpu_side_ports

else:
    system.cpu.icache.mem_side = system.membus.cpu_side_ports
    system.cpu.dcache.mem_side = system.membus.cpu_side_ports

# Memory controller
system.mem_ctrl = MemCtrl()
system.mem_ctrl.dram = DDR3_1600_8x8()
system.mem_ctrl.dram.range = system.mem_ranges[0]
system.mem_ctrl.port = system.membus.mem_side_ports

system.system_port = system.membus.cpu_side_ports

# RISC-V SE workload
system.cpu.createInterruptController()

system.workload = SEWorkload.init_compatible(binary)

process = Process()
process.cmd = [binary]

system.cpu.workload = process
system.cpu.createThreads()

root = Root(full_system=False, system=system)

# Run simulation
m5.instantiate()

cache_mode = "L1 + L2" if use_l2 else "L1 only"

print(f"Running: {binary}")
print("CPU: RiscvO3CPU")
print(f"Cache: {cache_mode}")

exit_event = m5.simulate()

print(f"Exited at tick {m5.curTick()}: {exit_event.getCause()}")
