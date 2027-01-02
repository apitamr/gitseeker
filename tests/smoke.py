#!/usr/bin/env python3
"""Drives the built program in a real terminal: python3 tests/smoke.py ./gitseeker"""
import fcntl, os, pty, select, struct, subprocess, sys, tempfile, termios, time

binary = os.path.abspath(sys.argv[1])
home = tempfile.mkdtemp()
repo = os.path.join(home, "repo")
# Nothing of the user's own: no settings, no editor, no hooks.
env = dict(
    PATH=os.environ["PATH"], HOME=home, XDG_CONFIG_HOME=home, TERM="xterm-256color", COLORTERM="truecolor", LC_ALL="C.UTF-8",
    GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
    GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com",
)

# Asked for in the far future, so that no window about a new version comes in between.
os.makedirs(os.path.join(home, ".local/state/gitseeker"))
with open(os.path.join(home, ".local/state/gitseeker/update"), "w") as f:
    f.write("9999999999 \n")


def git(*args):
    return subprocess.run(["git", *args], cwd=repo, env=env, check=True, capture_output=True, text=True).stdout.strip()


def write(text, name="a.txt"):
    with open(os.path.join(repo, name), "w") as f:
        f.write(text)


class Terminal:
    def __init__(self):
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            time.sleep(0.2)  # Until the window has its size.
            os.execve(binary, [binary, repo], env)
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", 30, 110, 0, 0))
        self.seen = b""

    def read(self, seconds):
        if select.select([self.fd], [], [], seconds)[0]:
            try:
                self.seen += os.read(self.fd, 1 << 16)
            except OSError:
                pass

    def until(self, what, done, seconds=20):
        end = time.time() + seconds
        while not done():
            if time.time() > end:
                sys.exit(f"FAIL {what}\n--- screen output\n{self.seen[-3000:]!r}")
            self.read(0.05)
        print("ok  ", what)

    def shows(self, text, seconds=20):
        self.until(f"the screen shows {text!r}", lambda: text.encode() in self.seen, seconds)

    def press(self, keys):
        self.seen = b""
        os.write(self.fd, keys.encode())


os.mkdir(repo)
git("init", "-q", "-b", "main")
same = "".join(f"same {i}\n" for i in range(9))
write("one\n" + same)
git("add", ".")
git("commit", "-qm", "first")
write("ONE\n" + same + "four\nfive\n")
write("first draft\n", "b.txt")

t = Terminal()
t.shows("a.txt")
t.shows("five")
if "⋯".encode() in t.seen:
    sys.exit("FAIL a gap of three lines is folded")
print("ok   a small gap is not folded")
end = time.time() + 0.5  # The next file is read before a key asks for it.
while time.time() < end:
    t.read(0.05)
write("second draft\n", "b.txt")
t.press("j")
t.shows("second draft", 4)  # Without waiting for the refresh every 10 seconds.
t.press("k")
t.shows("five")
t.press("l")
t.shows("lines")
t.press("\r]")  # Pick lines, in the second change.
t.shows("old side")
t.press(" ")
t.until("space stages one line", lambda: git("diff", "--cached", "-U0").endswith("+four"))
t.press("\x1b")
t.shows("previous")  # Escape and the next key read at once would be alt and that key.
t.press("c")
t.shows("description")
t.press("Add four\tBecause it was missing")
t.press("\x13")
t.until("ctrl-s commits", lambda: git("log", "-1", "--format=%B") == "Add four\n\nBecause it was missing")
t.until("the rest is still there", lambda: git("status", "--porcelain") == "M a.txt\n?? b.txt")
t.shows("History")
t.press("q")
status = []


def ended():
    pid, code = os.waitpid(t.pid, os.WNOHANG)
    status.append(code)
    return pid != 0


t.until("q quits", ended)
if status[-1] != 0:
    sys.exit(f"FAIL it ended with {status[-1]}")
