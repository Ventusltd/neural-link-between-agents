#!/usr/bin/env python3
"""classify.py <theme folder>: read every test file for what makes it sensitive to a busy machine. Read-only, no browser.

Counted per file:
  sleeps      fixed waits used to let the page settle: wait_for_timeout(ms), time.sleep(s), setTimeout in evaluated code
  short       the fixed waits of 500 ms or less (an assertion right after one fails when the machine is slow)
  cond        condition waits (wait_for_function, wait_for_selector, expect ... timeout=): these stretch under load
  tight       condition waits with a timeout of 5 s or less
  clock       reads of a clock in the test or the page (time.time, perf_counter, performance.now, Date.now) and words
              that mark a duration, frame or speed assertion (fps, frame time, ms budget, duration, elapsed, within N s)
Class:
  T  asserts on time: an assert that compares a measured time (ms, fps, a duration, a clock difference), or the perf suite
  S  no clock, but leans on fixed sleeps (5 or more, or any of 500 ms or less) or on tight condition waits
  C  condition waits only, with room (over 5 s): the candidate list for running two at once
  N  starts no browser
"""
import glob
import os
import re
import sys

theme = sys.argv[1]
rows = []
for path in sorted(glob.glob(os.path.join(theme, 'test_*.py')) + glob.glob(os.path.join(theme, '_v2rules.py'))):
    s = open(path, encoding='utf-8', errors='replace').read()
    name = os.path.basename(path)
    tests = len(re.findall(r'(?m)^\s*def test_\w+', s))
    browser = bool(re.search(r'\.launch\(|sync_playwright\(\)', s))
    sleeps = [float(x) for x in re.findall(r'wait_for_timeout\(\s*([0-9.]+)', s)]
    sleeps += [float(x) * 1000 for x in re.findall(r'time\.sleep\(\s*([0-9.]+)', s)]
    js_sleeps = [float(x) for x in re.findall(r'setTimeout\([^;]{0,80}?,\s*([0-9]+)\s*\)', s)]
    cond = re.findall(r'(wait_for_function|wait_for_selector|wait_for_load_state|wait_for_url|expect\()', s)
    touts = [float(x) for x in re.findall(r'timeout\s*=\s*([0-9_]+)', s.replace('_', ''))]
    tight = [t for t in touts if t <= 5000]
    clock = len(re.findall(r'time\.time\(\)|perf_counter\(\)|time\.monotonic\(\)|performance\.now\(\)|Date\.now\(\)', s))
    words = len(re.findall(r'(?i)\bfps\b|frame ?time|frames? per|ms budget|\belapsed\b|\bduration\b|took (?:too )?long|within \d+ ?(?:s|ms|seconds)\b|\blatency\b|\bjank\b|long ?task', s))
    # an assert whose line or the two lines before it carries a clock or duration word
    lines = s.split('\n')
    timed_asserts = 0
    for i, l in enumerate(lines):
        # an assert that compares a measured time: a time-like name and a comparison on the same line
        if re.match(r'\s*assert\b', l) and re.search(r'[<>]=?', l) and not re.search(r'ms\.group|maximum-scale', l):
            if re.search(r"(?i)\bms\b|_ms\b|\['ms'\]|ms\[|durationMs|\belapsed\b|\bfps\b|\bdt\b|\btook\b|perf_counter|time\.time|performance\.now|\bsecs?\b|_seconds\b|\bwall\b", l):
                timed_asserts += 1
    if not browser:
        cls = 'N'
    elif 'perf' in name or timed_asserts >= 1:
        cls = 'T'
    elif len(sleeps) >= 5 or any(x <= 500 for x in sleeps) or tight:
        cls = 'S'
    else:
        cls = 'C'
    rows.append((name, tests, cls, len(sleeps), sum(1 for x in sleeps if x <= 500), int(min(sleeps)) if sleeps else '-',
                 len(js_sleeps), len(cond), len(tight), int(min(touts)) if touts else '-', clock, words, timed_asserts))
print('file\ttests\tclass\tsleeps\tshort(<=500ms)\tmin_sleep_ms\tjs_setTimeout\tcond_waits\ttight(<=5s)\tmin_timeout_ms\tclock_reads\tduration_words\ttimed_asserts')
for r in rows:
    print('\t'.join(str(x) for x in r))
from collections import Counter
c = Counter(r[2] for r in rows)
print('# classes: ' + ', '.join('%s %d' % (k, c[k]) for k in 'TSCN'), file=sys.stderr)
