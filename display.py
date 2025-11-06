import pygame

class Display:
    def __init__(self, scale=10):
        pygame.init()
        self.scale = scale
        self.screen = pygame.display.set_mode((64 * scale, 32 * scale))
        pygame.display.set_caption("CHIP-8")

    def update(self, framebuffer):
        for y in range(32):
            for x in range(64):
                color = (255,255,255) if framebuffer[y][x] else(0,0,0)
                pygame.draw.rect(
                    self.screen,
                    color,
                    (x * self.scale, y * self.scale, self.scale, self.scale),
                )
            pygame.display.flip()