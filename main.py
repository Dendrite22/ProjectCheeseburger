"""
Project Cheeseburger
A retro 90s-style micro game.
Requires: pygame  (pip install pygame)
"""
import pygame
import sys
import math

pygame.init()

# ── Retro low-res canvas, scaled up for that chunky pixel look ──────────────
IW, IH = 320, 200
SCALE  = 3
W, H   = IW * SCALE, IH * SCALE
FPS    = 30          # 30 fps keeps the retro feel

# ── Colour palette ───────────────────────────────────────────────────────────
BLACK   = (  0,   0,   0)
SKY     = ( 18,  18,  45)
WALL_C  = (150,  90,  40)
FLOOR_C = ( 48,  30,  12)
CNTR_T  = (120,  80,  38)
CNTR_F  = ( 75,  48,  18)
SKIN    = (255, 188, 118)
SKIN_D  = (195, 135,  75)
HAIR    = ( 38,  18,   4)
SHIRTS  = [(185, 32, 32), (32, 145, 52), (32, 72, 190)]   # red / green / blue
PANTS   = ( 26,  26,  55)
SHOE    = ( 16,   8,   2)
APRON   = (222, 222, 192)
BUBBLE  = (255, 255, 218)
TILL_B  = ( 55,  60,  70)
TILL_S  = (  0, 170,  65)
BTN_OFF = (150,  15,  15)
BTN_ON  = (255, 205,   0)
BTN_GLO = (255, 255, 140)
YELLOW  = (255, 222,   0)
ORANGE  = (255, 140,   0)
PRMPT   = ( 16,  16,  40)
PRMTX   = (255, 255, 170)

# ── States ────────────────────────────────────────────────────────────────────
ST_WAIT  = 0    # char 1 idle, waiting for player
ST_ORDER = 1    # player bubble: "Cheeseburger, please."
ST_SPK1  = 2    # char 1 → char 2: "Press cheeseburger"
ST_SPK2  = 3    # char 2 → char 3: "Press cheeseburger"
ST_PRESS = 4    # char 3 presses the till button
ST_DONE  = 5    # victory flash, then loop

# How many frames to stay in each auto-advancing state (at 30 fps)
STATE_DURATION = {ST_ORDER: 65, ST_SPK1: 95, ST_SPK2: 95, ST_PRESS: 85, ST_DONE: 110}


class CheeseburgerGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("Project Cheeseburger")
        self.canvas = pygame.Surface((IW, IH))
        self.clock  = pygame.time.Clock()

        # Fonts (rendered on 320×200 canvas → chunky when scaled ×3)
        self.f_sm = pygame.font.Font(None,  9)   # speech bubbles
        self.f_md = pygame.font.Font(None, 12)   # prompt / subtitles
        self.f_lg = pygame.font.Font(None, 18)   # title / done flash

        self.tick   = 0
        self.timer  = 0
        self.state  = ST_WAIT
        self.btn_on = False
        self.glow   = 0      # countdown for till-button glow effect

        # Bottom-centre of each character on the canvas
        self.c1 = (75,  148)
        self.c2 = (155, 148)
        self.c3 = (235, 148)

    # ── Main loop ─────────────────────────────────────────────────────────────
    def run(self):
        while True:
            self.clock.tick(FPS)
            self.tick  += 1
            self.timer += 1

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    if self.state == ST_WAIT and ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self._next()
                if ev.type == pygame.MOUSEBUTTONDOWN and self.state == ST_WAIT:
                    mx, my = ev.pos
                    ix, iy = mx // SCALE, my // SCALE
                    if 40 <= ix <= 280 and 171 <= iy <= 189:
                        self._next()

            if self.state in STATE_DURATION and self.timer >= STATE_DURATION[self.state]:
                self._next()

            if self.glow > 0:
                self.glow -= 1

            self._draw()

    def _next(self):
        self.state = ST_WAIT if self.state == ST_DONE else self.state + 1
        self.timer = 0
        if self.state == ST_PRESS:
            self.btn_on = True
            self.glow   = 55

    # ── Draw ──────────────────────────────────────────────────────────────────
    def _draw(self):
        c = self.canvas
        c.fill(SKY)

        # Wall and floor
        pygame.draw.rect(c, WALL_C,  (0,  78, IW, 70))
        pygame.draw.rect(c, FLOOR_C, (0, 148, IW, IH - 148))

        # Restaurant sign on wall
        sign = self.f_sm.render("* CHEESEBURGER'S *", False, YELLOW)
        c.blit(sign, ((IW - sign.get_width()) // 2, 10))

        # Characters (drawn before counter — counter will hide legs)
        idle = (self.tick // 15) % 2
        for idx, (cx, cy) in enumerate([(self.c1), (self.c2), (self.c3)]):
            talking  = (idx == 0 and self.state == ST_SPK1) or \
                       (idx == 1 and self.state == ST_SPK2)
            reaching = (idx == 2 and self.state in (ST_PRESS, ST_DONE))
            self._draw_char(c, cx, cy, SHIRTS[idx], idle, talking, reaching)

        # Counter surface (covers character legs — drawn on top)
        pygame.draw.rect(c, CNTR_T, (0, 138, IW,  10))
        pygame.draw.rect(c, CNTR_F, (0, 148, IW,   6))

        # Till register
        self._draw_till(c)

        # Speech bubbles
        if self.state == ST_ORDER:
            self._bubble(c, 5, 94, ["Cheesebur-", "ger, please."],
                         tail_x=self.c1[0] - 10)
        elif self.state == ST_SPK1:
            self._bubble(c, self.c1[0], 78, ["Press the", "cheeseburger!"],
                         tail_x=self.c1[0] + 5)
        elif self.state == ST_SPK2:
            self._bubble(c, self.c2[0], 78, ["Press the", "cheeseburger!"],
                         tail_x=self.c2[0] + 5)

        # Player prompt (only visible while waiting)
        if self.state == ST_WAIT:
            self._draw_prompt(c)

        # "DONE" flash
        if self.state == ST_DONE and (self.tick // 6) % 2 == 0:
            t1 = self.f_lg.render("CHEESEBURGER", False, YELLOW)
            t2 = self.f_md.render("PRESSED!", False, ORANGE)
            c.blit(t1, ((IW - t1.get_width()) // 2, 50))
            c.blit(t2, ((IW - t2.get_width()) // 2, 68))

        # Scale canvas → screen
        pygame.transform.scale(self.canvas, (W, H), self.screen)
        pygame.display.flip()

    # ── Character sprite ──────────────────────────────────────────────────────
    def _draw_char(self, c, x, y, shirt, idle_fr, talking, reaching):
        """
        Pixel-art character. (x, y) = bottom-centre on canvas.
        idle_fr = 0 or 1 for subtle idle sway.
        """
        # Legs (partially hidden by counter later)
        pygame.draw.rect(c, PANTS, (x - 5, y - 14, 4, 14))
        pygame.draw.rect(c, PANTS, (x + 1,  y - 14, 4, 14))
        pygame.draw.rect(c, SHOE,  (x - 6, y -  3, 5,  3))
        pygame.draw.rect(c, SHOE,  (x + 1,  y -  3, 5,  3))

        # Torso
        bt = y - 27
        pygame.draw.rect(c, shirt, (x - 6, bt,      12, 13))
        pygame.draw.rect(c, APRON, (x - 2, bt +  1,  4, 11))

        # Arms
        at = bt + 2
        if reaching:
            # Right arm extends toward the till button
            pulse = (self.tick // 5) % 2
            reach = 18 + pulse
            pygame.draw.rect(c, shirt, (x + 6,  at + 4,   reach, 4))
            pygame.draw.rect(c, SKIN,  (x + 6 + reach, at + 3, 4, 5))
        else:
            sw = 1 if idle_fr == 1 else 0
            pygame.draw.rect(c, shirt, (x - 10, at + sw,  4, 8))
            pygame.draw.rect(c, shirt, (x +  6, at - sw,  4, 8))

        # Head
        hx, hy = x - 5, y - 39
        pygame.draw.rect(c, SKIN,  (hx,     hy,      10, 11))
        pygame.draw.rect(c, HAIR,  (hx,     hy,      10,  3))
        pygame.draw.rect(c, HAIR,  (hx,     hy +  3,  2,  4))
        pygame.draw.rect(c, HAIR,  (hx + 8, hy +  3,  2,  4))
        # Eyes
        pygame.draw.rect(c, BLACK, (hx + 2, hy + 4, 2, 2))
        pygame.draw.rect(c, BLACK, (hx + 6, hy + 4, 2, 2))
        # Mouth (open on even talking frames)
        if talking and (self.tick // 6) % 2 == 0:
            pygame.draw.rect(c, SKIN_D, (hx + 2, hy + 7, 6, 3))
            pygame.draw.rect(c, BLACK,  (hx + 3, hy + 8, 4, 1))
        else:
            pygame.draw.rect(c, SKIN_D, (hx + 2, hy + 7, 6, 1))

    # ── Till register ─────────────────────────────────────────────────────────
    def _draw_till(self, c):
        tx, ty = 270, 138   # right-side, sits on counter surface

        # Body
        pygame.draw.rect(c, TILL_B, (tx - 30, ty - 40, 38, 40))
        # Screen
        pygame.draw.rect(c, TILL_S, (tx - 27, ty - 37, 24, 15))
        # Keypad
        pygame.draw.rect(c, (42, 45, 55), (tx - 27, ty - 20, 24, 14))
        for kx in range(3):
            for ky in range(2):
                pygame.draw.rect(c, (72, 78, 90),
                                 (tx - 25 + kx * 7, ty - 18 + ky * 5, 5, 3))

        # Tiny pixel burger on screen
        for row, col in enumerate([ORANGE, (138, 72, 22), ORANGE]):
            pygame.draw.rect(c, col, (tx - 16, ty - 33 + row * 3, 8, 2))

        # THE cheeseburger button (bottom-right of keypad)
        bx, by = tx - 4, ty - 8
        if self.btn_on:
            if self.glow > 0 and (self.glow // 5) % 2 == 0:
                pygame.draw.rect(c, BTN_GLO, (bx - 1, by - 1, 9, 7))
            pygame.draw.rect(c, BTN_ON, (bx, by, 7, 5))
        else:
            pygame.draw.rect(c, BTN_OFF, (bx, by, 7, 5))

    # ── Speech bubble ─────────────────────────────────────────────────────────
    def _bubble(self, c, x, y, lines, tail_x=None):
        pad, lh = 3, 9
        bw = max(self.f_sm.size(l)[0] for l in lines) + pad * 2
        bh = len(lines) * lh + pad * 2 - 1

        # Clamp to canvas
        x = max(2, min(x, IW - bw - 2))
        y = max(2, y)

        pygame.draw.rect(c, BUBBLE, (x,     y,  bw, bh))
        pygame.draw.rect(c, BLACK,  (x,     y,  bw, bh), 1)

        # Downward tail
        tx = max(x + 2, min(tail_x if tail_x else x + bw - 6, x + bw - 5))
        pygame.draw.rect(c, BUBBLE, (tx,     y + bh, 3, 3))
        pygame.draw.rect(c, BLACK,  (tx,     y + bh, 1, 3))
        pygame.draw.rect(c, BLACK,  (tx + 2, y + bh, 1, 3))

        for i, line in enumerate(lines):
            surf = self.f_sm.render(line, False, BLACK)
            c.blit(surf, (x + pad, y + pad + i * lh))

    # ── Player prompt button ──────────────────────────────────────────────────
    def _draw_prompt(self, c):
        px, py, pw, ph = 40, 171, 240, 18
        pulse = (math.sin(self.tick * 0.14) + 1) / 2
        bd = (int(220 * pulse + 60 * (1 - pulse)), int(150 * pulse), 0)

        pygame.draw.rect(c, PRMPT, (px, py, pw, ph))
        pygame.draw.rect(c, bd,    (px, py, pw, ph), 1)

        lbl = self.f_md.render("> Cheeseburger, please.", False, PRMTX)
        c.blit(lbl, (px + (pw - lbl.get_width())  // 2,
                     py + (ph - lbl.get_height()) // 2))


def main():
    CheeseburgerGame().run()


if __name__ == "__main__":
    main()
