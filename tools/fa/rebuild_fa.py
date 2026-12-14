#!/usr/bin/env python3
"""Regenerate ALL mission fa.po files from their template.pot, applying:
  1. goal/skip/treasure/... -> fa.txt mappings        (PATH_MAP)
  2. a central NAME table: on-disk names stay in English (Castle, Forest,
     Hut/Chest, ...); Persian appears in the fa.txt prose only (NAME_TABLE)
  3. the Persian message translations                    (fa_text.TEXT_TABLE)
  4. KEEP_AS_IS strings (data files / byte-sensitive values)

Writes clean files (no duplicate msgstr).  Idempotent.  Correct round-trip
of .po escapes (multi-line msgids keep their single \n, never \\n).
"""
import os, sys, io, re, glob

# fa_text.py lives next to this script (tools/fa/) since the repo cleanup;
# make the import work no matter where the script is invoked from.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fa_text

root = sys.argv[1] if len(sys.argv) > 1 else '.'

# --- mappings that must always be set (path to fa.txt) ---
PATH_MAP = {
    '$MISSION_DIR/goal/en.txt':      '$MISSION_DIR/goal/fa.txt',
    '$MISSION_DIR/skip/en.txt':      '$MISSION_DIR/skip/fa.txt',
    '$MISSION_DIR/treasure-msg/en.txt': '$MISSION_DIR/treasure-msg/fa.txt',
    '$MISSION_DIR/secret_recipe/en.txt': '$MISSION_DIR/secret_recipe/fa.txt',
    '$MISSION_DIR/msg/en.txt':        '$MISSION_DIR/msg/fa.txt',
    '$MISSION_DIR/book_of_potions/en.txt': '$MISSION_DIR/book_of_potions/fa.txt',
    '$MISSION_DIR/torn_page5/en.txt': '$MISSION_DIR/torn_page5/fa.txt',
    '$MISSION_DIR/torn_page6/en.txt': '$MISSION_DIR/torn_page6/fa.txt',
    # the alias-journal explanation file: en.sh -> fa.sh (fa.sh is created)
    '$MISSION_DIR/gshrc/en.sh':      '$MISSION_DIR/gshrc/fa.sh',
}

