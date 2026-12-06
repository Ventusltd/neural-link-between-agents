#!/usr/bin/env python3
"""Apply the HWY EXPLORE lane drop-ins to a Drone View theme directory, idempotently (for HWY-LEAD).

    python3 apply_explore.py /tmp/vk/hwy/wt/tools/explore/theme

1. copies pilot_api.py, pilot-provenance.js/.css, pilot-pace.js, test_pilot_explore.py into the theme dir;
2. pilot.js: the idle pacing hook (PILOT.setPace, PILOT.flying, paced step, fps from unpaced frames only) = core-pace.diff;
3. inject.py: 'provenance' + 'pace' in PILOT_MODULE_ORDER right after 'graph'; sync_pilot writes the agent API
   (pilot/api/index.json, pilot/api/lookup.json, pilot/llms-pilot.txt, llms.txt block) via pilot_api.write;
4. pilot.html: literal tags (so the Explore Code build sees the edges): provenance css after the last module css,
   provenance + pace js right after pilot-graph.js.
Each step is skipped when already present; a step whose anchor is missing is reported, not guessed.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = ('pilot_api.py', 'pilot-provenance.js', 'pilot-provenance.css', 'pilot-pace.js', 'test_pilot_explore.py')

CORE_FPS_OLD = "    if (raw > 0) fps = fps * 0.95 + (1 / raw) * 0.05;\n"
CORE_FPS_NEW = ("    if (raw > 0 && !paceGap) fps = fps * 0.95 + (1 / raw) * 0.05;   // paced idle frames never lower the fps "
                "estimate (darkfx quality reads it)\n")
CORE_STEP_OLD = """  function step(now) {
    try { frame(now); } catch (e) { warnOnce('frame', e); }
    if (!D.hidden) requestAnimationFrame(step); else paused = true;
  }
"""
CORE_STEP_NEW = """  // ---- idle pacing hook (HWY EXPLORE lane, after Kuiper's frame loop): PILOT.setPace(fn, count) where fn(now) returns
  // the minimum ms between painted frames (0 = every frame); count(painted) is told what happened. No hook: unchanged.
  var paceFn = null, paceCount = null, paceGap = 0, lastPaint = -1e9;
  PILOT.setPace = function (fn, count) { paceFn = typeof fn === 'function' ? fn : null; paceCount = typeof count === 'function' ? count : null; paceGap = 0; };
  PILOT.flying = function () { return !!(flight || steerFn); };
  function step(now) {
    var g = 0;
    if (paceFn) { try { g = Math.max(0, Math.min(250, +paceFn(now) || 0)); } catch (e) { warnOnce('pace', e); g = 0; } }
    if (!g || now - lastPaint >= g - 2) {
      paceGap = g; lastPaint = now;
      try { frame(now); } catch (e) { warnOnce('frame', e); }
      if (paceCount) paceCount(true);
    } else if (paceCount) paceCount(false);
    if (!D.hidden) requestAnimationFrame(step); else paused = true;
  }
"""
INJ_API = '''
    # Grid Highway agent API (HWY EXPLORE lane, after Kuiper's kuiper_api.py): pilot/api/index.json + lookup.json,
    # pilot/llms-pilot.txt and a marked block in llms.txt. Ids/row numbers/templates only (photon rule).
    api = HERE / 'pilot_api.py'
    if api.is_file():
        import importlib.util
        spec = importlib.util.spec_from_file_location('pilot_api', api)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.write(site, os.environ.get('PILOT_API_BASE', ''))
'''


def patch(path, old, new, done_marker, log):
    s = path.read_text(encoding='utf-8')
    if done_marker in s:
        log.append(f'{path.name}: already has {done_marker!r}'); return
    if s.count(old) != 1:
        log.append(f'{path.name}: ANCHOR MISSING for {done_marker!r} (apply by hand)'); return
    path.write_text(s.replace(old, new, 1), encoding='utf-8'); log.append(f'{path.name}: patched {done_marker!r}')


def main(theme):
    theme = Path(theme); log = []
    for f in FILES:
        if (HERE / f).is_file():
            shutil.copyfile(HERE / f, theme / f); log.append(f'copied {f}')
    pj = theme / 'pilot.js'
    patch(pj, CORE_STEP_OLD, CORE_STEP_NEW, 'PILOT.setPace', log)
    patch(pj, CORE_FPS_OLD, CORE_FPS_NEW, '!paceGap) fps', log)
    inj = theme / 'inject.py'
    s = inj.read_text(encoding='utf-8')
    if "'provenance'" not in s:
        patch(inj, "'graph', ", "'graph', 'provenance', 'pace', ", "'provenance', 'pace'", log)
    else:
        log.append('inject.py: module order already has provenance')
    s = inj.read_text(encoding='utf-8')
    if 'pilot_api.py' not in s:
        if 'import os' not in s and '\nimport os\n' not in s:
            s = s.replace('\nimport re\n', '\nimport os\nimport re\n', 1)
        anchor = "    if not dst.exists() or dst.read_text(encoding='utf-8') != new:\n        dst.write_text(new, encoding='utf-8')\n"
        if s.count(anchor) >= 1:
            i = s.index(anchor) + len(anchor)
            s = s[:i] + INJ_API + s[i:]
            inj.write_text(s, encoding='utf-8'); log.append('inject.py: sync_pilot writes the agent API')
        else:
            log.append('inject.py: ANCHOR MISSING for sync_pilot API call (apply by hand)')
    ph = theme / 'pilot.html'
    s = ph.read_text(encoding='utf-8')
    if 'pilot-provenance.js' not in s:
        a = '<script src="pilot-graph.js"></script>'
        if a in s:
            s = s.replace(a, a + '\n<script src="pilot-provenance.js"></script>\n<script src="pilot-pace.js"></script>', 1)
            log.append('pilot.html: js tags after pilot-graph.js')
        else:
            log.append('pilot.html: ANCHOR MISSING pilot-graph.js tag')
    if 'pilot-provenance.css' not in s:
        a = '</head>'
        s = s.replace(a, '<link rel="stylesheet" href="pilot-provenance.css">' + a, 1); log.append('pilot.html: css tag')
    ph.write_text(s, encoding='utf-8')
    print('\n'.join(log))
    return 1 if any('MISSING' in x for x in log) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/vk/hwy/wt/tools/explore/theme'))
