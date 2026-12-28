"""datos.py HOME SET...: the made-up data of each test, inside the cage's home. `datos.py HOME rm SET...` deletes it.
Sets: home p3k p100k tree p10k big photos. Refuses to leave less than 4 GB free."""
import os, random, shutil, subprocess, sys, time

FLOOR = 4.2e9
H = sys.argv[1]; B = H + "/Projects/bench"
NOW = 1798000000
EXT = ["txt", "md", "csv", "json", "log"]


def room(need):
    free = shutil.disk_usage(H).free
    if free - need < FLOOR: sys.exit(f"no room: {free/1e9:.2f} GB free, {need/1e9:.2f} GB needed")


def files(folder, n):
    room(n * 4500)
    r = random.Random(n); os.makedirs(folder)
    for i in range(n):
        p = f"{folder}/{['note','report','data','entry','memo'][i % 5]}-{i:06}.{EXT[r.randrange(5)]}"
        with open(p, "w") as f: f.write(f"line {i}\n" * r.randint(1, 20))
        t = NOW - r.randrange(2 * 365 * 86400); os.utime(p, (t, t))


def home():
    for d in "Desktop Documents Downloads Music Pictures Videos Projects Templates Public".split(): os.makedirs(f"{H}/{d}", exist_ok=True)
    for name, size in [("notes.txt", 812), ("budget.ods", 48211), ("manual.pdf", 384220)]:
        with open(f"{H}/{name}", "wb") as f: f.truncate(size)


def tree():
    room(100000 * 4500)
    r = random.Random(5)
    for d in range(2000):
        folder = f"{B}/tree/folder-{d:04}"; os.makedirs(folder)
        for i in range(50):
            if d == 1234 and i == 17: name = "zebra-crossing.txt"
            else: name = f"{['note','report','data','entry','memo'][i % 5]}-{d:04}-{i:02}.{EXT[r.randrange(5)]}"
            with open(f"{folder}/{name}", "w") as f: f.write("x\n")


def p10k():
    room(3 * 10000 * 4500)
    os.makedirs(B + "/p10k/source"); os.makedirs(B + "/p10k/paste here")
    r = random.Random(10)
    for i in range(10000):
        with open(f"{B}/p10k/source/item-{i:05}.bin", "wb") as f: f.write(r.randbytes(4096))


def big():
    room(2.3e9)
    os.makedirs(B + "/big/source"); os.makedirs(B + "/big/paste here")
    r = random.Random(1)
    with open(B + "/big/source/one gigabyte.bin", "wb") as f:
        for _ in range(1024): f.write(r.randbytes(1 << 20))


def photos():
    room(900e6)
    subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/photos.py", B + "/photos/two hundred", "200", "4000", "3000"], check=True)


def p3k(): files(B + "/p3k/three thousand", 3000)
def p100k(): files(B + "/p100k/hundred thousand", 100000)


if sys.argv[2] == "rm":
    for s in sys.argv[3:]:
        if s != "home": shutil.rmtree(f"{B}/{s}", ignore_errors=True)
    shutil.rmtree(H + "/.local/share/Trash", ignore_errors=True)
else:
    for s in sys.argv[2:]: globals()[s]()
os.sync()
print("free", round(shutil.disk_usage(H).free / 1e9, 2), "GB")
