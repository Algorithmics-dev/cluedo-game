import sys
import subprocess
import os
import math
import random
from array import array


# ============================================================
# ΑΥΤΟΜΑΤΗ ΕΓΚΑΤΑΣΤΑΣΗ ΤΗΣ PYGAME
# Τα παιδιά χρειάζεται μόνο να πατήσουν Run.
# Αν η Pygame υπάρχει ήδη, το πρόγραμμα συνεχίζει αμέσως.
# Αν δεν υπάρχει, προσπαθεί να την εγκαταστήσει μόνο του.
# ============================================================
try:
    import pygame
except ImportError:
    print("Η Pygame δεν βρέθηκε. Γίνεται αυτόματη εγκατάσταση...")

    try:
        subprocess.check_call([
            sys.executable,
            "-m",
            "pip",
            "install",
            "pygame"
        ])

        print("Η εγκατάσταση ολοκληρώθηκε!")
        print("Το παιχνίδι ξεκινά...")

        # Επανεκκινούμε αυτόματα το ίδιο αρχείο.
        # Έτσι η Python αναγνωρίζει αμέσως τη νέα βιβλιοθήκη.
        os.execv(sys.executable, [sys.executable] + sys.argv)

    except Exception:
        print()
        print("Δεν ήταν δυνατή η αυτόματη εγκατάσταση της Pygame.")
        print("Ζήτησε βοήθεια από την καθηγήτριά σου.")
        input("Πάτησε Enter για έξοδο...")
        sys.exit()


# ============================================================
# CLUEDO: ΤΑΥΤΟΠΟΙΗΣΗ ΥΠΟΠΤΟΥ
# Δεν χρειάζεται να πληκτρολογήσετε κάποια εντολή.
# Ανοίξτε το αρχείο και πατήστε Run.
# ============================================================

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()

WIDTH, HEIGHT = 1100, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cluedo - Ποιος είναι ο ύποπτος;")
clock = pygame.time.Clock()

# Χρώματα
BG = (20, 24, 38)
PANEL = (36, 42, 62)
CREAM = (244, 235, 210)
GOLD = (230, 181, 70)
RED = (176, 55, 65)
GREEN = (55, 160, 110)
WHITE = (245, 245, 245)
BLACK = (20, 20, 24)
GRAY = (145, 150, 165)
NAVY = (8, 12, 25)
PURPLE = (52, 30, 72)

# Γραμματοσειρές. Το SysFont επιτρέπει την εμφάνιση ελληνικών.
font_big = pygame.font.SysFont("arial", 44, bold=True)
font_title = pygame.font.SysFont("arial", 30, bold=True)
font_normal = pygame.font.SysFont("arial", 22)
font_small = pygame.font.SysFont("arial", 17)
font_tiny = pygame.font.SysFont("arial", 14, bold=True)


# ============================================================
# ΜΟΥΣΙΚΗ ΚΑΙ ΗΧΗΤΙΚΑ ΕΦΕ ΧΩΡΙΣ ΕΞΤΡΑ ΑΡΧΕΙΑ
# Οι νότες δημιουργούνται από μαθηματικά μέσα στον κώδικα.
# ============================================================
def create_sound(notes, note_time=0.32, volume=0.15):
    """Δημιουργεί ένα Sound από συχνότητες. Το 0 σημαίνει παύση."""
    sample_rate = 44100
    samples = array("h")

    for frequency in notes:
        total = int(sample_rate * note_time)
        for i in range(total):
            if frequency == 0:
                value = 0
            else:
                # Απαλός ήχος με δύο κύματα και fade-in/fade-out.
                t = i / sample_rate
                fade = min(1, i / 1800, (total - i) / 2200)
                wave = math.sin(2 * math.pi * frequency * t)
                wave += 0.28 * math.sin(2 * math.pi * frequency * 2 * t)
                value = int(32767 * volume * fade * wave)

            # Το mixer είναι stereo, οπότε βάζουμε το δείγμα δύο φορές.
            samples.append(value)
            samples.append(value)

    return pygame.mixer.Sound(buffer=samples)


