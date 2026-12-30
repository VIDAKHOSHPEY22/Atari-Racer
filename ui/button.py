import pygame as pg
from core.settings import WHITE, WIDTH, HEIGHT


class Button:
    _shadow_cache = {}
    _glow_cache = {}
    _MAX_CACHE = 32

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

    @classmethod
    def _get_shadow(cls, size):
        if size not in cls._shadow_cache:
            if len(cls._shadow_cache) >= cls._MAX_CACHE:
                cls._shadow_cache.pop(next(iter(cls._shadow_cache)))
            surf = pg.Surface(size, pg.SRCALPHA)
            pg.draw.rect(surf, (0, 0, 0, 115), surf.get_rect(), border_radius=10)
            cls._shadow_cache[size] = surf
        return cls._shadow_cache[size]

    @classmethod
    def _get_glow(cls, size, color):
        key = (size, color)
        if key not in cls._glow_cache:
            if len(cls._glow_cache) >= cls._MAX_CACHE:
                cls._glow_cache.pop(next(iter(cls._glow_cache)))
            surf = pg.Surface((size[0] + 14, size[1] + 14), pg.SRCALPHA)
            pg.draw.rect(surf, (*color, 65), surf.get_rect(), border_radius=13)
            cls._glow_cache[key] = surf
        return cls._glow_cache[key]

    def _get_text(self, font, color):
        key = (id(font), self.text, color)
        if key not in self._text_cache:
            if len(self._text_cache) >= self._max_cache:
                self._text_cache.pop(next(iter(self._text_cache)))
            self._text_cache[key] = font.render(self.text, True, color)
        return self._text_cache[key]

    def draw(self, surface, font):
        mouse_pos = self._window_to_logical(pg.mouse.get_pos())
        hovered = self.enabled and self.rect.collidepoint(mouse_pos)

        if not self.enabled:
            color = self.disabled_color
        elif hovered:
            color = self.hover_color
        else:
            color = self.base_color

        size = self.rect.size
        surface.blit(self._get_shadow(size), (self.rect.x, self.rect.y + 4))

        if hovered:
            surface.blit(self._get_glow(size, color), (self.rect.x - 7, self.rect.y - 7))

        pg.draw.rect(surface, color, self.rect, border_radius=9)
        border_color = (255, 255, 255) if self.enabled else (115, 115, 115)
        pg.draw.rect(surface, border_color, self.rect, width=2, border_radius=9)

        text_color = WHITE if self.enabled else (165, 165, 165)
        text_surface = self._get_text(font, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)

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
        return self.enabled and self.rect.collidepoint(pos)
