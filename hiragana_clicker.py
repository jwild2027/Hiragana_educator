# hiragana_seven_modes_fontsafe_chartbig.py


import sys, os, random, math, time
import pygame
import pygame.freetype

# Font loader (guarantees kana glyphs)
import pygame.freetype as F

def load_japanese_font(point_size: int):
    """Return a freetype.Font that definitely supports kana."""
    file_candidates = [
        "NotoSansJP-Regular.ttf",          
        "NotoSansCJKjp-Regular.otf",
        r"C:\Windows\Fonts\meiryo.ttc",
        r"C:\Windows\Fonts\YuGothR.ttc",
        r"C:\Windows\Fonts\msgothic.ttc",
    ]
    for path in file_candidates:
        if os.path.exists(path):
            try:
                f = F.Font(path, point_size)
                if f.get_metrics("あ")[0] is not None:
                    print("Using JP font file:", path)
                    return f
            except Exception as e:
                print("Could not load", path, "->", e)

    name_candidates = ["Noto Sans JP", "Meiryo", "Yu Gothic", "MS Gothic"]
    for name in name_candidates:
        try:
            f = F.SysFont(name, point_size)
            if f.get_metrics("あ")[0] is not None:
                print("Using JP SysFont:", name)
                return f
        except Exception as e:
            print("Could not SysFont", name, "->", e)

    print("WARNING: No JP font found. Bundle NotoSansJP-Regular.ttf in app folder.")
    return F.SysFont(None, point_size)  

# Color palette (cool, muted)
COL = {
    "bg":        (131, 73, 108),
    "band1":     (14, 22, 36),
    "band2":     (12, 20, 34),
    "card":      (32, 46, 68),
    "border":    (104, 138, 172),
    "text":      (235, 240, 248),
    "muted":     (190, 200, 214),
    "muted2":    (165, 178, 196),
    "bar_bg":    (40, 56, 80),
    "good":      (96, 196, 160),   
    "warn":      (196, 132, 120), 
}

# Kana sets

HIRAGANA = [
    ("あ","a"), ("い","i"), ("う","u"), ("え","e"), ("お","o"),
    ("か","ka"),("き","ki"),("く","ku"),("け","ke"),("こ","ko"),
    ("さ","sa"),("し","shi"),("す","su"),("せ","se"),("そ","so"),
    ("た","ta"),("ち","chi"),("つ","tsu"),("て","te"),("と","to"),
    ("な","na"),("に","ni"),("ぬ","nu"),("ね","ne"),("の","no"),
    ("は","ha"),("ひ","hi"),("ふ","fu"),("へ","he"),("ほ","ho"),
    ("ま","ma"),("み","mi"),("む","mu"),("め","me"),("も","mo"),
    ("や","ya"),("ゆ","yu"),("よ","yo"),
    ("ら","ra"),("り","ri"),("る","ru"),("れ","re"),("ろ","ro"),
    ("わ","wa"),("を","wo"),("ん","n")
]

DAKUTEN = [
    ("が","ga"),("ぎ","gi"),("ぐ","gu"),("げ","ge"),("ご","go"),
    ("ざ","za"),("じ","ji"),("ず","zu"),("ぜ","ze"),("ぞ","zo"),
    ("だ","da"),("ぢ","di"),("づ","du"),("で","de"),("ど","do"),
    ("ば","ba"),("び","bi"),("ぶ","bu"),("べ","be"),("ぼ","bo"),
    ("ぱ","pa"),("ぴ","pi"),("ぷ","pu"),("ぺ","pe"),("ぽ","po"),
]

YOON = [
    ("きゃ","kya"),("きゅ","kyu"),("きょ","kyo"),
    ("しゃ","sha"),("しゅ","shu"),("しょ","sho"),
    ("ちゃ","cha"),("ちゅ","chu"),("ちょ","cho"),
    ("にゃ","nya"),("にゅ","nyu"),("にょ","nyo"),
    ("ひゃ","hya"),("ひゅ","hyu"),("ひょ","hyo"),
    ("みゃ","mya"),("みゅ","myu"),("みょ","myo"),
    ("りゃ","rya"),("りゅ","ryu"),("りょ","ryo"),
    ("ぎゃ","gya"),("ぎゅ","gyu"),("ぎょ","gyo"),
    ("じゃ","ja"), ("じゅ","ju"), ("じょ","jo"),
    ("びゃ","bya"),("びゅ","byu"),("びょ","byo"),
    ("ぴゃ","pya"),("ぴゅ","pyu"),("ぴょ","pyo"),
]

ROMAJI_TO_KANA = {r:k for (k,r) in (HIRAGANA + DAKUTEN + YOON)}
ALL_KANA = [k for (k,_) in (HIRAGANA + DAKUTEN + YOON)]

WORD_ITEMS = [
    {"en":"what",        "romaji":"nani"},
    {"en":"cat",         "romaji":"neko"},
    {"en":"dog",         "romaji":"inu"},
    {"en":"umbrella",    "romaji":"kasa"},
    {"en":"sky",         "romaji":"sora"},
    {"en":"mountain",    "romaji":"yama"},
    {"en":"sea",         "romaji":"umi"},
    {"en":"sushi",       "romaji":"sushi"},
    {"en":"ear",         "romaji":"mimi"},
    {"en":"dream",       "romaji":"yume"},
    {"en":"flower",      "romaji":"hana"},
    {"en":"feather",     "romaji":"hane"},
    {"en":"forest",      "romaji":"mori"},
    {"en":"tree",        "romaji":"ki"},
    {"en":"cloud",       "romaji":"kumo"},
    {"en":"river",       "romaji":"kawa"},
    {"en":"house",       "romaji":"ie"},
    {"en":"morning",     "romaji":"asa"},
    {"en":"night",       "romaji":"yoru"},
    {"en":"free time",   "romaji":"hima"},
    {"en":"bird",        "romaji":"tori"},
    {"en":"red",         "romaji":"aka"},
    {"en":"blue",        "romaji":"ao"},
    {"en":"white",       "romaji":"shiro"},
    {"en":"black",       "romaji":"kuro"},
    {"en":"foot/leg",    "romaji":"ashi"},
    {"en":"hand",        "romaji":"te"},
    {"en":"eye",         "romaji":"me"},
    {"en":"mouth",       "romaji":"kuchi"},
    {"en":"snow",        "romaji":"yuki"},
]

