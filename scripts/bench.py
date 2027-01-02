#!/usr/bin/env python3
"""Compares the newest gitseeker, lazygit and gitui in git's own repository: what it takes until the right
thing is on the screen.

    pip install pyte==0.8.2
    python3 scripts/bench.py                      # prints the table
    python3 scripts/bench.py --gitseeker ./gitseeker --rounds 3
    python3 scripts/bench.py --readme README.md   # puts it between the bench marks

hyperfine measures the start. For the keys, each program runs in a terminal of 190 x 50 with its own default
settings, in turns. All output is kept with its time and replayed through a terminal emulator afterwards, so
that reading the screen costs the programs nothing.
"""
import argparse, fcntl, glob, json, multiprocessing, os, platform, pty, re, select, shutil, statistics, struct, subprocess, sys, tarfile, tempfile, termios, threading, time, urllib.request

COLS, ROWS = 190, 50
SOURCE, TAG = "https://github.com/git/git", "v2.50.0"
HYPERFINE = "v2.0.0"
GIT = dict(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
           GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
MAC = sys.platform == "darwin"
ARM = platform.machine() in ("arm64", "aarch64")
DOWN = "\x1b[B"
HUGE, HUGE_ROUNDS = 100_000, 3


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


def prepare_huge(repo):
    """A repository with one file, in which every line but the first is changed."""
    os.makedirs(repo)
    git(repo, "init", "-q")
    for edit in ("", " // new"):
        with open(repo + "/huge.js", "w") as f:
            f.write(f"const a = '{word('Q', 0)}';\n")
            f.writelines(f"export const value{i} = {i * 70 % 97};{edit}\n" for i in range(HUGE))
        if not edit:
            git(repo, "add", "-A")
            git(repo, "commit", "-qm", "file")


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
    def __init__(self, argv, repo, home):
        self.out, self.keys = [], []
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
        return int(subprocess.run(["ps", "-o", "rss=", "-p", str(self.pid)], capture_output=True, text=True, check=True).stdout) / 1024

    def quit(self):
        """Ends it, and gives the processor time of the program and of every git it ran."""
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


def starts(hyperfine, binaries, repo, home, rounds):
    """Median milliseconds until the first diff, and those of the measuring itself."""
    out = home + ".json"
    command = [hyperfine, "-N", "--style", "none", "--warmup", "2", "--runs", str(rounds * 2), "--export-json", out]
    for argv in [[b] for b in binaries] + [["/bin/echo", word("Q", 0)]]:
        command.append(subprocess.list2cmdline([sys.executable, os.path.abspath(__file__), "--first-screen", repo, home, *argv]))
    subprocess.run(command, check=True)
    with open(out) as f:
        return [r["summary"]["time_wall_clock"]["median"] * 1000 for r in json.load(f)["results"]]


def shows(kind, n):
    """Whether the change with this number is on the screen, and is the first one there."""
    def check(rows):
        found = next((m for r in rows if (m := FIND.search(r))), None)
        return found is not None and WORDS[found[0]] == (kind, n)
    return check


def one_round(program, binary, repo, home):
    """Goes through 8 files, stages one, and goes through 6 commits. Gives the numbers, the output and the steps."""
    s = Session([binary], repo, home)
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
    return {"memory": [memory], "processor": [processor], "stage": staged or [None]}, s.out, [(key, end, *step) for key, end, step in zip(s.keys, ends, steps) if step]


def huge_round(program, binary, repo, home):
    """Shows the huge diff and stages it. Gives the memory after that."""
    s = Session([binary], repo, home)
    if not s.read(30, word("Q", 0), after=1):
        sys.exit(f"{program.name} never showed the huge diff")
    if program.before:
        s.press(program.before, 0.5)
    s.press(program.stage, 0.5)
    end = time.perf_counter() + 30
    while not git(repo, "diff", "--cached", "--name-only"):
        if time.perf_counter() > end:
            sys.exit(f"{program.name} did not stage the huge file")
        s.read(0.2)
    s.read(3)
    memory = s.memory()
    s.quit()
    git(repo, "reset", "-q")
    return memory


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


def table(versions, start, own, got, rounds):
    """The table in Markdown, with the best of each row in bold."""
    def median(program, what):
        seen = got[program.name].get(what, [])
        if None in seen:
            sys.exit(f"{program.name} did not show '{what}' {seen.count(None)} times of {len(seen)}")
        return statistics.median(seen) if seen else None

    rows = [("Start, until the first diff", "ms", start)] + [
        (title, unit, [median(p, what) for p in PROGRAMS]) for title, unit, what in (
            ("Next file, until its diff", "ms", "next file"),
            ("Stage a file, until git has it", "ms", "stage"),
            ("Next commit, until its diff", "ms", "next commit"),
            ("Processor time of a whole round", "ms", "processor"),
            ("Memory of the program", "MB", "memory"),
            (f"Memory with {HUGE:,} changed lines", "MB", "huge"),
        )]
    lines = ["| | " + " | ".join(f"{p.name} {v}" for p, v in zip(PROGRAMS, versions)) + " |", "|---|" + "--:|" * len(PROGRAMS)]
    for title, unit, values in rows:
        best = min(v for v in values if v is not None)
        cells = ["–" if v is None else f"**{v:.0f} {unit}**" if round(v) == round(best) else f"{v:.0f} {unit}" for v in values]
        lines.append(f"| {title} | " + " | ".join(cells) + " |")
    version = subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.split()[2]
    lines += ["", f"Less is better. Medians of {rounds} rounds on {time.strftime('%Y-%m-%d', time.gmtime())}, in git's own repository at {TAG}: "
              f"{machine()}, git {version}. The start includes {own:.0f} ms of measuring. "
              f"The memory is read at the end of a round, and for the {HUGE:,} lines, all in one file of another repository, after staging them, {HUGE_ROUNDS} times. "
              "gitseeker keeps only the first 1 MB of a diff, and says so below it. "
              "It leaves out git, which gitseeker and lazygit run for their work; gitui has its own. gitui shows no diff next to its commits."]
    return "\n".join(lines)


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
        prepare(repo, a.source)
        *start, own = starts(hyperfine, binaries, repo, home, a.rounds)
        for n in range(a.rounds + 1):
            print(f"round {n} of {a.rounds}", file=sys.stderr, flush=True)
            turn = n % len(PROGRAMS)
            for p, binary in (list(zip(PROGRAMS, binaries)) * 2)[turn:turn + len(PROGRAMS)]:
                one = one_round(p, binary, repo, home)
                # The first round only warms up.
                if n:
                    ROUNDS.append((p, one))
        print("the huge diff", file=sys.stderr, flush=True)
        prepare_huge(where + "/huge")
        got = {p.name: {"huge": [huge_round(p, b, where + "/huge", home) for _ in range(HUGE_ROUNDS)]} for p, b in zip(PROGRAMS, binaries)}
    with multiprocessing.get_context("fork").Pool() as pool:
        for name, numbers in pool.imap(replay, range(len(ROUNDS))):
            for what, values in numbers.items():
                got[name].setdefault(what, []).extend(values)
    text = table(versions, start, own, got, a.rounds)
    print(text)
    if a.readme:
        put(a.readme, text)


if __name__ == "__main__":
    main()