# --- central NAME table: msgid (english on-disk name) -> latin on-disk name ---
# The Persian names live in the fa.txt prose; the real directories/files are
# latin transliterations of those Persian words so they can be typed on a
# latin keyboard.
NAME_TABLE = {
    # On-disk names are the original English names (Castle, Forest,
    # Hut/Chest, ...).  The Persian words appear only in the fa.txt
    # prose.  (A Latin-transliterated variant, ghale/borj_asli/...,
    # was considered and dropped at the maintainer's request.)
    '$GSH_HOME/Castle/Cellar': '$GSH_HOME/Castle/Cellar',
    '$GSH_HOME/Castle/Great_hall': '$GSH_HOME/Castle/Great_hall',
    '$GSH_HOME/Castle/Main_building/Library': '$GSH_HOME/Castle/Main_building/Library',
    '$GSH_HOME/Castle/Main_building/Library/Merlin_s_office': '$GSH_HOME/Castle/Main_building/Library/Merlin_s_office',
    '$GSH_HOME/Castle/Main_building/Library/Merlin_s_office/Drawer': '$GSH_HOME/Castle/Main_building/Library/Merlin_s_office/Drawer',
    '$GSH_HOME/Castle/Main_building/Throne_room': '$GSH_HOME/Castle/Main_building/Throne_room',
    '$GSH_HOME/Castle/Main_building/Throne_room/Kings_quarter': '$GSH_HOME/Castle/Main_building/Throne_room/Kings_quarter',
    '$GSH_HOME/Castle/Main_tower/First_floor': '$GSH_HOME/Castle/Main_tower/First_floor',
    '$GSH_HOME/Castle/Main_tower/First_floor/Second_floor/Top_of_the_tower': '$GSH_HOME/Castle/Main_tower/First_floor/Second_floor/Top_of_the_tower',
    '$GSH_HOME/Castle/Observatory': '$GSH_HOME/Castle/Observatory',
    '$GSH_HOME/Forest': '$GSH_HOME/Forest',
    '$GSH_HOME/Forest/Hut/Chest': '$GSH_HOME/Forest/Hut/Chest',
    '$GSH_HOME/Garden': '$GSH_HOME/Garden',
    '$GSH_HOME/Garden/Flower_garden': '$GSH_HOME/Garden/Flower_garden',
    '$GSH_HOME/Garden/Maze': '$GSH_HOME/Garden/Maze',
    '$GSH_HOME/Garden/Shed': '$GSH_HOME/Garden/Shed',
    '$GSH_HOME/Mountain/Cave': '$GSH_HOME/Mountain/Cave',
    '$GSH_HOME/Stall': '$GSH_HOME/Stall',
    'Book_of_potions': 'Book_of_potions',
    'Chest': 'Chest',
    'chest': 'chest',
    'Drawer': 'Drawer',
    'GolD_CoiN': 'GolD_CoiN',
    'Greek_Latin_and_other_modern_languages': 'Greek_Latin_and_other_modern_languages',
    'How_to_cheat_for_exams': 'How_to_cheat_for_exams',
    'Hut': 'Hut',
    'hut': 'hut',
    'Lair_of_the_spider_queen': 'Lair_of_the_spider_queen',
    'Mathematics_101': 'Mathematics_101',
    'Merlin_s_chest': 'Merlin_s_chest',
    'PAID': 'PAID',
    'Safe': 'Safe',
    'baby_bat': 'baby_bat',
    'barrel_of_apples': 'barrel_of_apples',
    'bat': 'bat',
    'boring_object': 'boring_object',
    'bottle': 'bottle',
    'bucket': 'bucket',
    'candle': 'candle',
    'cauldron': 'cauldron',
    'charmiglio': 'charmiglio',
    'coal': 'coal',
    'coin': 'coin',
    'copper_coin': 'copper_coin',
    'crown': 'crown',
    'decorative_shield': 'decorative_shield',
    'diamond': 'diamond',
    'flarigo': 'flarigo',
    'flowers': 'flowers',
    'gold_coin': 'gold_coin',
    'grimoire': 'grimoire',
    'ink_and_scroll': 'ink_and_scroll',
    'inventory.txt': 'inventory.txt',
    'journal': 'journal',
    'medal': 'medal',
    'mischievous_imp': 'mischievous_imp',
    'nice_fairy': 'nice_fairy',
    'nice_rock': 'nice_rock',
    'note': 'note',
    'page': 'page',
    'painting': 'painting',
    'ruby': 'ruby',
    's_c_r_o_l_l': 's_c_r_o_l_l',
    'secret_message': 'secret_message',
    'secret_note': 'secret_note',
    'secret_recipe': 'secret_recipe',
    'silver_coin': 'silver_coin',
    'snowflake': 'snowflake',
    'spell': 'spell',
    'spider': 'spider',
    'spider_queen': 'spider_queen',
    'stag_head': 'stag_head',
    'standard': 'standard',
    'star_chart': 'star_chart',
    'stone': 'stone',
    'suit_of_armour': 'suit_of_armour',
    'table_of_contents': 'table_of_contents',
    'tapestry': 'tapestry',
    'wheelbarrow': 'wheelbarrow',
}

TEXT_TABLE = fa_text.TEXT_TABLE
KEEP_AS_IS = fa_text.KEEP_AS_IS

HEADER = ('msgid   ""\n'
          'msgstr  "Content-Type: text/plain; charset=UTF-8\\n"\n'
          '        "Content-Transfer-Encoding: 8bit\\n"\n')

