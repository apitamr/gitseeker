#!/usr/bin/env python3
"""Compares the newest gitseeker, lazygit and gitui in git's own repository: what it takes until the right
thing is on the screen.

    pip install pyte==0.8.2
    python3 scripts/bench.py                      # prints the table
    python3 scripts/bench.py --gitseeker ./gitseeker --rounds 3
    python3 scripts/bench.py --readme README.md   # puts it between the bench marks

hyperfine measures the start, also with a cold file cache. For the keys, each program runs in a terminal of 190 x 50 with its own default
settings, in turns. All output is kept with its time and replayed through a terminal emulator afterwards, so
that reading the screen costs the programs nothing. Memory has rounds of its own, because looking at it takes time.
"""
import argparse, ctypes, fcntl, glob, json, mmap, multiprocessing, os, platform, pty, re, select, shlex, shutil, statistics, struct, subprocess, sys, tarfile, tempfile, termios, threading, time, urllib.request

COLS, ROWS = 190, 50
SOURCE, TAG = "https://github.com/git/git", "v2.50.0"
HYPERFINE = "v2.0.0"
GIT = dict(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
           GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
MAC = sys.platform == "darwin"
ARM = platform.machine() in ("arm64", "aarch64")
DOWN = "\x1b[B"
MANY, LARGE, MEMORY_ROUNDS = 100_000, 1000, 5


class Gitseeker:
    name, project, before, stage, history, shows_commit = "gitseeker", "apitamr/gitseeker", "", " ", "2", True
    archive = f"gitseeker-{'macos' if MAC else 'linux'}-{'arm64' if ARM else 'x86_64'}.tar.gz"


class Lazygit:
    name, project, before, stage, history, shows_commit = "lazygit", "jesseduffield/lazygit", DOWN, " ", "4", True
    archive = f"lazygit_{{}}_{'darwin' if MAC else 'linux'}_{'arm64' if ARM else 'x86_64'}.tar.gz"


class Gitui:
    name, project, before, stage, history, shows_commit = "gitui", "gitui-org/gitui", "", "\r", "2", False
    archive = f"gitui-{'mac' if MAC else 'linux'}{('' if ARM else '-x86') if MAC else ('-aarch64' if ARM else '-x86_64')}.tar.gz"


PROGRAMS = [Gitseeker, Lazygit, Gitui]


def word(kind, n):
    """A word that is found nowhere else, and differs from the next one in every letter."""
    return kind + "".join(chr(ord("A") + (n * step + step) % 26) for step in (1, 3, 5, 7, 9, 11)) + kind


WORDS = {word(k, n): (k, n) for k in "QZ" for n in range(26)}
FIND = re.compile("|".join(WORDS))


def fetch(where, project, archive, tag=None):
    """Unpacks an archive of a release, by default the latest, and gives its folder and its version."""
    releases = f"https://github.com/{project}/releases"
    tag = tag or urllib.request.urlopen(f"{releases}/latest").geturl().rsplit("/", 1)[1]
    version = tag.lstrip("v")
    folder = os.path.join(where, project.replace("/", "-"))
    with urllib.request.urlopen(f"{releases}/download/{tag}/{archive.format(version)}") as r, tarfile.open(fileobj=r, mode="r|gz") as t:
        t.extractall(folder, filter="data")
    return folder, version


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, env={**os.environ, **GIT}, check=True, capture_output=True, text=True).stdout


def code(edit=""):
    """Lines of code, with `edit` at the end of every eighth one."""
    return "".join(f"export function step{i}(value) {{ return value + {i * 70 % 97}; }}{edit if i % 8 == 0 else ''}\n" for i in range(70))


def prepare(repo, source):
    """git's repository with 12 changed files `aaNN.js`, and 12 commits on top that each add a file."""
    subprocess.run(["git", "clone", "-q", "--single-branch", "--branch", TAG, source, repo], env={**os.environ, **GIT}, check=True, stderr=subprocess.DEVNULL)
    git(repo, "switch", "-qc", "bench")
    git(repo, "remote", "remove", "origin")
    for i in range(12):
        open(f"{repo}/aa{i:02}.js", "w").write(code())
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "files")
    for i in reversed(range(12)):
        open(f"{repo}/hist{i:02}.js", "w").write(f"const a = '{word('Z', i)}';\n" + code())
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", f"change number {i}")
    for i in range(12):
        open(f"{repo}/aa{i:02}.js", "w").write(f"const a = '{word('Q', i)}';\n" + code(" // new"))
    git(repo, "status")


