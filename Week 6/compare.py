import os, re, subprocess, time

GEM5 = "/home/thien/workspace/gem5/build/RISCV/gem5.opt"

def run(cmd, l2="0", binary=""):
    env = dict(os.environ, GEM5_BINARY=binary, GEM5_L2=l2)
    start = time.time()
    out = subprocess.run(cmd, env=env, check=True, capture_output=True, text=True).stdout
    return out, time.time() - start

def checksum(out):
    return re.search(r"Checksum: (\d+)", out).group(1)

def stat(folder, name):
    text = open(folder + "/stats.txt").read()
    return float(re.search("^" + name + r"\s+([\d.]+)", text, re.M).group(1))

print("%-11s %-6s %9s %9s %8s %7s" % ("benchmark", "tool", "host(s)", "sim(ms)", "IPC", "output"))
for b in ["matrix_mul", "sorting", "encryption"]:
    binary = os.path.abspath("build/" + b)
    out, t = run(["qemu-riscv64", binary])
    ref = checksum(out)
    print("%-11s %-6s %9.3f %9s %8s %7s" % (b, "QEMU", t, "-", "-", "-"))
    for l2, name in [("0", "L1"), ("1", "L1+L2")]:
        folder = "compare_results/" + b + "_" + name
        os.makedirs(folder, exist_ok=True)
        out, t = run([GEM5, "--outdir=" + folder, "gem5/riscv_o3.py"], l2, binary)
        ms = stat(folder, "simTicks") / 1e9
        ipc = stat(folder, "system.cpu.ipc")
        same = "OK" if checksum(out) == ref else "SAI"
        print("%-11s %-6s %9.2f %9.3f %8.3f %7s" % (b, name, t, ms, ipc, same), flush=True)
