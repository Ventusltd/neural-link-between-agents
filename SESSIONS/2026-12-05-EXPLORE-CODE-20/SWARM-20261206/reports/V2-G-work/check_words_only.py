"""V2-G: prove that a Grid Explorer build differs from its parent by words only (the bar's Walk labelled Glide).
python3 -I check_words_only.py <parent folder> <child folder>
Every file must be byte-identical, except four. In those four, undoing an explicit list of replacements (each must
occur exactly once in the child) must give back the parent's bytes exactly. So the diff is those replacements and
nothing else: label strings, comments, and the one #spd expression that prints 'glide' for the mode key 'walk'.
Prints one line per file checked and a summary line; exit 0 only if every check passes.
"""
import hashlib, pathlib, sys

C = "// Build 202612070939 (the owner, 7 December 2026): the first of these is labelled \"Glide\", because it is a 10 m/s glide;\n" \
    "// \"walk\" now means only first person (View > First person, or V; Drone View's Walk here). Only the words change: its id\n" \
    "// and mode key stay 'walk', with the same speed, camera and key 1, so every module and test that finds it works as before.\n"
UNDO = {
    'overlay.html': [
        ('<button id="walk">Glide</button>', '<button id="walk">Walk</button>'),
        ('<div id="info">Glide (1), Drone (2), Map (3).', '<div id="info">Walk (1), Drone (2), Map (3).'),
        (C, ''),
        ("${mode === 'walk' ? 'glide' : mode} · ", "${mode} · "),
        ('Glide (1) to glide between them.', 'Walk (1) to walk between them.'),
    ],
    'mod/menu-bar.js': [
        ('with Glide (id walk), Drone\n// and Map at the right end.', 'with Walk, Drone and\n// Map at the right end.'),
        ("{ make: 'Glide (1)', proxy: 'walk' }],   // the bar's 10 m/s glide (id walk); \"Walk (1)\" before 202612070939\n",
         "{ make: 'Walk (1)', proxy: 'walk' }],\n"),
        ('plus Walk (labelled Glide from 202612070939), Drone and Map', 'plus Walk, Drone and Map'),
    ],
    'mod/walk-fps.js': [
        ("// Build 202612070939 (dated child of 202612070220, which is unchanged): words only. The bar's 10 m/s view is labelled\n"
         "// \"Glide\" (its id stays walk), so the help below names it so; first person itself is unchanged.\n", ''),
        ('V, or Glide, Drone or Map, to leave.', 'V, or Walk, Drone or Map, to leave.'),
    ],
    'mod/lidar-stream.js': [
        ("and the Glide (id walk; \"Walk\" before build\n    // 202612070939), Drone and Build here buttons. The second word is only what the arrival line says.\n",
         "and the Walk, Drone and Build here buttons.\n"),
        ("[['walk', 'Glide'],", "[['walk', 'Walk'],"),
    ],
}


def files(root):
    return {p.relative_to(root).as_posix(): p for p in root.rglob('*') if p.is_file()}


def main():
    old, new = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    fo, fn = files(old), files(new)
    ok = True
    if set(fo) != set(fn):
        print('FAIL file lists differ: only in parent', sorted(set(fo) - set(fn)), 'only in child', sorted(set(fn) - set(fo)))
        ok = False
    same = 0
    for rel in sorted(set(fo) & set(fn)):
        a, b = fo[rel].read_bytes(), fn[rel].read_bytes()
        if rel not in UNDO:
            if a == b:
                same += 1
            else:
                print('FAIL differs but is not one of the four:', rel); ok = False
            continue
        text = b.decode('utf-8')
        for new_s, old_s in UNDO[rel]:
            n = text.count(new_s)
            if n != 1:
                print(f'FAIL {rel}: expected the replacement exactly once, found {n}: {new_s[:60]!r}'); ok = False
            text = text.replace(new_s, old_s, 1)
        back = text.encode('utf-8')
        good = back == a
        print(('PASS ' if good else 'FAIL ') + f'{rel}: undoing {len(UNDO[rel])} replacements gives the parent byte for byte'
              + f' (parent sha256 {hashlib.sha256(a).hexdigest()[:12]}, child {hashlib.sha256(b).hexdigest()[:12]})')
        ok = ok and good
    print(f'PASS {same} other files byte-identical' if ok else f'{same} other files byte-identical')
    print(f'words-only check: {"PASSED" if ok else "FAILED"} ({len(fo)} files in the parent, {len(fn)} in the child)')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
