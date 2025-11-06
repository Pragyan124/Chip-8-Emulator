import pygame
from chip8 import Chip8
from display import Display

# --- KEYBOARD MAPPING ---
# CHIP-8 key layout:
# 1 2 3 C
# 4 5 6 D
# 7 8 9 E
# A 0 B F
#
# Mapped to your keyboard like this:
# 1 2 3 4
# Q W E R
# A S D F
# Z X C V

KEY_MAP = {
    pygame.K_1: 0x1,
    pygame.K_2: 0x2,
    pygame.K_3: 0x3,
    pygame.K_4: 0xC,
    pygame.K_q: 0x4,
    pygame.K_w: 0x5,
    pygame.K_e: 0x6,
    pygame.K_r: 0xD,
    pygame.K_a: 0x7,
    pygame.K_s: 0x8,
    pygame.K_d: 0x9,
    pygame.K_f: 0xE,
    pygame.K_z: 0xA,
    pygame.K_x: 0x0,
    pygame.K_c: 0xB,
    pygame.K_v: 0xF
}

# --- INITIALIZATION ---
pygame.init()
pygame.display.set_caption("CHIP-8")
clock = pygame.time.Clock()

# Load emulator and display
chip8 = Chip8()
chip8.load_rom("roms/Connect 4 [David Winter].ch8")   # 👈 Change ROM path here
display = Display(scale=15)

running = True
while running:
    # --- Handle Events ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key in KEY_MAP:
                chip8.keys[KEY_MAP[event.key]] = 1
            elif event.key == pygame.K_ESCAPE:
                running = False
        elif event.type == pygame.KEYUP:
            if event.key in KEY_MAP:
                chip8.keys[KEY_MAP[event.key]] = 0

    # --- Emulate One CPU Cycle ---
    chip8.cycle()

    # --- Draw if Flagged ---
    if chip8.draw_flag:
        display.update(chip8.get_display())
        chip8.draw_flag = False

    # --- Timing Control (controls speed) ---
    clock.tick(500)  # emulate 500 Hz for smoother visuals

pygame.quit()
print("✅ Emulator closed.")