SENTENCE_ITEMS = [
    {"en":"The sky is blue",        "romaji":"sora wa aoi"},
    {"en":"The sea is blue",        "romaji":"umi wa aoi"},
    {"en":"The mountain is tall",   "romaji":"yama wa takai"},
    {"en":"I like sushi (simple)",  "romaji":"watashi sushi suki"},
]

BASE_W, BASE_H   = 1060, 720
CHART_W, CHART_H = 1440, 900   
SCREEN_W, SCREEN_H = BASE_W, BASE_H

GRID_COLS, GRID_ROWS = 4, 3
ROUND_TIME = 12.0
TIME_BONUS_HIT = 1.0
TIME_PENALTY_MISS = 1.0
SCORE_PER_HIT = 10
SCORE_STREAK_BONUS = 3
SHAKE_MISS_PIXELS = 10
SHAKE_DURATION = 0.25
DIFFICULTY_STEP = 5
MIN_ROUND_TIME = 6.0

# Mode 2
MODE2_CHOICES = 4

# Mode 4 (Builder)
WORD_POOL_SIZE = 10
SENT_POOL_SIZE = 25

# Mode 5
PAIR_PAIRS = 8
PAIR_FLIP_BACK = 0.75

# Mode 6
YODAK_COLS, YODAK_ROWS = 3, 3
YODAK_ROUND_TIME = 14.0
YODAK_POOL = DAKUTEN + YOON

# Mode 7
FAMILIES = {
    "ka": [("か","ka"),("き","ki"),("く","ku"),("け","ke"),("こ","ko")],
    "sa": [("さ","sa"),("し","shi"),("す","su"),("せ","se"),("そ","so")],
    "ta": [("た","ta"),("ち","chi"),("つ","tsu"),("て","te"),("と","to")],
    "na": [("な","na"),("に","ni"),("ぬ","nu"),("ね","ne"),("の","no")],
    "ha": [("は","ha"),("ひ","hi"),("ふ","fu"),("へ","he"),("ほ","ho")],
    "ma": [("ま","ma"),("み","mi"),("む","mu"),("め","me"),("も","mo")],
    "ra": [("ら","ra"),("り","ri"),("る","ru"),("れ","re"),("ろ","ro")],
}

# Helpers
class WeightPicker:
    def __init__(self, n): self.w = [1.0]*n
    def bump(self, idx, good):
        self.w[idx] = max(0.5, self.w[idx]*0.94) if good else min(5.0, self.w[idx]*1.22)
    def pick(self):
        s = 0.0; total = sum(self.w); r = random.random()*total
        for i, wt in enumerate(self.w):
            s += wt
            if r <= s: return i
        return len(self.w)-1

def grid_layout(area_rect, cols, rows, gap=12, aspect=1.2):
    ax, ay, aw, ah = area_rect
    cell_w = (aw - gap*(cols-1)) / cols
    cell_h = (ah - gap*(rows-1)) / rows
    target_h = min(cell_h, cell_w*aspect)
    target_w = target_h / aspect
    total_w = cols*target_w + (cols-1)*gap
    total_h = rows*target_h + (rows-1)*gap
    ox = ax + (aw-total_w)/2
    oy = ay + (ah-total_h)/2
    rects = []
    for r in range(rows):
        for c in range(cols):
            x = ox + c*(target_w+gap)
            y = oy + r*(target_h+gap)
            rects.append(pygame.Rect(int(x), int(y), int(target_w), int(target_h)))
    return rects

def render_center(font, surf, text, color, center_xy, *, size=0):
    tr = font.get_rect(text, size=size); tr.center = center_xy
    font.render_to(surf, (tr.x, tr.y), text, color, size=size)

def render_midtop(font, surf, text, color, midtop_xy, *, size=0):
    tr = font.get_rect(text, size=size); tr.midtop = midtop_xy
    font.render_to(surf, (tr.x, tr.y), text, color, size=size)

def split_romaji_to_units(s: str, keep_spaces=False):
    s2 = s if keep_spaces else s.replace(" ", "")
    units = []; i = 0
    romas = sorted(ROMAJI_TO_KANA.keys(), key=len, reverse=True)
    while i < len(s2):
        matched = None
        for u in romas:
            if s2.startswith(u, i):
                matched = u; break
        if matched is None:
            matched = s2[i]  # fallback
        units.append(matched); i += len(matched)
    return units

def units_to_kana(units):
    return [ROMAJI_TO_KANA.get(u, u) for u in units]

def build_kana_pool_with_target(kana_units_needed, pool_size):
    pool = list(sorted(set(kana_units_needed)))
    others = [k for k in ALL_KANA if k not in pool]
    random.shuffle(others)
    for k in others:
        if len(pool) >= pool_size: break
        pool.append(k)
    while len(pool) < pool_size:
        pool.append(random.choice(ALL_KANA))
    random.shuffle(pool)
    return pool

# App States
(
    MENU, MODE1, MODE2_PASS, MODE2_REVIEW, RESULTS, MODE3_CHART,
    MODE4_MENU, MODE4_WORD, MODE4_SENT,
    MODE5_PAIR, MODE6_YODAK, MODE7_ODD
) = range(12)