def change_lines(repo, lines):
    """Commits the file `aaa.js`, and then changes every line of it but the first."""
    for edit in ("", " // new"):
        with open(repo + "/aaa.js", "w") as f:
            f.write(f"const a = '{word('Q', 0)}';\n")
            f.writelines(f"export const value{i} = {i * 70 % 97};{edit}\n" for i in range(lines))
        if not edit:
            git(repo, "add", "aaa.js")
            git(repo, "commit", "-qm", "file")
    git(repo, "status")


def prepare_many(repo):
    """A repository with very many files, and as many commits that change one each."""
    def data(text):
        return f"data {len(text)}\n{text}\n"
    git(repo, "init", "-q")
    # It would tidy up in the background, while the programs are measured.
    git(repo, "config", "gc.auto", "0")
    git(repo, "config", "maintenance.auto", "false")
    with subprocess.Popen(["git", "fast-import", "--quiet"], cwd=repo, stdin=subprocess.PIPE, text=True) as p:
        for n in range(MANY):
            p.stdin.write(f"commit refs/heads/many\ncommitter t <t@example.com> {1_600_000_000 + n * 600} +0000\n" + data(f"change number {n}"))
            for i in range(MANY) if n == 0 else [n * 7919 % MANY]:
                p.stdin.write(f"M 100644 inline src/part{i % 100}/group{i // 100 % 10}/file{i}.js\n" + data(f"export const a{i} = {n};\n"))
    if p.returncode:
        sys.exit("git could not make the repository with many files")
    git(repo, "switch", "-q", "many")
    git(repo, "gc", "-q")