sound_available = pygame.mixer.get_init() is not None
music_on = sound_available
music = None
click_sound = None

if sound_available:
    try:
        mystery_notes = [
            220, 261.63, 329.63, 293.66, 220, 0,
            196, 246.94, 293.66, 261.63, 196, 0,
            174.61, 220, 261.63, 246.94, 174.61, 0,
        ]
        music = create_sound(mystery_notes, 0.38, 0.10)
        click_sound = create_sound([659.25], 0.07, 0.12)
        music.play(loops=-1)
    except pygame.error:
        sound_available = False
        music_on = False


# ============================================================
# DICTIONARY ΥΠΟΠΤΩΝ
# Κάθε ύποπτος έχει ένα δεύτερο dictionary με τα στοιχεία του.
# Οι συνδυασμοί είναι μοναδικοί, ώστε να υπάρχει μία λύση.
# ============================================================
suspects = {
    "Κυρία Ρουμπίνη": {
        "eyes": "Πράσινα",
        "weapon": "Μαχαίρι",
        "clothes": "Κόκκινα",
        "hat": "Ναι",
        "skin": (238, 190, 160),
        "hair": (92, 32, 27),
        "style": "bob",
    },
    "Καθηγητής Βιολέτης": {
        "eyes": "Καφέ",
        "weapon": "Σχοινί",
        "clothes": "Μωβ",
        "hat": "Όχι",
        "skin": (174, 122, 88),
        "hair": (35, 28, 27),
        "style": "glasses",
    },
    "Δεσποινίς Ζαφειρίου": {
        "eyes": "Μπλε",
        "weapon": "Κηροπήγιο",
        "clothes": "Μπλε",
        "hat": "Ναι",
        "skin": (245, 205, 175),
        "hair": (222, 184, 72),
        "style": "long",
    },
    "Κύριος Μουστάρδας": {
        "eyes": "Πράσινα",
        "weapon": "Σχοινί",
        "clothes": "Κίτρινα",
        "hat": "Όχι",
        "skin": (112, 76, 58),
        "hair": (35, 24, 18),
        "style": "moustache",
    },
    "Δόκτωρ Γκρίζος": {
        "eyes": "Καφέ",
        "weapon": "Κηροπήγιο",
        "clothes": "Γκρι",
        "hat": "Ναι",
        "skin": (218, 166, 125),
        "hair": (185, 185, 180),
        "style": "glasses",
    },
    "Κυρία Σμαράγδη": {
        "eyes": "Μπλε",
        "weapon": "Μαχαίρι",
        "clothes": "Πράσινα",
        "hat": "Όχι",
        "skin": (132, 86, 62),
        "hair": (30, 23, 20),
        "style": "long",
    },
}

clothes_colors = {
    "Κόκκινα": (178, 52, 66),
    "Μωβ": (116, 75, 155),
    "Μπλε": (55, 108, 178),
    "Κίτρινα": (221, 178, 52),
    "Γκρι": (105, 112, 126),
    "Πράσινα": (48, 139, 92),
}

eye_colors = {
    "Πράσινα": (48, 145, 83),
    "Καφέ": (105, 65, 39),
    "Μπλε": (45, 115, 190),
}


# Οι ερωτήσεις και οι πιθανές απαντήσεις είναι επίσης dictionaries.
questions = [
    {
        "key": "eyes",
        "text": "Τι χρώμα μάτια είχε ο ύποπτος;",
        "options": ["Πράσινα", "Καφέ", "Μπλε"],
    },
    {
        "key": "weapon",
        "text": "Τι όπλο κρατούσε;",
        "options": ["Μαχαίρι", "Σχοινί", "Κηροπήγιο"],
    },
    {
        "key": "clothes",
        "text": "Τι χρώμα ρούχα φορούσε;",
        "options": ["Κόκκινα", "Μωβ", "Μπλε", "Κίτρινα", "Γκρι", "Πράσινα"],
    },
    {
        "key": "hat",
        "text": "Φορούσε καπέλο;",
        "options": ["Ναι", "Όχι"],
    },
]


