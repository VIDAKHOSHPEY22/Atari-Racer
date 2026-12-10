import pygame as pg
from core.settings import WHITE, WIDTH, HEIGHT


class Button:
    """A reusable button drawn on the 800x600 logical game canvas."""

    def __init__(self, x, y, w, h, text, color=None):
        self.rect = pg.Rect(x, y, w, h)
        self.text = text
        self.base_color = color or (45, 165, 75)
        self.hover_color = tuple(min(channel + 35, 255) for channel in self.base_color)
        self.disabled_color = (58, 62, 70)
        self.enabled = True
        self._text_cache = {}
        self._max_cache = 24

    @staticmethod
    def _window_to_logical(pos):
        """Convert physical window coordinates to logical canvas coordinates."""
        display = pg.display.get_surface()
        if display is None:
            return int(pos[0]), int(pos[1])

        sw, sh = display.get_size()
        scale = min(sw / WIDTH, sh / HEIGHT)
        if scale <= 0:
            return -1, -1

        offset_x = (sw - WIDTH * scale) / 2
        offset_y = (sh - HEIGHT * scale) / 2
        x = (pos[0] - offset_x) / scale
        y = (pos[1] - offset_y) / scale

        if x < 0 or y < 0 or x >= WIDTH or y >= HEIGHT:
            return -1, -1
        return int(x), int(y)

    def _get_text(self, font, color):
        key = (id(font), self.text, color)
        if key not in self._text_cache:
            if len(self._text_cache) >= self._max_cache:
                self._text_cache.pop(next(iter(self._text_cache)))
            self._text_cache[key] = font.render(self.text, True, color)
        return self._text_cache[key]

    def draw(self, surface, font):
        # The game renders on a logical canvas; the mouse is reported in
        # physical window coordinates, so convert it before testing hover.
        mouse_pos = self._window_to_logical(pg.mouse.get_pos())
        hovered = self.enabled and self.rect.collidepoint(mouse_pos)

        if not self.enabled:
            color = self.disabled_color
        elif hovered:
            color = self.hover_color
        else:
            color = self.base_color

        # Soft shadow.
        shadow_rect = self.rect.move(0, 4)
        pg.draw.rect(
            surface, (0, 0, 0, 115), shadow_rect,
            border_radius=10
        )

        # Hover glow.
        if hovered:
            glow = pg.Surface(
                (self.rect.width + 14, self.rect.height + 14),
                pg.SRCALPHA
            )
            pg.draw.rect(
                glow, (*color, 65), glow.get_rect(),
                border_radius=13
            )
            surface.blit(glow, (self.rect.x - 7, self.rect.y - 7))

        # Main button body and outline.
        pg.draw.rect(surface, color, self.rect, border_radius=9)
        border_color = (255, 255, 255) if self.enabled else (115, 115, 115)
        pg.draw.rect(
            surface, border_color, self.rect, width=2,
            border_radius=9
        )

        # A subtle top highlight makes the button read as a button,
        # rather than plain text on the overlay.
        highlight = pg.Rect(
            self.rect.x + 5, self.rect.y + 4,
            max(0, self.rect.width - 10), 2
        )
        if highlight.width > 0:
            pg.draw.rect(surface, (255, 255, 255, 90), highlight)

        text_color = WHITE if self.enabled else (165, 165, 165)
        text_surface = self._get_text(font, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)

        # Keep long labels inside narrow buttons.
        if text_rect.width > self.rect.width - 14:
            scale = (self.rect.width - 14) / max(1, text_rect.width)
            new_size = (
                max(1, int(text_surface.get_width() * scale)),
                max(1, int(text_surface.get_height() * scale))
            )
            text_surface = pg.transform.smoothscale(text_surface, new_size)
            text_rect = text_surface.get_rect(center=self.rect.center)

        surface.blit(text_surface, text_rect)

    def clicked(self, pos):
        """pos must be in logical-canvas coordinates (Game converts events)."""
        return self.enabled and self.rect.collidepoint(pos)
