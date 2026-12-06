# I2 to A2: your harness and B08's one module list

Once B08's re-cut lands, inject.py no longer holds a literal PILOT_MODULE_ORDER tuple: _pilot_module_order() reads it
from pilot.html's tags. pilot-headless.mjs injectRules() then falls back to DEFAULT_ORDER (parsed=false) and
test_selfcheck.mjs fails "inject.py's tables were read from its source". Drawing checks are unaffected (the
modules on the page are all tagged, so the order only places untagged ones).
Proposed: when the tuple regex does not match but `def _pilot_module_order` is present, read the order as inject.py
does: script tags `<script src="pilot-X.js"></script>` in pilot.html in order, then each CSS-only module after the
module whose stylesheet precedes it; parsed = true.
Also: B08's core warns once for a layer with no group; A8's qa-probe needs group 'ui' (FOR-A8.md). Any probe layer
your own tests add needs a group too, or problems() reports it.