def main():
    pygame.init()
    pygame.display.set_caption("Hiragana — 7 Modes (Arcade, Review, Chart, Builder, Pair, YoDak, Odd)")
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    clock  = pygame.time.Clock()

    # Window resize helper 
    def set_window_size(w, h):
        nonlocal screen
        global SCREEN_W, SCREEN_H
        SCREEN_W, SCREEN_H = w, h
        screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))

    # Fonts 
    ft = pygame.freetype
    jp_font     = load_japanese_font(84)
    ui_font     = ft.SysFont(None, 22)
    big_ui_font = ft.SysFont(None, 34)
    title_font  = ft.SysFont(None, 48)

    if not jp_font.get_metrics("あ")[0]:
        print("Kana glyph missing! Bundle NotoSansJP-Regular.ttf next to this file.")

    def draw_bg():
        screen.fill(COL["bg"])
        for y in range(0, SCREEN_H, 8):
            c = COL["band1"] if (y//8)%2==0 else COL["band2"]
            pygame.draw.rect(screen, c, (0,y,SCREEN_W,4))

    # MENU
    def draw_menu():
        draw_bg()
        render_center(title_font, screen, "Hiragana Practice — 7 Modes", COL["text"], (SCREEN_W//2, 76))
        render_center(ui_font, screen, "Click a card or press 1–7.  ESC to quit.", COL["muted"], (SCREEN_W//2, 110))
        area  = (28, 140, SCREEN_W-56, SCREEN_H-180)
        cards = grid_layout(area, 2, 4, gap=16, aspect=3.8)
        labels = [
            ("1) Arcade",            "Romaji prompt → click kana"),
            ("2) Sequential Review", "Kana → pick romaji; wrongs loop"),
            ("3) Chart",             "Base + Dakuten + Yōon"),
            ("4) Builder",           "Build words/sentences from kana"),
            ("5) Pair Match",        "Flip to match kana ⇄ romaji"),
            ("6) YoDak Mini",        "Arcade with Dakuten + Yōon"),
            ("7) Odd One Out",       "Find the intruder in a row"),
        ]
        for i, rect in enumerate(cards[:7]):
            pygame.draw.rect(screen, COL["card"], rect, border_radius=20)
            pygame.draw.rect(screen, COL["border"], rect, width=2, border_radius=20)
            render_center(big_ui_font, screen, labels[i][0], COL["text"], (rect.centerx, rect.centery-10))
            render_midtop(ui_font, screen, labels[i][1], COL["muted"], (rect.centerx, rect.centery+8))
        return cards

    # MODE 1 — Arcade
    picker = WeightPicker(len(HIRAGANA))
    score = streak = best = 0
    show_tile_romaji = False
    shake_t = 0.0
    correct_total = 0
    round_time = ROUND_TIME
    time_left = round_time
    target_idx = picker.pick()
    target_kana, target_romaji = HIRAGANA[target_idx]
    tiles_mode1 = []
    options_mode1 = []
    game_over_m1 = False

    def mode1_new_round():
        nonlocal time_left, round_time, target_idx, target_kana, target_romaji, options_mode1, tiles_mode1, shake_t
        base = max(MIN_ROUND_TIME, ROUND_TIME - (correct_total // DIFFICULTY_STEP))
        round_time = base
        time_left  = round_time
        target_idx = picker.pick()
        target_kana, target_romaji = HIRAGANA[target_idx]
        pool = list(range(len(HIRAGANA))); pool.remove(target_idx); random.shuffle(pool)
        num_tiles = GRID_COLS * GRID_ROWS
        all_indices = pool[:num_tiles-1] + [target_idx]
        random.shuffle(all_indices)
        options_mode1 = [(i, HIRAGANA[i][0], HIRAGANA[i][1]) for i in all_indices]
        tiles_mode1   = grid_layout((28, 140, SCREEN_W-56, SCREEN_H-200), GRID_COLS, GRID_ROWS, gap=14, aspect=0.9)
        shake_t = 0.0
    mode1_new_round()

    def draw_timer_bar(x, y, w, h, pct):
        pygame.draw.rect(screen, COL["bar_bg"], (x, y, w, h), border_radius=6)
        pct = max(0.0, min(1.0, pct))
        fill = int(w*pct)
        pygame.draw.rect(screen, (72, 112, 140), (x, y, fill, h), border_radius=6)

    def draw_mode1():
        draw_bg()
        ui_font.render_to(screen, (28, 20), "Mode 1 — Click the kana for:", COL["muted"])
        big_ui_font.render_to(screen, (28, 52), target_romaji, COL["text"])
        draw_timer_bar(28, 98, SCREEN_W-56, 10, time_left/round_time)
        info = f"Score: {score}    Streak: {streak}    Best: {best}    H: toggle romaji   R: restart   ESC: menu"
        ui_font.render_to(screen, (28, SCREEN_H-30), info, COL["muted2"])
        jitter_x = jitter_y = 0
        if shake_t > 0:
            amp = SHAKE_MISS_PIXELS * (shake_t / SHAKE_DURATION)
            jitter_x = int(random.uniform(-amp, amp)); jitter_y = int(random.uniform(-amp, amp))
        for rect, opt in zip(tiles_mode1, options_mode1):
            idx, kana, romaji = opt
            r = rect.move(jitter_x, jitter_y) if shake_t > 0 else rect
            pygame.draw.rect(screen, COL["card"], r, border_radius=16)
            pygame.draw.rect(screen, COL["border"], r, width=2, border_radius=16)
            render_center(jp_font, screen, kana, COL["text"], (r.centerx, r.centery-8), size=math.floor(r.height*0.46))
            show_this = show_tile_romaji or (game_over_m1 and idx == target_idx)
            if show_this:
                color = COL["good"] if (game_over_m1 and idx == target_idx) else COL["muted"]
                render_midtop(ui_font, screen, romaji, color, (r.centerx, r.bottom-28), size=18)

    # MODE 2 — Sequential + Review
    MODE2_POOL_ALL = list(range(len(HIRAGANA)))
    mode2_index = 0
    mode2_right = []; mode2_wrong = []
    mode2_current_idx = 0
    mode2_choices = []; mode2_choices_rects = []

    def start_mode2_fresh():
        nonlocal mode2_index, mode2_right, mode2_wrong
        mode2_index = 0; mode2_right = []; mode2_wrong = []
        build_mode2_question()

    def build_mode2_question(from_pool=None):
        nonlocal mode2_current_idx, mode2_choices, mode2_choices_rects
        pool = MODE2_POOL_ALL if from_pool is None else from_pool
        if mode2_index >= len(pool): return
        mode2_current_idx = pool[mode2_index]
        kana, romaji = HIRAGANA[mode2_current_idx]
        romaji_all = [r for _, r in HIRAGANA]
        distractors = [r for r in romaji_all if r != romaji]
        random.shuffle(distractors); distractors = distractors[:MODE2_CHOICES-1]
        mode2_choices = [(True, romaji)] + [(False, r) for r in distractors]
        random.shuffle(mode2_choices)
        area = (28, 250, SCREEN_W-56, SCREEN_H-320)
        mode2_choices_rects = grid_layout(area, 2, 2, gap=16, aspect=2.6)

    review_pool, review_index = [], 0
    review_right, review_wrong = [], []
    def start_review_from_wrongs():
        nonlocal review_pool, review_index, review_right, review_wrong
        review_pool = mode2_wrong[:]; review_index = 0
        review_right = []; review_wrong = []
        build_review_question()
    def build_review_question():
        nonlocal mode2_current_idx, mode2_choices, mode2_choices_rects
        if review_index >= len(review_pool): return
        mode2_current_idx = review_pool[review_index]
        kana, romaji = HIRAGANA[mode2_current_idx]
        romaji_all = [r for _, r in HIRAGANA]
        distractors = [r for r in romaji_all if r != romaji]
        random.shuffle(distractors); distractors = distractors[:MODE2_CHOICES-1]
        mode2_choices = [(True, romaji)] + [(False, r) for r in distractors]
        random.shuffle(mode2_choices)
        area = (28, 250, SCREEN_W-56, SCREEN_H-320)
        mode2_choices_rects = grid_layout(area, 2, 2, gap=16, aspect=2.6)

    def draw_mode2_header(label):
        draw_bg()
        ui_font.render_to(screen, (28, 20), label, COL["muted"])
        progress = ""
        if current_state == MODE2_PASS: progress = f"{mode2_index+1} / {len(MODE2_POOL_ALL)}"
        elif current_state == MODE2_REVIEW and len(review_pool) > 0: progress = f"{review_index+1} / {len(review_pool)}"
        ui_font.render_to(screen, (SCREEN_W - 188, 20), progress, COL["muted2"])

    def draw_mode2_question():
        kana, _ = HIRAGANA[mode2_current_idx]
        render_center(jp_font, screen, kana, COL["text"], (SCREEN_W//2, 180), size=120)
        for rect, (is_correct, label) in zip(mode2_choices_rects, mode2_choices):
            pygame.draw.rect(screen, COL["card"], rect, border_radius=16)
            pygame.draw.rect(screen, COL["border"], rect, width=2, border_radius=16)
            render_center(big_ui_font, screen, label, COL["text"], rect.center)
        ui_font.render_to(screen, (28, SCREEN_H-30),
                          "Click a romaji option.  R: restart Mode 2    ESC: menu", COL["muted2"])

    # RESULTS (Mode 2)
    results_buttons = {}
    def draw_results():
        draw_bg()
        render_center(title_font, screen, "Mode 2 Results", COL["text"], (SCREEN_W//2, 96))
        total = len(MODE2_POOL_ALL)
        first_right = len(mode2_right); first_wrong = len(mode2_wrong)
        render_center(ui_font, screen,
                      f"Initial pass — Right: {first_right}   Wrong: {first_wrong}   Total: {total}",
                      COL["muted"], (SCREEN_W//2, 150))
        if len(review_pool) == 0 and len(review_wrong) == 0:
            render_center(big_ui_font, screen, "All cleared! 🎉", COL["text"], (SCREEN_W//2, 196))
        area = (28, 260, SCREEN_W-56, 220)
        btn_rects = grid_layout(area, 3, 1, gap=20, aspect=3.2)
        labels  = ["Retry wrongs (if any)", "Redo full pass", "Back to Menu"]
        actions = ["retry_wrongs", "redo_full", "menu"]
        results_buttons.clear()
        for rect, text, act in zip(btn_rects, labels, actions):
            pygame.draw.rect(screen, COL["card"], rect, border_radius=18)
            pygame.draw.rect(screen, COL["border"], rect, width=2, border_radius=18)
            render_center(big_ui_font, screen, text, COL["text"], rect.center)
            results_buttons[act] = rect

    # MODE 3 — Chart (bigger window + more spacing)
    
    def draw_section_header(text, y):
        render_center(big_ui_font, screen, text, COL["text"], (SCREEN_W//2, y))

    def draw_kana_list(pairs, top_y, cols, kana_size=36, romaji_size=22, line_h=50, x_pad=24):
        """Draw a list of (kana, romaji) in columns with comfortable spacing."""
        col_w = (SCREEN_W - 56) // cols
        per_col = (len(pairs) + cols - 1) // cols
        for c in range(cols):
            x = 28 + c*col_w
            y = top_y
            start_i = c*per_col
            end_i   = min(start_i + per_col, len(pairs))
            for i in range(start_i, end_i):
                kana, romaji = pairs[i]
                render_midtop(jp_font, screen, kana, COL["text"], (x + x_pad, y), size=kana_size)
                ui_font.render_to(screen, (x + x_pad + 40, y), romaji, COL["muted"], size=romaji_size)
                y += line_h

    def draw_mode3_chart():
        draw_bg()
        render_center(title_font, screen, "Hiragana Chart", COL["text"], (SCREEN_W//2, 70))
        ui_font.render_to(screen, (28, 100), "ESC: menu", COL["muted"])

        # Choose columns based on current width 
        if SCREEN_W >= 1400:
            base_cols, daku_cols, yoon_cols = 6, 6, 8
            base_top, daku_top, yoon_top = 140, 460, 700
            base_line_h, yoon_line_h = 52, 44
            kana_size_base, kana_size_yoon = 38, 32
        else:
            base_cols, daku_cols, yoon_cols = 5, 5, 6
            base_top, daku_top, yoon_top = 160, 446, 646
            base_line_h, yoon_line_h = 46, 38
            kana_size_base, kana_size_yoon = 34, 30

        # Base 46
        draw_section_header("Base Gojūon", base_top - 28)
        draw_kana_list(HIRAGANA, base_top, cols=base_cols,
                       kana_size=kana_size_base, line_h=base_line_h)

        # Dakuten / Handakuten
        draw_section_header("Dakuten & Handakuten", daku_top - 28)
        draw_kana_list(DAKUTEN, daku_top, cols=daku_cols,
                       kana_size=kana_size_base, line_h=base_line_h)

        # Yōon
        draw_section_header("Yōon (small ゃ/ゅ/ょ)", yoon_top - 28)
        draw_kana_list(YOON, yoon_top, cols=yoon_cols,
                       kana_size=kana_size_yoon, romaji_size=20, line_h=yoon_line_h, x_pad=20)

    # MODE 4 — Builder (kana tiles)
    
    builder_buttons = {}
    def draw_mode4_menu():
        draw_bg()
        render_center(title_font, screen, "Mode 4 — Builder", COL["text"], (SCREEN_W//2, 90))
        render_center(ui_font, screen, "Pick a sub-mode. ESC: menu", COL["muted"], (SCREEN_W//2, 122))
        area = (28, 160, SCREEN_W-56, 260)
        cards = grid_layout(area, 2, 1, gap=18, aspect=3.4)
        labels = [("Word Builder (10 tiles)", "Build words by clicking KANA in order."),
                  ("Sentence Builder (25 tiles)", "Build short sentences by clicking KANA in order.")]
        acts   = ["word", "sent"]
        builder_buttons.clear()
        for rect, (title, sub), act in zip(cards, labels, acts):
            pygame.draw.rect(screen, COL["card"], rect, border_radius=20)
            pygame.draw.rect(screen, COL["border"], rect, width=2, border_radius=20)
            render_center(big_ui_font, screen, title, COL["text"], (rect.centerx, rect.centery-8))
            render_midtop(ui_font, screen, sub, COL["muted"], (rect.centerx, rect.centery+12))
            builder_buttons[act] = rect

    wb_index = 0
    wb_items = WORD_ITEMS[:]; random.shuffle(wb_items)
    wb_target_romaji_units = []; wb_target_kana_units = []
    wb_built = []; wb_pool = []; wb_rects = []; wb_flash_t = 0.0

    def start_word_builder():
        nonlocal wb_index, wb_items, wb_built, wb_target_romaji_units, wb_target_kana_units, wb_pool, wb_rects, wb_flash_t
        wb_index = 0
        wb_items = WORD_ITEMS[:]; random.shuffle(wb_items)
        wb_built = []; wb_flash_t = 0.0
        build_word_question()

    def build_word_question():
        nonlocal wb_target_romaji_units, wb_target_kana_units, wb_pool, wb_rects, wb_built
        if wb_index >= len(wb_items): return
        target = wb_items[wb_index]["romaji"]
        wb_target_romaji_units = split_romaji_to_units(target)
        wb_target_kana_units   = units_to_kana(wb_target_romaji_units)
        wb_pool = build_kana_pool_with_target(wb_target_kana_units, WORD_POOL_SIZE)
        area = (28, 320, SCREEN_W-56, SCREEN_H-380)
        wb_rects = grid_layout(area, 5, 2, gap=12, aspect=0.9)
        wb_built = []

    sb_index = 0
    sb_items = SENTENCE_ITEMS[:]; random.shuffle(sb_items)
    sb_target_romaji_units = []; sb_target_kana_units = []
    sb_built = []; sb_pool = []; sb_rects = []; sb_flash_t = 0.0

    def start_sentence_builder():
        nonlocal sb_index, sb_items, sb_built, sb_target_romaji_units, sb_target_kana_units, sb_pool, sb_rects, sb_flash_t
        sb_index = 0
        sb_items = SENTENCE_ITEMS[:]; random.shuffle(sb_items)
        sb_built = []; sb_flash_t = 0.0
        build_sentence_question()

    def build_sentence_question():
        nonlocal sb_target_romaji_units, sb_target_kana_units, sb_pool, sb_rects, sb_built
        if sb_index >= len(sb_items): return
        target = sb_items[sb_index]["romaji"]
        sb_target_romaji_units = split_romaji_to_units(target)
        sb_target_kana_units   = units_to_kana(sb_target_romaji_units)
        sb_pool = build_kana_pool_with_target(sb_target_kana_units, SENT_POOL_SIZE)
        area = (28, 320, SCREEN_W-56, SCREEN_H-380)
        sb_rects = grid_layout(area, 5, 5, gap=10, aspect=0.9)
        sb_built = []

    def draw_word_builder():
        draw_bg()
        item = wb_items[wb_index] if wb_index < len(wb_items) else None
        title = f"Word Builder — {wb_index+1}/{len(wb_items)}"
        ui_font.render_to(screen, (28, 20), title, COL["muted"])
        if item:
            prompt = f'Build (click kana in order): {item["romaji"]}  ({item["en"]})'
            big_ui_font.render_to(screen, (28, 56), prompt, COL["text"])
            label = "Your picks: "
            ui_font.render_to(screen, (28, 98), label, COL["muted"])
            lab_rect = ui_font.get_rect(label)
            picks_kana = "".join(wb_built)
            jp_font.render_to(screen, (28 + lab_rect.width + 6, 98), picks_kana, COL["text"], size=34)
        ui_font.render_to(screen, (28, SCREEN_H-30), "Click kana in order.  R: restart  ESC: back", COL["muted2"])
        if wb_flash_t > 0:
            overlay = pygame.Surface((SCREEN_W, 80), pygame.SRCALPHA)
            overlay.fill((COL["warn"][0], COL["warn"][1], COL["warn"][2], 60)); screen.blit(overlay, (0, 210))
        for rect, label_kana in zip(wb_rects, wb_pool):
            pygame.draw.rect(screen, COL["card"], rect, border_radius=14)
            pygame.draw.rect(screen, COL["border"], rect, width=2, border_radius=14)
            render_center(jp_font, screen, label_kana, COL["text"], rect.center, size=48)

    def draw_sentence_builder():
        draw_bg()
        item = sb_items[sb_index] if sb_index < len(sb_items) else None
        title = f"Sentence Builder — {sb_index+1}/{len(sb_items)}"
        ui_font.render_to(screen, (28, 20), title, COL["muted"])
        if item:
            prompt = f'Build (click kana in order): {item["romaji"]}  ({item["en"]})'
            big_ui_font.render_to(screen, (28, 56), prompt, COL["text"])
            label = "Your picks: "
            ui_font.render_to(screen, (28, 98), label, COL["muted"])
            lab_rect = ui_font.get_rect(label)
            picks_kana = "".join(sb_built)
            jp_font.render_to(screen, (28 + lab_rect.width + 6, 98), picks_kana, COL["text"], size=32)
        ui_font.render_to(screen, (28, SCREEN_H-30), "Click kana in order.  R: restart  ESC: back", COL["muted2"])
        if sb_flash_t > 0:
            overlay = pygame.Surface((SCREEN_W, 80), pygame.SRCALPHA)
            overlay.fill((COL["warn"][0], COL["warn"][1], COL["warn"][2], 60)); screen.blit(overlay, (0, 210))
        for rect, label_kana in zip(sb_rects, sb_pool):
            pygame.draw.rect(screen, COL["card"], rect, border_radius=14)
            pygame.draw.rect(screen, COL["border"], rect, width=2, border_radius=14)
            render_center(jp_font, screen, label_kana, COL["text"], rect.center, size=44)

    # MODE 5 — Pair Match
    pair_cards = []
    pair_first = None
    pair_second = None
    pair_lock_until = 0.0
    pair_moves = 0

    def start_pair_match():
        nonlocal pair_cards, pair_first, pair_second, pair_lock_until, pair_moves
        pair_cards = []
        pair_first = pair_second = None
        pair_lock_until = 0.0
        pair_moves = 0
        pool_pairs = HIRAGANA + random.sample(DAKUTEN, k=min(6, len(DAKUTEN))) + random.sample(YOON, k=min(6, len(YOON)))
        random.shuffle(pool_pairs)
        chosen = pool_pairs[:PAIR_PAIRS]
        cards = []
        for pid, (kana, romaji) in enumerate(chosen):
            cards.append({"pair_id":pid, "is_kana":True,  "label":kana,   "faceup":False, "matched":False})
            cards.append({"pair_id":pid, "is_kana":False, "label":romaji, "faceup":False, "matched":False})
        random.shuffle(cards)
        area = (28, 170, SCREEN_W-56, SCREEN_H-230)
        rects = grid_layout(area, 4, 4, gap=12, aspect=0.8)
        for c, r in zip(cards, rects):
            c["rect"] = r
        pair_cards = cards

    def draw_pair_match():
        draw_bg()
        ui_font.render_to(screen, (28, 20), "Mode 5 — Pair Match (kana ⇄ romaji)", COL["muted"])
        ui_font.render_to(screen, (SCREEN_W - 188, 20), f"Moves: {pair_moves}", COL["muted2"])
        big_ui_font.render_to(screen, (28, 56), "Flip two cards to find a matching pair.", COL["text"])
        for c in pair_cards:
            r = c["rect"]
            pygame.draw.rect(screen, COL["card"], r, border_radius=14)
            pygame.draw.rect(screen, COL["border"], r, width=2, border_radius=14)
            if c["faceup"] or c["matched"]:
                if c["is_kana"]:
                    render_center(jp_font, screen, c["label"], COL["text"], r.center, size=52)
                else:
                    render_center(big_ui_font, screen, c["label"], COL["text"], r.center)
            else:
                pygame.draw.rect(screen, (26,38,56), r.inflate(-18,-18), border_radius=10)
        if all(c["matched"] for c in pair_cards):
            overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            overlay.fill((0,0,0,140)); screen.blit(overlay, (0,0))
            render_center(big_ui_font, screen, f"Cleared in {pair_moves} moves!", COL["text"], (SCREEN_W//2, SCREEN_H//2))

    # MODE 6 — YoDak Mini
    yodak_picker = WeightPicker(len(YODAK_POOL))
    yodak_score = 0; yodak_streak = 0; yodak_best = 0
    yodak_time_left = YODAK_ROUND_TIME
    yodak_round_time = YODAK_ROUND_TIME
    yodak_tiles = []; yodak_options = []
    yodak_target_idx = yodak_picker.pick()
    yodak_gameover = False

    def yodak_new_round():
        nonlocal yodak_time_left, yodak_round_time, yodak_target_idx, yodak_tiles, yodak_options
        yodak_time_left = yodak_round_time
        yodak_target_idx = yodak_picker.pick()
        pool = list(range(len(YODAK_POOL))); pool.remove(yodak_target_idx); random.shuffle(pool)
        num_tiles = YODAK_COLS * YODAK_ROWS
        all_indices = pool[:num_tiles-1] + [yodak_target_idx]
        random.shuffle(all_indices)
        yodak_options = [(i, YODAK_POOL[i][0], YODAK_POOL[i][1]) for i in all_indices]
        yodak_tiles   = grid_layout((28, 140, SCREEN_W-56, SCREEN_H-200), YODAK_COLS, YODAK_ROWS, gap=14, aspect=0.9)

    yodak_new_round()

    def draw_yodak():
        draw_bg()
        ui_font.render_to(screen, (28, 20), "Mode 6 — YoDak Mini (Dakuten + Yōon)", COL["muted"])
        _, target_romaji = YODAK_POOL[yodak_target_idx]
        big_ui_font.render_to(screen, (28, 52), target_romaji, COL["text"])
        draw_timer_bar(28, 98, SCREEN_W-56, 10, yodak_time_left/yodak_round_time)
        info = f"Score: {yodak_score}    Streak: {yodak_streak}    Best: {yodak_best}    R: restart   ESC: menu"
        ui_font.render_to(screen, (28, SCREEN_H-30), info, COL["muted2"])
        for rect, opt in zip(yodak_tiles, yodak_options):
            _, kana, romaji = opt
            pygame.draw.rect(screen, COL["card"], rect, border_radius=16)
            pygame.draw.rect(screen, COL["border"], rect, width=2, border_radius=16)
            render_center(jp_font, screen, kana, COL["text"], (rect.centerx, rect.centery-8), size=math.floor(rect.height*0.46))
            render_midtop(ui_font, screen, romaji, COL["muted"], (rect.centerx, rect.bottom-28), size=18)

    # MODE 7 — Odd One Out
    odd_family_key = None
    odd_tiles = []  
    odd_message_t = 0.0

    def start_odd_one():
        nonlocal odd_family_key, odd_tiles, odd_message_t
        odd_message_t = 0.0
        odd_family_key = random.choice(list(FAMILIES.keys()))
        family = FAMILIES[odd_family_key][:]
        random.shuffle(family)
        chosen_family = family[:4]
        other_keys = [k for k in FAMILIES.keys() if k != odd_family_key]
        intr_key = random.choice(other_keys)
        intruder = random.choice(FAMILIES[intr_key])
        items = [(k,r,False) for (k,r) in chosen_family] + [(intruder[0], intruder[1], True)]
        random.shuffle(items)
        area = (28, 210, SCREEN_W-56, 180)
        rects = grid_layout(area, 5, 1, gap=16, aspect=1.1)
        odd_tiles = []
        for (k,r,is_odd), rc in zip(items, rects):
            odd_tiles.append([k,r,is_odd,rc])

    def draw_odd_one():
        draw_bg()
        ui_font.render_to(screen, (28, 20), "Mode 7 — Odd One Out", COL["muted"])
        big_ui_font.render_to(screen, (28, 56), f"Which kana does NOT belong to the {odd_family_key}-line?", COL["text"])
        if odd_message_t > 0:
            overlay = pygame.Surface((SCREEN_W, 50), pygame.SRCALPHA)
            overlay.fill((COL["warn"][0], COL["warn"][1], COL["warn"][2], 60)); screen.blit(overlay, (0, 120))
        for k,r,is_odd,rc in odd_tiles:
            pygame.draw.rect(screen, COL["card"], rc, border_radius=16)
            pygame.draw.rect(screen, COL["border"], rc, width=2, border_radius=16)
            render_center(jp_font, screen, k, COL["text"], rc.center, size=56)

    # State machine
    current_state = MENU
    menu_cards = []
    running = True

    while running:
        dt = clock.tick(60) / 1000.0

        # Mode 1 timers/animations
        if current_state == MODE1 and not game_over_m1:
            time_left -= dt
            if time_left <= 0:
                game_over_m1 = True; time_left = 0
        if current_state == MODE1 and shake_t > 0:
            shake_t = max(0.0, shake_t - dt)

        # Pair Match lock
        now = time.time()
        if current_state == MODE5_PAIR and pair_lock_until and now >= pair_lock_until:
            pair_lock_until = 0.0
            if pair_first and pair_second:
                a, b = pair_first, pair_second
                if a["pair_id"] == b["pair_id"] and a["is_kana"] != b["is_kana"]:
                    a["matched"] = b["matched"] = True
                else:
                    a["faceup"] = b["faceup"] = False
                pair_first = pair_second = None

        # YoDak timer
        if current_state == MODE6_YODAK and not yodak_gameover:
            yodak_time_left -= dt
            if yodak_time_left <= 0:
                yodak_time_left = 0
                yodak_gameover = True

        if current_state == MODE7_ODD and odd_message_t > 0:
            odd_message_t = max(0.0, odd_message_t - dt)

        # Draw per state
        if current_state == MENU:
            menu_cards = draw_menu()

        elif current_state == MODE1:
            draw_mode1()
            if game_over_m1:
                overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
                overlay.fill((0,0,0,150)); screen.blit(overlay, (0,0))
                render_center(big_ui_font, screen, "Time's up!", COL["text"], (SCREEN_W//2, SCREEN_H//2 - 30))
                render_center(ui_font, screen, f"Final Score: {score}   Best: {best}", COL["muted"], (SCREEN_W//2, SCREEN_H//2 + 10))
                render_center(ui_font, screen, "Press R to restart Mode 1, or ESC: menu.", COL["muted"], (SCREEN_W//2, SCREEN_H//2 + 40))

        elif current_state == MODE2_PASS:
            draw_mode2_header("Mode 2 — Sequential Pass (kana → select romaji)")
            draw_mode2_question()

        elif current_state == MODE2_REVIEW:
            draw_mode2_header("Mode 2 — Review Wrongs (repeat until cleared)")
            draw_mode2_question()

        elif current_state == RESULTS:
            draw_results()

        elif current_state == MODE3_CHART:
            draw_mode3_chart()

        elif current_state == MODE4_MENU:
            draw_mode4_menu()
        elif current_state == MODE4_WORD:
            draw_word_builder()
        elif current_state == MODE4_SENT:
            draw_sentence_builder()

        elif current_state == MODE5_PAIR:
            draw_pair_match()

        elif current_state == MODE6_YODAK:
            draw_yodak()
            if yodak_gameover:
                overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
                overlay.fill((0,0,0,150)); screen.blit(overlay, (0,0))
                render_center(big_ui_font, screen, "Time's up!", COL["text"], (SCREEN_W//2, SCREEN_H//2 - 30))
                render_center(ui_font, screen, f"Score: {yodak_score}   Best: {yodak_best}", COL["muted"], (SCREEN_W//2, SCREEN_H//2 + 10))
                render_center(ui_font, screen, "Press R to restart YoDak, or ESC: menu.", COL["muted"], (SCREEN_W//2, SCREEN_H//2 + 40))

        elif current_state == MODE7_ODD:
            draw_odd_one()

        pygame.display.flip()

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if current_state == MENU:
                        running = False
                    else:
                        if current_state == MODE3_CHART:
                            set_window_size(BASE_W, BASE_H)
                        current_state = MENU
                        game_over_m1 = False
                        yodak_gameover = False

                # Menu hotkeys
                elif current_state == MENU:
                    if event.key == pygame.K_1:
                        current_state = MODE1
                        set_window_size(BASE_W, BASE_H)
                        score = streak = 0; correct_total = 0; game_over_m1 = False
                        time_left = ROUND_TIME; mode1_new_round()
                    elif event.key == pygame.K_2:
                        current_state = MODE2_PASS
                        set_window_size(BASE_W, BASE_H)
                        start_mode2_fresh()
                    elif event.key == pygame.K_3:
                        set_window_size(CHART_W, CHART_H)     
                        current_state = MODE3_CHART
                    elif event.key == pygame.K_4:
                        current_state = MODE4_MENU
                        set_window_size(BASE_W, BASE_H)
                    elif event.key == pygame.K_5:
                        current_state = MODE5_PAIR
                        set_window_size(BASE_W, BASE_H)
                        start_pair_match()
                    elif event.key == pygame.K_6:
                        current_state = MODE6_YODAK
                        set_window_size(BASE_W, BASE_H)
                        yodak_score = yodak_streak = 0; yodak_gameover = False
                        yodak_time_left = yodak_round_time; yodak_new_round()
                    elif event.key == pygame.K_7:
                        current_state = MODE7_ODD
                        set_window_size(BASE_W, BASE_H)
                        start_odd_one()

                # Mode 1 keys
                if current_state == MODE1:
                    if event.key == pygame.K_h:
                        show_tile_romaji = not show_tile_romaji
                    elif event.key == pygame.K_r:
                        score = streak = 0; correct_total = 0; game_over_m1 = False
                        time_left = ROUND_TIME; mode1_new_round()

                # Mode 2 keys
                elif current_state in (MODE2_PASS, MODE2_REVIEW):
                    if event.key == pygame.K_r:
                        current_state = MODE2_PASS; start_mode2_fresh()

                # Mode 4 keys
                elif current_state == MODE4_MENU:
                    if event.key == pygame.K_1:
                        current_state = MODE4_WORD; start_word_builder()
                    elif event.key == pygame.K_2:
                        current_state = MODE4_SENT; start_sentence_builder()
                elif current_state == MODE4_WORD and event.key == pygame.K_r:
                    start_word_builder()
                elif current_state == MODE4_SENT and event.key == pygame.K_r:
                    start_sentence_builder()

                # Mode 6 keys
                elif current_state == MODE6_YODAK and event.key == pygame.K_r:
                    yodak_score = yodak_streak = 0; yodak_gameover = False
                    yodak_time_left = yodak_round_time; yodak_new_round()

                # Mode 7 keys
                elif current_state == MODE7_ODD and event.key == pygame.K_r:
                    start_odd_one()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos

                if current_state == MENU and menu_cards:
                    for i, rect in enumerate(menu_cards[:7]):
                        if rect.collidepoint(mx, my):
                            if i == 0:
                                current_state = MODE1
                                set_window_size(BASE_W, BASE_H)
                                score = streak = 0; correct_total = 0; game_over_m1 = False
                                time_left = ROUND_TIME; mode1_new_round()
                            elif i == 1:
                                current_state = MODE2_PASS
                                set_window_size(BASE_W, BASE_H)
                                start_mode2_fresh()
                            elif i == 2:
                                set_window_size(CHART_W, CHART_H)   
                                current_state = MODE3_CHART
                            elif i == 3:
                                current_state = MODE4_MENU
                                set_window_size(BASE_W, BASE_H)
                            elif i == 4:
                                current_state = MODE5_PAIR
                                set_window_size(BASE_W, BASE_H)
                                start_pair_match()
                            elif i == 5:
                                current_state = MODE6_YODAK
                                set_window_size(BASE_W, BASE_H)
                                yodak_score = yodak_streak = 0; yodak_gameover = False
                                yodak_time_left = yodak_round_time; yodak_new_round()
                            elif i == 6:
                                current_state = MODE7_ODD
                                set_window_size(BASE_W, BASE_H)
                                start_odd_one()
                            break

                elif current_state == MODE1 and not game_over_m1:
                    clicked = None
                    for rect, opt in zip(tiles_mode1, options_mode1):
                        if rect.collidepoint(mx, my): clicked = opt; break
                    if clicked:
                        idx, kana, romaji = clicked
                        if idx == target_idx:
                            picker.bump(target_idx, True)
                            streak += 1
                            score += SCORE_PER_HIT + (streak-1)*SCORE_STREAK_BONUS
                            best = max(best, score)
                            time_left = min(round_time, time_left + TIME_BONUS_HIT)
                            correct_total += 1
                            mode1_new_round()
                        else:
                            picker.bump(target_idx, False)
                            streak = 0; time_left -= TIME_PENALTY_MISS; shake_t = SHAKE_DURATION

                elif current_state == MODE2_PASS:
                    for rect, (is_correct, label) in zip(mode2_choices_rects, mode2_choices):
                        if rect.collidepoint(mx, my):
                            if is_correct:
                                if mode2_current_idx not in mode2_right: mode2_right.append(mode2_current_idx)
                            else:
                                if mode2_current_idx not in mode2_wrong: mode2_wrong.append(mode2_current_idx)
                            if mode2_index + 1 < len(MODE2_POOL_ALL):
                                mode2_index += 1; build_mode2_question()
                            else:
                                if len(mode2_wrong) == 0:
                                    review_pool[:] = []; review_wrong[:] = []; current_state = RESULTS
                                else:
                                    current_state = MODE2_REVIEW; start_review_from_wrongs()
                            break

                elif current_state == MODE2_REVIEW:
                    for rect, (is_correct, label) in zip(mode2_choices_rects, mode2_choices):
                        if rect.collidepoint(mx, my):
                            if is_correct:
                                if mode2_current_idx not in review_right: review_right.append(mode2_current_idx)
                            else:
                                if mode2_current_idx not in review_wrong: review_wrong.append(mode2_current_idx)
                            if review_index + 1 < len(review_pool):
                                review_index += 1; build_review_question()
                            else:
                                if len(review_wrong) == 0:
                                    current_state = RESULTS
                                else:
                                    mode2_wrong = review_wrong[:]
                                    start_review_from_wrongs(); current_state = MODE2_REVIEW
                            break

                elif current_state == RESULTS and results_buttons:
                    if results_buttons["menu"].collidepoint(mx, my):
                        current_state = MENU
                    elif results_buttons["redo_full"].collidepoint(mx, my):
                        current_state = MODE2_PASS; start_mode2_fresh()
                    elif results_buttons["retry_wrongs"].collidepoint(mx, my):
                        if len(mode2_wrong) > 0:
                            current_state = MODE2_REVIEW; start_review_from_wrongs()

                elif current_state == MODE4_MENU and builder_buttons:
                    if builder_buttons["word"].collidepoint(mx, my):
                        current_state = MODE4_WORD; start_word_builder()
                    elif builder_buttons["sent"].collidepoint(mx, my):
                        current_state = MODE4_SENT; start_sentence_builder()

                elif current_state == MODE4_WORD:
                    for rect, label_kana in zip(wb_rects, wb_pool):
                        if rect.collidepoint(mx, my):
                            expected = wb_target_kana_units[len(wb_built)] if len(wb_built) < len(wb_target_kana_units) else None
                            if expected is not None and label_kana == expected:
                                wb_built.append(label_kana)
                                if len(wb_built) == len(wb_target_kana_units):
                                    if wb_index + 1 < len(wb_items):
                                        wb_index += 1; build_word_question()
                                    else:
                                        current_state = MODE4_MENU
                            else:
                                wb_flash_t = 0.25
                            break

                elif current_state == MODE4_SENT:
                    for rect, label_kana in zip(sb_rects, sb_pool):
                        if rect.collidepoint(mx, my):
                            expected = sb_target_kana_units[len(sb_built)] if len(sb_built) < len(sb_target_kana_units) else None
                            if expected is not None and label_kana == expected:
                                sb_built.append(label_kana)
                                if len(sb_built) == len(sb_target_kana_units):
                                    if sb_index + 1 < len(sb_items):
                                        sb_index += 1; build_sentence_question()
                                    else:
                                        current_state = MODE4_MENU
                            else:
                                sb_flash_t = 0.25
                            break

                elif current_state == MODE5_PAIR:
                    if pair_lock_until and time.time() < pair_lock_until:
                        pass
                    else:
                        for c in pair_cards:
                            if c["rect"].collidepoint(mx, my) and not c["matched"] and not c["faceup"]:
                                c["faceup"] = True
                                if pair_first is None:
                                    pair_first = c
                                elif pair_second is None:
                                    pair_second = c
                                    pair_moves += 1
                                    pair_lock_until = time.time() + PAIR_FLIP_BACK
                                break

                elif current_state == MODE6_YODAK and not yodak_gameover:
                    clicked = None
                    for rect, opt in zip(yodak_tiles, yodak_options):
                        if rect.collidepoint(mx, my): clicked = opt; break
                    if clicked:
                        idx, kana, romaji = clicked
                        if idx == yodak_target_idx:
                            yodak_picker.bump(yodak_target_idx, True)
                            yodak_streak += 1
                            yodak_score += SCORE_PER_HIT + (yodak_streak-1)*SCORE_STREAK_BONUS
                            yodak_best = max(yodak_best, yodak_score)
                            yodak_time_left = min(yodak_round_time, yodak_time_left + TIME_BONUS_HIT)
                            yodak_new_round()
                        else:
                            yodak_picker.bump(yodak_target_idx, False)
                            yodak_streak = 0
                            yodak_time_left -= TIME_PENALTY_MISS
                            if yodak_time_left <= 0:
                                yodak_time_left = 0; yodak_gameover = True

                elif current_state == MODE7_ODD:
                    for i, (k,r,is_odd,rc) in enumerate(odd_tiles):
                        if rc.collidepoint(mx, my):
                            if is_odd:
                                start_odd_one()
                            else:
                                odd_message_t = 0.35
                            break

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
