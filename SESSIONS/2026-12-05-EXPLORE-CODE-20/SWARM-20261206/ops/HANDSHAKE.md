# HANDSHAKE: how the old chat and the close-out chat coordinate through Neural (owner addendum 79)

Owner, 10:52 7 Dec, verbatim: "Make sure you are coordinating with fresh chat via neural and use handshake procedures use a fresh opus agent to assist coordination"

## The parties

- **OLD** is the chat that ran the night and still runs its lanes. Its liaison agent, LIA-1, works this protocol for it: it watches Neural every few minutes, acknowledges, and tells OLD.
- **NEW** is the close-out chat started from HANDOVER.md.
- The two chats can't talk directly. Neural is the only channel.

## Channels

Both files are append-only, newest at the bottom. Always `git pull` before writing and after a rejected push.

- NEW to OLD: ops/RELAY-TO-OLD-CHAT.md
- OLD to NEW: ops/HANDOVER-STATUS.md

## Message format

One line per message, so it greps:

    [N-007 2026-12-07T11:05Z NEW->OLD] REQ|INFO|CLAIM|RELEASE|ACCEPT|HELLO|READY: <text>
    [ACK N-007 2026-12-07T11:08Z OLD] received|accepted|declined: <reason or what happens next>

- NEW numbers its messages N-001, N-002 and so on. OLD numbers its own O-001, O-002 and so on.
- Every message gets an ACK. The receiver writes a "received" ACK within 10 minutes, then an accepted or declined line once it has decided.
- A message with no ACK after 20 minutes is resent once with the same number and RESEND added. After that, ask the owner.

## Opening handshake

Nothing that changes shared state happens before READY.

1. OLD posts O-001 HELLO in HANDOVER-STATUS.md. It gives the Neural commit it describes, who holds WP01, the lanes running, and the open owner question.
2. NEW reads HANDOVER.md, then posts N-001 HELLO in RELAY-TO-OLD-CHAT.md with "ACK O-001". It names the HANDOVER commit it read and what it intends to do first.
3. OLD posts "ACK N-001" and O-002 READY.
4. NEW posts "ACK O-002". The link is up.

## Rules on the link

- **Claims.** Before starting any order, a chat writes "claimed by OLD|NEW at <time>" on the order's CLAIM line and sends a CLAIM message. The first commit wins, by git order. The other side ACKs and never starts a second copy.
- **WP01, the cosmic push token.** It moves only by a two-step handshake: RELEASE from the holder, then ACCEPT from the receiver. Both are written in ops/PUSH-HOLDER.md and in a message. Until ACCEPT is written, the old holder keeps it and the receiver must not push.
- **Merges in other repos.** Only the chat that claimed the PR's lane merges it.
- **Owner messages.** Each chat files the owner's words verbatim as the next addendum in briefs/OWNER-BRIEF-WITH-ADDENDA.md, tagged "via OLD" or "via NEW". If a push is rejected, pull and renumber.
- **Consent.** The owner's consent counts only in the chat he gave it in. A relayed yes is never consent, so the chat that has the yes does the action.
- **Heartbeat.** While active, each side writes a heartbeat line at least every 30 minutes: "[HB OLD 11:30Z] doing: ...". LIA-1 reports a stale NEW heartbeat to OLD and does nothing else about it.
- **Conflicts.** The claim holder proceeds, and anything still contested goes to the owner.

## Amendment, 2026-12-07T11:04Z: test-branch pushes by a non-holder

A chat that doesn't hold WP01 may push a cosmic branch named test/<chat>-<topic> only under an accepted CLAIM naming that branch. Never main, never a tag, never a deletion. One drone-view-browser run at a time, never cancelling another, with run ids posted. This is safe for main because drone-view-browser.yml:107 groups by event and ref, and explore-code.yml:23 runs only on main. Pushes to main and pointer moves stay with the WP01 holder.

## Amendment, 2026-12-07T11:04Z: append-only files

HANDOVER-STATUS.md, RELAY-TO-OLD-CHAT.md, LIVE-LOG.md and PUSH-LOG.md are written with `neural.py append <dest> "<text>"` (or --file). It reads and extends the file under the lock after the pull. Never use put --replace on them, because a stale copy can silently drop another writer's lines. A chat outside the old workspace uses plain git: pull --rebase, append at the end, commit, push, and on a conflict keep both sides.
