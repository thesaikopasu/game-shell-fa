#!/usr/bin/env python3
"""Regenerate ALL mission fa.po files from their template.pot, applying:
  1. goal/skip/treasure/... -> fa.txt mappings        (PATH_MAP)
  2. a central NAME table: Persian *display* names, but LATIN
     (transliterated) on-disk names, e.g. Castle -> ghale  (NAME_TABLE)
  3. the Persian message translations                    (fa_text.TEXT_TABLE)
  4. KEEP_AS_IS strings (data files / byte-sensitive values)

Writes clean files (no duplicate msgstr).  Idempotent.  Correct round-trip
of .po escapes (multi-line msgids keep their single \n, never \\n).
"""
import os, sys, io, re, glob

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
 # ---- world paths ----
 "$GSH_HOME/Castle/Cellar":
   "$GSH_HOME/ghale/zirzamin",
 "$GSH_HOME/Castle/Great_hall":
   "$GSH_HOME/ghale/salon_bozorg",
 "$GSH_HOME/Castle/Main_building/Library":
   "$GSH_HOME/ghale/sakhteman_asli/ketabkhane",
 "$GSH_HOME/Castle/Main_building/Library/Merlin_s_office":
   "$GSH_HOME/ghale/sakhteman_asli/ketabkhane/daftar_merlin",
 "$GSH_HOME/Castle/Main_building/Library/Merlin_s_office/Drawer":
   "$GSH_HOME/ghale/sakhteman_asli/ketabkhane/daftar_merlin/kesho",
 "$GSH_HOME/Castle/Main_building/Throne_room":
   "$GSH_HOME/ghale/sakhteman_asli/otagh_taj",
 "$GSH_HOME/Castle/Main_building/Throne_room/Kings_quarter":
   "$GSH_HOME/ghale/sakhteman_asli/otagh_taj/hoze_padeshah",
 "$GSH_HOME/Castle/Main_tower/First_floor":
   "$GSH_HOME/ghale/borj_asli/tabaghe_aval",
 "$GSH_HOME/Castle/Main_tower/First_floor/Second_floor/Top_of_the_tower":
   "$GSH_HOME/ghale/borj_asli/tabaghe_aval/tabaghe_dovom/nokte_baladast",
 "$GSH_HOME/Castle/Observatory":
   "$GSH_HOME/ghale/rasadkhane",
 "$GSH_HOME/Forest":
   "$GSH_HOME/jangal",
 "$GSH_HOME/Forest/Hut/Chest":
   "$GSH_HOME/jangal/hat/sandoogh",
 "$GSH_HOME/Garden":
   "$GSH_HOME/bagh",
 "$GSH_HOME/Garden/Flower_garden":
   "$GSH_HOME/bagh/bagh_gol",
 "$GSH_HOME/Garden/Maze":
   "$GSH_HOME/bagh/hezartoo",
 "$GSH_HOME/Garden/Shed":
   "$GSH_HOME/bagh/garaj",
 "$GSH_HOME/Mountain/Cave":
   "$GSH_HOME/kuhistan/ghar",
 "$GSH_HOME/Stall":
   "$GSH_HOME/dake",

 # ---- short file / directory names ----
 "Book_of_potions": "ketab_pushoon",
 "Chest": "sandoogh",
 "chest": "sandoogh",
 "Drawer": "kesho",
 "GolD_CoiN": "SekKe_TaLa",          # mixed case kept: mission tests case sensitivity
 "Greek_Latin_and_other_modern_languages": "zaban_kehan_va_emrooze",
 "How_to_cheat_for_exams": "chetor_dar_emtehan_boro",
 "Hut": "hat",
 "hut": "hat",
 "Lair_of_the_spider_queen": "lane_malake_ankaboot",
 "Mathematics_101": "riazi_101",
 "Merlin_s_chest": "sandoogh_merlin",
 "PAID": "pardakht_shode",
 "Safe": "gavsoghli",
 "baby_bat": "bache_khofash",
 "barrel_of_apples": "sabad_sib",
 "bat": "khofash",
 "boring_object": "shey_birang",
 "bottle": "botri",
 "bucket": "satl",
 "candle": "sham",
 "cauldron": "dig",
 "charmiglio": "shamshir_jadooee",
 "coal": "zoghal",
 "coin": "sekke",
 "copper_coin": "sekke_mes",
 "crown": "taj",
 "decorative_shield": "neshan_tazeeni",
 "diamond": "almas",
 "flarigo": "jangal_jadooee",
 "flowers": "gol",
 "gold_coin": "sekke_talaee",
 "grimoire": "dastoor_joda",
 "ink_and_scroll": "johar_va_poustak",
 "inventory.txt": "daftar_mohavvat.txt",
 "journal": "rooznam",
 "medal": "medal",
 "mischievous_imp": "jen_palid",
 "nice_fairy": "fari_khoshbakht",
 "nice_rock": "takhte_sang",
 "note": "yaddasht",
 "page": "safhe",
 "painting": "naghashi",
 "ruby": "yaghoot",
 "s_c_r_o_l_l": "poustak",
 "secret_message": "payam_makhfi",
 "secret_note": "yaddasht_makhfi",
 "secret_recipe": "dastoor_makhfi",
 "silver_coin": "sekke_noghre",
 "snowflake": "tufeye_yakh",
 "spell": "jadoo",
 "spider": "ankaboot",
 "spider_queen": "malake_ankaboot",
 "stag_head": "sar_eyol",
 "standard": "estandard",
 "star_chart": "naghshe_setare",
 "stone": "sang",
 "suit_of_armour": "zereh",
 "table_of_contents": "fehrest",
 "tapestry": "divari",
 "wheelbarrow": "gari_baghi",

 # intentionally NOT translated (must stay as-is on disk):
 #   firstnames.en / lastnames.en / objects.en -> data files shipped only as .en/.fr/.it
 #   qwerty        -> admin password the player has to type
 #   THESECRETKEYISONSTDERR -> char-by-char interleaving trick (byte length matters)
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