def draw_text(text, font, color, center):
    """Εμφανίζει κείμενο με κέντρο το σημείο center."""
    image = font.render(text, True, color)
    rect = image.get_rect(center=center)
    screen.blit(image, rect)


def draw_button(rect, text, mouse_pos, selected=False):
    """Ζωγραφίζει ένα κουμπί και επιστρέφει True αν το ποντίκι είναι πάνω του."""
    hovered = rect.collidepoint(mouse_pos)
    # Σκιά για πιο τρισδιάστατο κουμπί.
    shadow = rect.move(0, 6)
    pygame.draw.rect(screen, (8, 10, 19), shadow, border_radius=12)
    color = GOLD if hovered or selected else (62, 69, 101)
    pygame.draw.rect(screen, color, rect, border_radius=12)
    if hovered:
        pygame.draw.rect(screen, (255, 218, 122), rect.inflate(-8, -8), width=2, border_radius=9)
    pygame.draw.rect(screen, CREAM, rect, width=2, border_radius=12)
    draw_text(text, font_normal, BLACK if hovered or selected else WHITE, rect.center)
    return hovered


def draw_background(ticks):
    """Animated νυχτερινό φόντο με παράθυρα, φεγγάρι και σκόνη."""
    screen.fill(NAVY)

    # Μωβ φωτισμός στο κέντρο.
    glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for radius in range(520, 80, -45):
        alpha = max(2, int(24 * (1 - radius / 560)))
        pygame.draw.circle(glow, (100, 55, 130, alpha), (WIDTH // 2, 330), radius)
    screen.blit(glow, (0, 0))

    # Φεγγάρι και σύννεφα.
    pygame.draw.circle(screen, (245, 221, 154), (930, 95), 46)
    pygame.draw.circle(screen, NAVY, (947, 82), 42)
    for i in range(3):
        cloud_x = int((ticks * (0.015 + i * 0.004) + i * 390) % 1300) - 120
        pygame.draw.ellipse(screen, (25, 28, 48), (cloud_x, 80 + i * 28, 210, 32))

    # Κινούμενα σωματίδια/αστεράκια.
    for i in range(36):
        px = (i * 193 + int(ticks * (0.008 + (i % 3) * 0.003))) % WIDTH
        py = (i * 83) % HEIGHT
        brightness = 105 + int(70 * math.sin(ticks / 500 + i))
        pygame.draw.circle(screen, (brightness, brightness, brightness + 25), (px, py), 1 + i % 2)

    # Χρυσές διακοσμητικές γραμμές.
    pygame.draw.line(screen, (83, 63, 43), (30, 26), (360, 26), 2)
    pygame.draw.line(screen, (83, 63, 43), (740, 26), (1070, 26), 2)
    pygame.draw.circle(screen, GOLD, (370, 26), 4)
    pygame.draw.circle(screen, GOLD, (730, 26), 4)


def draw_frame(rect, highlighted=False):
    """Κάρτα με σκιά, διπλό περίγραμμα και γωνιακά στολίδια."""
    pygame.draw.rect(screen, (5, 7, 15), rect.move(0, 8), border_radius=18)
    pygame.draw.rect(screen, (29, 32, 53), rect, border_radius=18)
    border = GOLD if highlighted else (91, 84, 113)
    pygame.draw.rect(screen, border, rect, width=2, border_radius=18)
    inner = rect.inflate(-12, -12)
    pygame.draw.rect(screen, (49, 43, 66), inner, width=1, border_radius=13)
    for px, py in ((rect.left + 12, rect.top + 12), (rect.right - 12, rect.top + 12),
                   (rect.left + 12, rect.bottom - 12), (rect.right - 12, rect.bottom - 12)):
        pygame.draw.circle(screen, GOLD, (px, py), 3)


def draw_person(x, y, data, scale=1.0, hidden=False):
    """Ζωγραφίζει πιο αναλυτικό χαρακτήρα τύπου detective card."""
    if hidden:
        # Φωτεινός κύκλος πίσω από τη σιλουέτα.
        aura = pygame.Surface((int(180 * scale), int(220 * scale)), pygame.SRCALPHA)
        pygame.draw.ellipse(aura, (224, 176, 64, 28), aura.get_rect())
        screen.blit(aura, aura.get_rect(center=(x, y + int(35 * scale))))
        pygame.draw.circle(screen, (8, 9, 16), (x, y), int(44 * scale))
        pygame.draw.rect(
            screen,
            (8, 9, 16),
            (x - int(52 * scale), y + int(35 * scale), int(104 * scale), int(105 * scale)),
            border_radius=int(25 * scale),
        )
        draw_text("?", font_big, GOLD, (x, y + int(65 * scale)))
        return

    skin = data["skin"]
    clothes = clothes_colors[data["clothes"]]
    hair = data["hair"]
    style = data["style"]

    # Σκιά και σώμα/σακάκι.
    pygame.draw.ellipse(screen, (8, 9, 17), (x - int(64 * scale), y + int(118 * scale),
                                            int(128 * scale), int(24 * scale)))
    body = pygame.Rect(x - int(55 * scale), y + int(36 * scale),
                       int(110 * scale), int(105 * scale))
    pygame.draw.rect(screen, clothes, body, border_radius=int(25 * scale))

    # Γιακάς, πουκάμισο και χρυσή καρφίτσα.
    pygame.draw.polygon(screen, CREAM, [
        (x - int(25 * scale), y + int(38 * scale)),
        (x, y + int(72 * scale)),
        (x + int(25 * scale), y + int(38 * scale)),
    ])
    pygame.draw.polygon(screen, tuple(max(0, c - 35) for c in clothes), [
        (x - int(52 * scale), y + int(42 * scale)),
        (x - int(10 * scale), y + int(82 * scale)),
        (x - int(2 * scale), y + int(138 * scale)),
        (x - int(55 * scale), y + int(125 * scale)),
    ])
    pygame.draw.polygon(screen, tuple(max(0, c - 35) for c in clothes), [
        (x + int(52 * scale), y + int(42 * scale)),
        (x + int(10 * scale), y + int(82 * scale)),
        (x + int(2 * scale), y + int(138 * scale)),
        (x + int(55 * scale), y + int(125 * scale)),
    ])
    pygame.draw.circle(screen, GOLD, (x, y + int(92 * scale)), max(2, int(4 * scale)))

    # Αυτιά, λαιμός και πρόσωπο.
    pygame.draw.rect(screen, skin, (x - int(12 * scale), y + int(25 * scale),
                                    int(24 * scale), int(29 * scale)))
    pygame.draw.circle(screen, skin, (x - int(41 * scale), y), int(10 * scale))
    pygame.draw.circle(screen, skin, (x + int(41 * scale), y), int(10 * scale))
    pygame.draw.ellipse(screen, skin, (x - int(42 * scale), y - int(48 * scale),
                                       int(84 * scale), int(93 * scale)))

    # Μαλλιά με διαφορετικό στιλ.
    pygame.draw.arc(screen, hair, (x - int(45 * scale), y - int(53 * scale),
                                   int(90 * scale), int(70 * scale)),
                    math.pi, math.pi * 2, max(5, int(15 * scale)))
    if style in ("long", "bob"):
        pygame.draw.ellipse(screen, hair, (x - int(48 * scale), y - int(40 * scale),
                                           int(20 * scale), int(82 * scale)))
        pygame.draw.ellipse(screen, hair, (x + int(28 * scale), y - int(40 * scale),
                                           int(20 * scale), int(82 * scale)))

    # Μάτια
    eye_color = eye_colors[data["eyes"]]
    for eye_x in (x - int(14 * scale), x + int(14 * scale)):
        pygame.draw.ellipse(screen, WHITE, (eye_x - int(7 * scale), y - int(10 * scale),
                                            int(14 * scale), int(9 * scale)))
        pygame.draw.circle(screen, eye_color, (eye_x, y - int(6 * scale)), max(2, int(4 * scale)))
        pygame.draw.circle(screen, BLACK, (eye_x, y - int(6 * scale)), max(1, int(2 * scale)))

    # Μύτη, στόμα και ιδιαίτερα χαρακτηριστικά.
    pygame.draw.line(screen, (150, 100, 82), (x, y - int(1 * scale)),
                     (x - int(3 * scale), y + int(10 * scale)), max(1, int(scale)))
    pygame.draw.arc(screen, (120, 55, 55), (x - int(13 * scale), y + int(7 * scale),
                                            int(26 * scale), int(17 * scale)),
                    0, math.pi, max(1, int(2 * scale)))
    if style == "glasses":
        for gx in (x - int(15 * scale), x + int(15 * scale)):
            pygame.draw.circle(screen, GOLD, (gx, y - int(6 * scale)), int(12 * scale), 2)
        pygame.draw.line(screen, GOLD, (x - int(3 * scale), y - int(6 * scale)),
                         (x + int(3 * scale), y - int(6 * scale)), 2)
    if style == "moustache":
        pygame.draw.ellipse(screen, hair, (x - int(20 * scale), y + int(8 * scale),
                                           int(21 * scale), int(9 * scale)))
        pygame.draw.ellipse(screen, hair, (x - int(1 * scale), y + int(8 * scale),
                                           int(21 * scale), int(9 * scale)))

    # Καπέλο
    if data["hat"] == "Ναι":
        hat_color = tuple(max(0, c - 70) for c in clothes)
        pygame.draw.rect(
            screen,
            hat_color,
            (x - int(46 * scale), y - int(47 * scale), int(92 * scale), int(12 * scale)),
            border_radius=5,
        )
        pygame.draw.rect(
            screen,
            hat_color,
            (x - int(29 * scale), y - int(73 * scale), int(58 * scale), int(35 * scale)),
            border_radius=6,
        )
        pygame.draw.rect(screen, GOLD, (x - int(29 * scale), y - int(48 * scale),
                                        int(58 * scale), max(2, int(4 * scale))))


def find_matches(answers):
    """Συγκρίνει τις απαντήσεις με το dictionary και επιστρέφει τους πιθανούς υπόπτους."""
    matches = []

    for name, characteristics in suspects.items():
        is_match = True

        for key, answer in answers.items():
            if characteristics[key] != answer:
                is_match = False
                break

        if is_match:
            matches.append(name)

    return matches


# Τρία διαφορετικά ίχνη οδηγούν στον ίδιο κρυφό ένοχο.
rooms = ["Βιβλιοθήκη", "Ωδείο", "Πινακοθήκη"]
fields = ["weapon", "hat", "eyes"]
labels = ["Αντικείμενο", "Καπέλο", "Μάτια"]
case_items = ["τη μυστική συνταγή", "το ασημένιο μετάλλιο", "το κλειδί του πύργου"]
palette = [(175,72,85), (53,135,142), (165,123,65), (109,91,164)]

def new_case(previous=None):
    names = [name for name in suspects if name != previous]
    random.shuffle(names)
    return dict(culprit=names[0], stolen=random.choice(case_items),
                solved=set(), slips=0, code=random.sample(range(4), 3),
                notes=random.choices(range(4), k=3), tile=random.randrange(12))

def button(box, title):
    draw_button(box, title, mouse)
    return clicked and box.collidepoint(mouse)

def clue(index):
    return labels[index] + " · " + suspects[case["culprit"]][fields[index]]

def notebook():
    for i in sorted(case["solved"]):
        draw_text(clue(i), font_small, CREAM, (220 + i * 325, 555))

case = new_case()
state = "intro"
running = True
notice = ""
while running:
    ticks = pygame.time.get_ticks()
    mouse = pygame.mouse.get_pos()
    clicked = False
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse = event.pos
            clicked = True
            if music_on and click_sound:
                click_sound.play()

    draw_background(ticks)
    if button(pygame.Rect(920, 20, 163, 44), "Ήχος " + ("ON" if music_on else "OFF")):
        if music:
            music_on = not music_on
            if music_on:
                music.play(loops=-1)
            else:
                music.stop()
        clicked = False

    if state == "intro":
        draw_text("CLUEDO", font_big, GOLD, (550, 100))
        draw_frame(pygame.Rect(130, 185, 840, 310))
        draw_person(260, 300, {}, 0.85, hidden=True)
        draw_text("Κλοπή τα μεσάνυχτα", font_title, CREAM, (620, 245))
        draw_text("Κάποιος πήρε " + case["stolen"] + ".", font_normal, WHITE, (630, 315))
        draw_text("Ψάξε τα δωμάτια και σύγκρινε τα ίχνη.", font_normal, WHITE, (630, 370))
        draw_text("Έχεις μία ευκαιρία να κατονομάσεις τον ένοχο.", font_small, GOLD, (630, 420))
        if button(pygame.Rect(360, 565, 380, 60), "Μπες στην έπαυλη"):
            state = "hall"

    elif state == "hall":
        draw_text("Η έπαυλη", font_big, GOLD, (550, 95))
        draw_text("Ποιο δωμάτιο θα ερευνήσεις;", font_normal, CREAM, (550, 160))
        for i, room in enumerate(rooms):
            x = 125 + i * 315
            door = pygame.Rect(x, 220, 220, 238)
            draw_frame(door, door.collidepoint(mouse))
            pygame.draw.arc(screen, GOLD, (x+30, 243, 160, 100), 0, math.pi, 3)
            draw_text(["Βιβλία", "Πλήκτρα", "Πίνακες"][i], font_small, GRAY, (x+110, 310))
            pygame.draw.circle(screen, GOLD, (x+186, 340), 5)
            draw_text(room, font_normal, WHITE, (x+110, 390))
            draw_text("Ερευνήθηκε" if i in case["solved"] else "Άνοιγμα", font_small, GOLD, (x+110, 428))
            if clicked and door.collidepoint(mouse) and i not in case["solved"]:
                room_id = i
                step = 0
                start = ticks
                notice = ""
                state = "room"
        notebook()
        if button(pygame.Rect(340, 612, 420, 55), "Εξέτασε τους έξι υπόπτους"):
            state = "suspects"

    elif state == "room":
        draw_text(rooms[room_id], font_big, GOLD, (550, 85))
        solved = False
        if room_id in (0, 1):
            is_music = room_id == 1
            sequence = case["notes" if is_music else "code"]
            symbols = ["Ι", "ΙΙ", "ΙΙΙ", "ΙV"] if not is_music else ["Ντο", "Ρε", "Μι", "Σολ"]
            beat = (ticks-start)//700
            watching = is_music and beat < len(sequence)
            draw_text(("Δες ποια πλήκτρα φωτίζονται." if watching else "Παίξε τη μελωδία από μνήμης.") if is_music else "Πίεσε τα βιβλία με τη σειρά της επιγραφής.", font_normal, WHITE, (550, 190))
            if not is_music:
                draw_text("  •  ".join(symbols[k] for k in sequence), font_title, GOLD, (550, 265))
            for i in range(4):
                box = pygame.Rect(150+i*205, 315, 175, 145)
                lit = watching and sequence[beat] == i and (ticks-start)%700 < 500
                pygame.draw.rect(screen, CREAM if lit else palette[i], box, border_radius=10)
                draw_text(symbols[i], font_title, BLACK if lit else WHITE, box.center)
                if clicked and box.collidepoint(mouse) and not watching:
                    if i == sequence[step]:
                        step += 1
                        notice = ""
                        solved = step == len(sequence)
                    else:
                        case["slips"] += 1
                        step = 0
                        start = ticks
                        notice = "Ξανά από την αρχή!"
            draw_text(notice or f"Βήμα {min(step+1,3)} / 3", font_normal, CREAM, (550, 510))
            if is_music and button(pygame.Rect(610,610,320,55), "Δείξε τη σειρά ξανά"):
                start, step = ticks, 0
        else:
            draw_text("Ένας πίνακας κρέμεται ανάποδα. Βρες τον!", font_normal, WHITE, (550, 165))
            for i in range(12):
                box = pygame.Rect(205+(i%4)*175, 210+(i//4)*99, 150, 82)
                pygame.draw.rect(screen, GOLD, box)
                painting = pygame.Surface((140,72))
                painting.fill((78,106,145))
                pygame.draw.circle(painting, CREAM,(105,19),9)
                pygame.draw.polygon(painting,palette[i%4],[(0,72),(48,26),(75,56),(100,38),(140,72)])
                if i == case["tile"]:
                    painting = pygame.transform.rotate(painting,180)
                screen.blit(painting,box.move(5,5))
                if clicked and box.collidepoint(mouse):
                    solved = i == case["tile"]
                    if not solved:
                        case["slips"] += 1
                        notice = "Κοίτα τον ουρανό και τα βουνά."
            draw_text(notice, font_normal, CREAM, (550,535))
        if solved:
            case["solved"].add(room_id)
            state = "found"
        if button(pygame.Rect(160,610,300,55), "Πίσω στην έπαυλη"):
            state = "hall"

    elif state == "found":
        draw_frame(pygame.Rect(170,175,760,310), True)
        draw_text(["Κάτω από τη βιβλιοθήκη βρέθηκε ένα αντικείμενο.",
                   "Ο πιανίστας θυμήθηκε μια λεπτομέρεια.",
                   "Πίσω από τον πίνακα κρυβόταν μια φωτογραφία."][room_id],
                  font_normal, CREAM, (550,265))
        draw_text(clue(room_id), font_big, GOLD, (550,365))
        if button(pygame.Rect(350,560,400,60), "Καταχώριση στο σημειωματάριο"):
            state = "hall"

    elif state == "suspects":
        draw_text("Ποιος ταιριάζει στα ίχνη;", font_title,GOLD,(550,58))
        for i,(name,data) in enumerate(suspects.items()):
            box = pygame.Rect(46+(i%3)*353,100+(i//3)*215,305,195)
            draw_frame(box,box.collidepoint(mouse))
            draw_person(box.centerx,box.y+55,data,0.48)
            draw_text(name,font_normal,GOLD,(box.centerx,box.y+131))
            draw_text(data["eyes"]+" μάτια · "+data["weapon"],font_small,WHITE,(box.centerx,box.y+160))
            draw_text("Καπέλο · "+data["hat"],font_small,GRAY,(box.centerx,box.y+181))
            if clicked and box.collidepoint(mouse):
                accused = name
                state = "confirm"
        notebook()
        if button(pygame.Rect(360,610,380,55),"Συνέχισε την έρευνα"):
            state = "hall"
    elif state == "confirm":
        draw_text("Κλειδώνεις την κατηγορία σου;",font_title,GOLD,(550,90))
        draw_person(550,220,suspects[accused],0.95)
        draw_text(accused,font_title,CREAM,(550,412))
        notebook()
        if button(pygame.Rect(160,615,330,55),"Θα το ξανασκεφτώ"):
            state = "suspects"
        if button(pygame.Rect(610,615,330,55),"Κλείδωσε την κατηγορία"):
            state = "result"
    else:
        culprit = case["culprit"]
        draw_text("Έλυσες την υπόθεση!" if accused == culprit else "Ο κλέφτης ξέφυγε!",font_big,GOLD,(550,90))
        draw_person(550,225,suspects[culprit],1)
        draw_text("Τη νύχτα της κλοπής ήταν εκεί…",font_normal,WHITE,(550,405))
        draw_text(culprit,font_title,CREAM,(550,455))
        draw_text("   •   ".join(clue(i) for i in range(3)),font_normal,WHITE,(550,512))
        draw_text(f"Στοιχεία που βρήκες {len(case['solved'])}/3   ·   Λάθη στους γρίφους {case['slips']}",font_small,GRAY,(550,556))
        if button(pygame.Rect(360,615,380,55),"Νέα υπόθεση"):
            case = new_case(culprit)
            state = "intro"
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