# --- proper .po escape handling ------------------------------------------
def unescape(s):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            n = s[i+1]
            out.append({'n': '\n', 't': '\t', 'r': '\r',
                        '"': '"', '\\': '\\'}.get(n, '\\' + n))
            i += 2
        else:
            out.append(c); i += 1
    return ''.join(out)

def escape(s):
    s = s.replace('\\', '\\\\')
    s = s.replace('"', '\\"')
    s = s.replace('\n', '\\n')
    s = s.replace('\t', '\\t')
    return s

def parse_entries(text):
    lines = text.splitlines()
    entries = []
    cur_cf = []
    cur = None
    for raw in lines:
        line = raw.rstrip()
        if line.startswith('#,'):
            cur_cf.append(line); continue
        if line.startswith('msgid') and not line.startswith('msgid_plural'):
            if cur is not None and cur.get('msgid') is not None:
                entries.append(cur); cur = None; cur_cf = []
            cur = {'cf': cur_cf, 'msgid': '', 'plural': False}
            cur_cf = []
            cur['msgid'] = unescape(_q(line[len('msgid'):].strip()))
            continue
        if line.startswith('msgid_plural'):
            if cur is not None:
                cur['msgid_plural'] = unescape(_q(line[len('msgid_plural'):].strip()))
                cur['plural'] = True
            continue
        if line.startswith('msgstr'):
            if cur is not None:
                entries.append(cur); cur = None; cur_cf = []
            continue
        if line and line[0] in ' \t' and cur is not None:
            c = unescape(_q(line.strip()))
            if cur['plural']:
                cur['msgid_plural'] = (cur.get('msgid_plural') or '') + c
            else:
                cur['msgid'] = (cur.get('msgid') or '') + c
            continue
    if cur is not None and cur.get('msgid') is not None:
        entries.append(cur)
    return entries

def _q(s):
    s = s.strip()
    if s.startswith('"') and s.endswith('"') and len(s) >= 2:
        s = s[1:-1]
    return s

def q(s):
    return '"%s"' % escape(s)

def msgstr_value(mid):
    if mid in PATH_MAP:
        return q(PATH_MAP[mid]), True
    if mid in NAME_TABLE:
        return q(NAME_TABLE[mid]), True
    if mid in TEXT_TABLE:
        return q(TEXT_TABLE[mid]), True
    if mid in KEEP_AS_IS:
        return q(mid), True          # keep byte-identical
    return '""', False

def build_mission_fa_po(tpl_path, fa_path):
    entries = parse_entries(read(tpl_path))
    out = [HEADER]
    count = 0
    empty = []
    for e in entries:
        if e.get('msgid') == '':
            continue
        if e.get('cf'):
            out.extend(e['cf'])
        mid = e['msgid']
        out.append('msgid   %s' % q(mid))
        if e.get('plural'):
            out.append('msgid_plural    %s' % q(e['msgid_plural']))
            out.append('msgstr[0]       ""')
            out.append('msgstr[1]       ""')
        else:
            v, done = msgstr_value(mid)
            out.append('msgstr  %s' % v)
            if done:
                count += 1
            else:
                empty.append(mid)
        out.append('')
    with io.open(fa_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out).rstrip() + '\n')
    return count, empty

def read(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()

def main():
    total = 0
    nfiles = 0
    all_empty = []
    for tpl in glob.glob(os.path.join(root,'missions','**','i18n','template.pot'),
                         recursive=True):
        fa = os.path.join(os.path.dirname(tpl), 'fa.po')
        c, empty = build_mission_fa_po(tpl, fa)
        total += c
        nfiles += 1
        for m in empty:
            all_empty.append((m, os.path.basename(os.path.dirname(os.path.dirname(tpl)))))
    print("missions: %d files, %d msgstr set" % (nfiles, total))
    print("empty msgstr remaining: %d" % len(all_empty))
    for m, where in all_empty:
        print("  EMPTY [%s]: %s" % (where, repr(m)))

if __name__ == '__main__':
    main()