def drop(paths):
    """Takes files out of the cache of the system, which needs no root, unlike emptying all of it."""
    libc = ctypes.CDLL(None, use_errno=True)
    libc.mmap.restype = ctypes.c_void_p
    libc.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
    libc.msync.argtypes, libc.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int], [ctypes.c_void_p, ctypes.c_size_t]
    libc.mincore.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_char_p]
    os.sync()
    left = pages = 0
    for path in paths:
        with open(path, "rb") as f:
            size = os.fstat(f.fileno()).st_size
            if not size:
                continue
            if not MAC:
                os.posix_fadvise(f.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
            at = libc.mmap(None, size, mmap.PROT_READ, mmap.MAP_SHARED, f.fileno(), 0)
            if MAC:
                libc.msync(at, size, 2)  # MS_INVALIDATE
            seen = ctypes.create_string_buffer(-(-size // mmap.PAGESIZE))
            libc.mincore(at, size, seen)
            libc.munmap(at, size)
            # Linux says that all is there for a file of someone else, such as git.
            if MAC or os.access(path, os.W_OK):
                left += sum(b & 1 for b in seen.raw[:-1])
                pages += len(seen) - 1
    if left * 20 > pages:
        sys.exit(f"{left} of {pages} pages stayed in the cache")


def drop_all(binary, repo):
    """Before a cold start: the program, git and the repository. The libraries of the system stay, and the names and dates of files."""
    exe = subprocess.run(["git", "--exec-path"], capture_output=True, text=True, check=True).stdout.strip() + "/git"
    inside = [os.path.join(d, f) for d, _, files in os.walk(repo + "/.git") for f in files]
    drop({binary, os.path.realpath(exe), os.path.realpath(shutil.which("git")), repo + "/aaa.js", *inside})


if MAC:
    libproc = ctypes.CDLL("/usr/lib/libproc.dylib")


def children(pid):
    if MAC:
        found = (ctypes.c_int * 256)()
        return found[:max(libproc.proc_listchildpids(pid, found, ctypes.sizeof(found)), 0)]
    # Not every kernel has the quick way.
    quick = glob.glob(f"/proc/{pid}/task/*/children")
    out = []
    for path in quick or glob.glob("/proc/[0-9]*/stat"):
        try:
            with open(path) as f:
                text = f.read()
        except OSError:
            continue
        if quick:
            out += map(int, text.split())
        elif int(text.rsplit(")", 1)[1].split()[1]) == pid:
            out.append(int(text.split()[0]))
    return out


def check_children():
    """Without them the memory of git would be missing, and nobody would notice."""
    with subprocess.Popen(["sleep", "5"]) as p:
        found = p.pid in children(os.getpid())
        p.kill()
    if not found:
        sys.exit("the programs that another one started cannot be found here")


def resident(pid, parent=None):
    """Bytes in memory, or 0 if it has ended."""
    if MAC:
        info = (ctypes.c_uint64 * 12)()
        return info[1] if libproc.proc_pidinfo(pid, 4, ctypes.c_uint64(0), info, 96) == 96 else 0  # PROC_PIDTASKINFO
    try:
        # Until a child runs its own program it shares the memory of its parent, which would count twice.
        if parent and os.readlink(f"/proc/{pid}/exe") == os.readlink(f"/proc/{parent}/exe"):
            return 0
        with open(f"/proc/{pid}/statm") as f:
            return int(f.read().split()[1]) * mmap.PAGESIZE
    except OSError:
        return 0


def resident_with_children(pid, parent=None):
    return resident(pid, parent) + sum(resident_with_children(c, pid) for c in children(pid))


# What a terminal answers when a program asks about it.
ANSWERS = [
    (rb"\x1b\[c", b"\x1b[?62;22c"),
    (rb"\x1b\[>q", b"\x1bP>|xterm(390)\x1b\\"),
    (rb"\x1b\[\?u", b"\x1b[?0u"),
    (rb"\x1b\[\?996n", b"\x1b[?997;1n"),
    (rb"\x1b\]11;\?(?:\x07|\x1b\\)", b"\x1b]11;rgb:1414/1616/1c1c\x1b\\"),
    (rb"\x1bP\+q[^\x1b]*\x1b\\", b"\x1bP0+r\x1b\\"),
]


class Session:
    def __init__(self, argv, repo, home, weigh=False):
        self.out, self.keys, self.peak, self.done = [], [], 0, False
        # They remember things, such as the last tab, and would not start the same way twice.
        shutil.rmtree(home, ignore_errors=True)
        for name in glob.glob(repo + "/.git/gitui*"):
            os.remove(name)
        os.makedirs(home + "/lazygit")
        with open(home + "/lazygit/config.yml", "w") as f:
            f.write("disableStartupPopups: true\nupdate:\n  method: never\n")
        # Asked for in the far future, so that it does not ask for a new version.
        os.makedirs(home + "/gitseeker")
        with open(home + "/gitseeker/update", "w") as f:
            f.write("9999999999 \n")
        env = dict(GIT, PATH=os.environ["PATH"], HOME=home, XDG_CONFIG_HOME=home, XDG_STATE_HOME=home, TERM="xterm-256color",
                   COLORTERM="truecolor", LC_ALL="en_US.UTF-8" if MAC else "C.UTF-8")
        ready, go = os.pipe()
        running, closes = os.pipe()  # It closes when the program itself runs, and no longer a copy of Python.
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.close(go)
            os.read(ready, 1)  # Until the window has its size.
            os.chdir(repo)
            os.execve(argv[0], argv, env)
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
        self.start = time.perf_counter()
        os.close(go)
        os.close(ready)
        os.close(closes)
        os.read(running, 1)
        os.close(running)
        self.weigher = threading.Thread(target=self.weigh)
        if weigh:
            self.weigher.start()

    def weigh(self):
        """Keeps the most memory that the program and all it started had at one time."""
        while not self.done:
            self.peak = max(self.peak, resident_with_children(self.pid) / (1 << 20))
            time.sleep(0.0005)

    def read(self, seconds, mark=None, after=0.15):
        """Reads for so many seconds, or until shortly after `mark` came by, and says whether it did."""
        end, tail, seen = time.perf_counter() + seconds, b"", False
        while (left := end - time.perf_counter()) > 0 and select.select([self.fd], [], [], left)[0]:
            try:
                data = os.read(self.fd, 1 << 16)
            except OSError:
                break
            now = time.perf_counter()
            self.out.append((now, data))
            if b"\x1b" in data:
                for ask, answer in ANSWERS:
                    for _ in re.findall(ask, data):
                        os.write(self.fd, answer)
                for mode in re.findall(rb"\x1b\[\?(\d+)\$p", data):
                    os.write(self.fd, b"\x1b[?%s;0$y" % mode)
            tail = tail[-200:] + data
            # Its first and last letter are always the same, so they are not drawn again.
            if mark and not seen and mark[1:-1].encode() in tail:
                end, seen = min(end, now + after), True
        return seen

    def press(self, key, seconds, mark=None):
        self.keys.append(time.perf_counter())
        os.write(self.fd, key.encode())
        self.read(seconds, mark)

    def memory(self):
        return resident(self.pid) / (1 << 20)

    def quit(self):
        """Ends it, and gives the processor time of the program and of every git it ran."""
        self.done = True
        if self.weigher.is_alive():
            self.weigher.join()
        os.write(self.fd, b"q")
        end = time.time() + 5
        while time.time() < end:
            self.read(0.05)
            time.sleep(0.01)
            pid, _, used = os.wait4(self.pid, os.WNOHANG)
            if pid:
                os.close(self.fd)
                return (used.ru_utime + used.ru_stime) * 1000
        os.kill(self.pid, 9)
        sys.exit("a program did not quit")


def first_screen(argv, repo, home):
    """What hyperfine runs: from the start until the first diff is on the screen."""
    s = Session(argv, repo, home)
    seen = s.read(20, word("Q", 0), after=0)
    os.kill(s.pid, 9)
    os.close(s.fd)  # macOS keeps it until someone has read its last output, or nobody can.
    os.waitpid(s.pid, 0)
    sys.exit(0 if seen else f"{argv[0]} never showed the first diff")


def starts(hyperfine, commands, repo, home, rounds, cold=False):
    """Milliseconds until the first diff, for each command those of every run."""
    out, me = home + ".json", [sys.executable, os.path.abspath(__file__)]
    call = [hyperfine, "-N", "--style", "none", "--warmup", "2", "--runs", str(rounds * 2), "--export-json", out]
    for argv in commands:
        if cold:
            call += ["--prepare", shlex.join([*me, "--drop", argv[0], repo])]
        call.append(shlex.join([*me, "--first-screen", repo, home, *argv]))
    subprocess.run(call, check=True)
    with open(out) as f:
        return [[m["time_wall_clock"]["value"] * 1000 for m in r["measurements"]] for r in json.load(f)["results"]]


def shows(kind, n):
    """Whether the change with this number is on the screen, and is the first one there."""
    def check(rows):
        found = next((m for r in rows if (m := FIND.search(r))), None)
        return found is not None and WORDS[found[0]] == (kind, n)
    return check


def one_round(program, binary, repo, home, weigh=False):
    """Goes through 8 files, stages one, and goes through 6 commits. Gives the numbers, the output and the steps."""
    s = Session([binary], repo, home, weigh)
    s.read(20, word("Q", 0))
    s.read(0.7)
    steps = []
    if program.before:
        s.press(program.before, 0.5)
        steps.append(None)
    for i in range(1, 9):
        s.press(DOWN, 3, word("Q", i))
        steps.append(("next file", shows("Q", i)))
    # Some show it before git has it, so this is not read from the screen.
    index, staged = repo + "/.git/index", []
    was = os.stat(index).st_mtime_ns

    def watch():
        while not staged and time.perf_counter() < end:
            if os.stat(index).st_mtime_ns != was:
                staged.append((time.perf_counter() - s.keys[-1]) * 1000)
            time.sleep(0.0005)

    end = time.perf_counter() + 1
    watcher = threading.Thread(target=watch)
    s.keys.append(time.perf_counter())
    watcher.start()
    os.write(s.fd, program.stage.encode())
    s.read(1)
    watcher.join()
    steps.append(None)
    if git(repo, "diff", "--cached", "--name-only") != "aa08.js\n":
        sys.exit(f"{program.name} did not stage the file")
    s.press(program.history, 1)
    steps.append(None)
    for i in range(1, 7):
        s.press(DOWN, 3 if program.shows_commit else 0.25, word("Z", i))
        steps.append(("next commit", shows("Z", i)) if program.shows_commit else None)
    memory = s.memory()
    ends = s.keys[1:] + [time.perf_counter()]
    processor = s.quit()
    git(repo, "reset", "-q")
    git(repo, "status")
    if weigh:
        return memory, s.peak
    return {"processor": [processor], "stage": staged or [None]}, s.out, [(key, end, *step) for key, end, step in zip(s.keys, ends, steps) if step]


def weigh_large(program, binary, repo, home):
    """Shows a large change and stages it. Gives the memory after that, and the most with git."""
    s = Session([binary], repo, home, weigh=True)
    if not s.read(30, word("Q", 0), after=1):
        sys.exit(f"{program.name} never showed the large change")
    if program.before:
        s.press(program.before, 0.5)
    s.press(program.stage, 0.5)
    end = time.perf_counter() + 30
    while not git(repo, "diff", "--cached", "--name-only"):
        if time.perf_counter() > end:
            sys.exit(f"{program.name} did not stage the large change")
        s.read(0.2)
    s.read(2)
    memory = s.memory()
    s.quit()
    git(repo, "reset", "-q")
    git(repo, "status")
    return memory, s.peak


class Replay:
    """Feeds the output to a terminal emulator, piece by piece as it came."""
    # pyte does not know these, or would print them.
    SKIP = re.compile(rb"\x1b[P_^X].*?\x1b\\|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-9;:]*m|\x1b\[[<>=?][0-9;$]*[a-zA-Z]|\x1b[=>78]", re.S)
    SCROLL = re.compile(rb"\x1b\[(\d*)([STb])")
    PARTIAL = re.compile(rb"\x1b(?:[P_^X\]][^\x07\x1b]*\x1b?|\[[0-9;:<>=?$ ]*)?$", re.S)

    def __init__(self, out):
        import pyte
        self.out, self.at, self.rest = out, 0, b""
        self.screen = pyte.Screen(COLS, ROWS)
        self.stream = pyte.ByteStream(self.screen)
        self.rows = [""] * ROWS

    def scroll(self, n, step):
        top, bottom = self.screen.margins or (0, ROWS - 1)
        y = self.screen.cursor.y
        for _ in range(n):
            self.screen.cursor.y = bottom if step == "index" else top
            getattr(self.screen, step)()
        self.screen.cursor.y = y

    def feed(self, data):
        data = self.rest + data
        cut = self.PARTIAL.search(data)
        self.rest = data[cut.start():] if cut else b""
        data = self.SKIP.sub(b"", data[:cut.start()] if cut else data)
        at = 0
        for m in self.SCROLL.finditer(data):
            self.stream.feed(data[at:m.start()])
            n = int(m[1] or 1)
            if m[2] == b"b":
                self.stream.feed(data[m.start() - 1:m.start()] * n)
            else:
                self.scroll(n, "index" if m[2] == b"S" else "reverse_index")
            at = m.end()
        self.stream.feed(data[at:])

    def now(self):
        """The text on the screen. Only reads the rows again that changed."""
        for y in self.screen.dirty:
            row = self.screen.buffer[y]
            self.rows[y] = "".join(row[x].data if x in row else " " for x in range(COLS))
        self.screen.dirty.clear()
        return self.rows

    def when(self, since, before, check):
        """Milliseconds from `since` until `check` holds, or None if that is not `before` the next key."""
        while self.at < len(self.out) and self.out[self.at][0] < since:
            self.feed(self.out[self.at][1])
            self.at += 1
        while self.at < len(self.out) and self.out[self.at][0] < before:
            when, data = self.out[self.at]
            self.feed(data)
            self.at += 1
            if check(self.now()):
                return (when - since) * 1000
        return None


ROUNDS = []


def replay(n):
    program, (got, out, steps) = ROUNDS[n]
    r = Replay(out)
    for since, before, what, check in steps:
        got.setdefault(what, []).append(r.when(since, before, check))
    return program.name, got


def machine():
    if MAC:
        cpu = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
        return f"{cpu}, macOS {platform.mac_ver()[0]}"
    with open("/proc/cpuinfo") as f:
        cpu = re.search(r"model name\s*: (.*)", f.read())
    return f"{cpu[1] if cpu else platform.machine()} with {os.cpu_count()} cores, {platform.freedesktop_os_release()['PRETTY_NAME']}"


def middle(values):
    """The median, and where the middle half of the values begins and ends."""
    low, mid, high = statistics.quantiles(values, n=4, method="inclusive") if len(values) > 1 else values * 3
    return mid, low, high


def row(title, unit, values):
    """In bold are the best, and those that are too close to it to call."""
    shown = [middle(v) if v else None for v in values]
    best = min(m for m in shown if m)
    digits = 1 if best[0] < 10 else 0
    cells = []
    for m in shown:
        if m:
            mid, low, high = (f"{v:.{digits if v < 10 else 0}f}" for v in m)
            mid = f"**{mid} {unit}**" if m[1] <= best[2] else f"{mid} {unit}"
        cells.append(f"{mid} ({low}–{high})" if m else "–")
    return f"| {title} | " + " | ".join(cells) + " |"


def table(versions, own, got, rounds):
    """Both tables in Markdown, and what has to be known about them."""
    def rows(unit, *wanted):
        for title, what in wanted:
            values = [got[p.name].get(what, []) for p in PROGRAMS]
            for p, v in zip(PROGRAMS, values):
                if None in v:
                    sys.exit(f"{p.name} did not show '{what}' {v.count(None)} times of {len(v)}")
            yield row(title, unit, values)

    def head(title):
        return ["", f"| {title} | " + " | ".join(f"{p.name} {v}" for p, v in zip(PROGRAMS, versions)) + " |", "|---|" + "--:|" * len(PROGRAMS)]

    version = subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.split()[2]
    return "\n".join([
        *head("Time")[1:],
        *rows("ms", ("Start, until the first diff", "start"), (f"Start with a diff of {2 * LARGE:,} lines", "warm"),
              ("That diff with a cold file cache", "cold"), (f"That diff in {MANY:,} files and commits", "many"),
              ("Next file, until its diff", "next file"), ("Stage a file, until git has it", "stage"),
              ("Next commit, until its diff", "next commit"), ("Processor time of a whole round", "processor")),
        *head("Memory"),
        *rows("MB", ("The program, after a round", "memory"), ("The most in a round, with git", "peak"),
              (f"The program, in {MANY:,} files and commits", "many memory"), ("The most there, with git", "many peak"),
              (f"The program, with {MANY:,} changed lines", "lines memory"), ("The most there, with git", "lines peak")),
        "",
        f"Less is better. Medians, and the range of the middle half of the runs. In bold: the best, and what is too close to it to call. "
        f"Measured on {time.strftime('%Y-%m-%d', time.gmtime())} with {machine()}, git {version}, in git's own repository at {TAG}.",
        "",
        "- **Who made this:** the author of gitseeker. All three run with their own default settings, and the script is there for you to check.",
        f"- **Runs:** {rounds} rounds for the keys, {rounds * 2} starts and {MEMORY_ROUNDS} runs for the memory. A start includes {own:.0f} ms of measuring.",
        "- **With git:** gitseeker and lazygit run git for their work, and gitui has its own built in. So compare the rows with git. "
        "What two processes share counts twice, and a git that ends within a few milliseconds can be missed.",
        f"- **Not the same work:** gitseeker shows only the first 1 MB of a diff and says so below it, which cuts the {MANY:,} changed lines, and nothing else here. "
        "gitui shows no diff next to its commits.",
        f"- **Cold** means that the program, git and the repository are not in the file cache. The libraries of the system are, so it is not like after a restart.",
        f"- **The repository with {MANY:,} files and commits** is made by the script. Its files are tiny, and it has no branches.",
    ])


def put(path, text):
    with open(path) as f:
        old = f.read()
    new, n = re.subn(r"(<!-- bench -->\n).*?(<!-- /bench -->)", lambda m: m[1] + text + "\n" + m[2], old, flags=re.S)
    if n != 1:
        sys.exit(f"{path} needs one <!-- bench --> and <!-- /bench -->")
    with open(path, "w") as f:
        f.write(new)


def main():
    if sys.argv[1:2] == ["--first-screen"]:
        repo, home, *argv = sys.argv[2:]
        first_screen(argv, repo, home)
    if sys.argv[1:2] == ["--drop"]:
        return drop_all(*sys.argv[2:])
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--rounds", type=int, default=10)
    ask.add_argument("--gitseeker", help="this program instead of the latest release")
    ask.add_argument("--source", default=SOURCE, help="a clone of git's repository, to not download it")
    ask.add_argument("--readme", help="the file to put the table in")
    ask.add_argument("--table", help="a table from before, to put in --readme without measuring")
    a = ask.parse_args()
    if a.table:
        with open(a.table) as f:
            return put(a.readme, f.read().strip())
    with tempfile.TemporaryDirectory() as where:
        where = os.path.realpath(where)
        repo, home = where + "/git", where + "/home"
        system = "apple-darwin" if MAC else "unknown-linux-musl"
        name = f"hyperfine-{HYPERFINE}-{'aarch64' if ARM else 'x86_64'}-{system}"
        hyperfine = fetch(where, "sharkdp/hyperfine", name + ".tar.gz", HYPERFINE)[0] + f"/{name}/hyperfine"
        binaries, versions = [], []
        for p in PROGRAMS:
            if p is Gitseeker and a.gitseeker:
                binary = os.path.realpath(a.gitseeker)
                version = subprocess.run([binary, "--version"], capture_output=True, text=True, check=True).stdout.split()[1]
            else:
                folder, version = fetch(where, p.project, p.archive)
                binary = f"{folder}/{p.name}"
            binaries.append(binary)
            versions.append(version)
        commands = [[b] for b in binaries]
        got = {p.name: {} for p in PROGRAMS}

        def say(what):
            print(what, file=sys.stderr, flush=True)

        check_children()
        say("getting git's repository" if a.source == SOURCE else "copying git's repository")
        prepare(repo, a.source)
        large, many, lines = (f"{where}/{name}" for name in ("large", "many", "lines"))
        say(f"making a repository with {MANY:,} files and commits")
        git(where, "clone", "-q", repo, large)
        for path in (many, lines):
            os.mkdir(path)
        prepare_many(many)
        git(lines, "init", "-q")
        for path, count in ((large, LARGE), (many, LARGE), (lines, MANY)):
            change_lines(path, count)
        say("the starts")
        [*first, own] = starts(hyperfine, [*commands, ["/bin/echo", word("Q", 0)]], repo, home, a.rounds)
        for what, runs in (("start", first), ("warm", starts(hyperfine, commands, large, home, a.rounds)),
                           ("cold", starts(hyperfine, commands, large, home, a.rounds, cold=True)), ("many", starts(hyperfine, commands, many, home, a.rounds))):
            for p, values in zip(PROGRAMS, runs):
                got[p.name][what] = values

        def in_turns(n):
            turn = n % len(PROGRAMS)
            return (list(zip(PROGRAMS, binaries)) * 2)[turn:turn + len(PROGRAMS)]

        for n in range(a.rounds + 1):
            say(f"round {n} of {a.rounds}")
            for p, binary in in_turns(n):
                one = one_round(p, binary, repo, home)
                # The first round only warms up.
                if n:
                    ROUNDS.append((p, one))
        for n in range(MEMORY_ROUNDS):
            say(f"memory {n + 1} of {MEMORY_ROUNDS}")
            for p, binary in in_turns(n):
                for what, (memory, peak) in (("", one_round(p, binary, repo, home, weigh=True)), ("many ", weigh_large(p, binary, many, home)),
                                             ("lines ", weigh_large(p, binary, lines, home))):
                    got[p.name].setdefault(what + "memory", []).append(memory)
                    got[p.name].setdefault(what + "peak", []).append(peak)
    with multiprocessing.get_context("fork").Pool() as pool:
        for name, numbers in pool.imap(replay, range(len(ROUNDS))):
            for what, values in numbers.items():
                got[name].setdefault(what, []).extend(values)
    text = table(versions, statistics.median(own), got, a.rounds)
    print(text)
    if a.readme:
        put(a.readme, text)


if __name__ == "__main__":
    main()
