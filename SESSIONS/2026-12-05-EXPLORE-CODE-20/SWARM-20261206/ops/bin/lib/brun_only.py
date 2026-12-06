"""brun_only: run only the tests named in the file $BRUN_ONLY, one node id per line.

Loaded by `brun.sh --failed <ID>`, which fills that file from the FAILED and ERROR lines of <ID>'s last red log.
Any other test of the command is left out. A node id is matched whole, or by its last part (file::test[param]) when
the command is run from another folder."""
import os


def pytest_collection_modifyitems(config, items):
    path = os.environ.get('BRUN_ONLY')
    if not path:
        return
    try:
        with open(path, encoding='utf-8') as f:
            want = [line.strip() for line in f if line.strip()]
    except OSError:
        return
    exact = set(want)
    tails = {w.rsplit('/', 1)[-1] for w in want}
    keep, drop = [], []
    for item in items:
        hit = item.nodeid in exact or item.nodeid.rsplit('/', 1)[-1] in tails
        (keep if hit else drop).append(item)
    if drop:
        config.hook.pytest_deselected(items=drop)
    items[:] = keep
    reporter = config.pluginmanager.get_plugin('terminalreporter')
    if reporter:
        reporter.write_line('brun --failed: %d of the %d tests that failed last time are in this command; %d other tests left out'
                            % (len(keep), len(want), len(drop)))
