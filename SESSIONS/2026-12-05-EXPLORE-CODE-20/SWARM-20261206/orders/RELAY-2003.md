# Relay 2003Z: one command for every change: ci.sh (L01)

Neural first: this file exists before any message is sent; each message only points here.

L01's ci.sh runs end to end (pkg/L01 at 4bbd9a7). Every lane, before READY and before every merge:
  /tmp/vk/build/wt/L01/tools/explore/theme/ci.sh /tmp/vk/build/wt/<ID>
It needs no browser and no slot. It prints one line per broken check (job | test | file:line | owning lane). Expected failures, where the package that builds a rule has not landed, are listed apart. Exit 0 is green. QA_STRICT=1 makes expected failures fail too. ci.sh --self-test shows its tripwire: it fails if a browser process appears while it runs.
On base/3: 69 seconds at load 9.6, 0 broken, 27 expected.
Coordinator's rule (now in ../ops/RULES.md): a tree that is red on ci.sh does not ask for the browser slot, and is not merged into a train.
A1, I1, I2: use it on every head and every t4 branch from now, in place of your separate no-browser steps, and tell L01 through the coordinator what it misses.
Still to come from L01: its seconds on train 3b and train/4-pre, the guard for the push holder, and the workflow file as a diff for the owner.
