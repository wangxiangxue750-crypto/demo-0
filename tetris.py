#!/usr/bin/env python3
"""俄罗斯方块 - 使用 pygame 实现"""

import random
import sys

import pygame

# 游戏常量
COLS = 10
ROWS = 20
CELL_SIZE = 30
SIDEBAR_WIDTH = 180
WIDTH = COLS * CELL_SIZE + SIDEBAR_WIDTH
HEIGHT = ROWS * CELL_SIZE
FPS = 60

# 颜色 (R, G, B)
BLACK = (15, 15, 25)
GRID_COLOR = (35, 35, 50)
WHITE = (240, 240, 245)
GRAY = (100, 100, 120)
RED = (220, 60, 60)

# 七种方块形状，每个形状包含 4 个旋转状态
SHAPES = {
    "I": [
        [(0, 1), (1, 1), (2, 1), (3, 1)],
        [(2, 0), (2, 1), (2, 2), (2, 3)],
        [(0, 2), (1, 2), (2, 2), (3, 2)],
        [(1, 0), (1, 1), (1, 2), (1, 3)],
    ],
    "O": [
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
    ],
    "T": [
        [(1, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (1, 2)],
        [(1, 0), (0, 1), (1, 1), (1, 2)],
    ],
    "S": [
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(1, 0), (1, 1), (2, 1), (2, 2)],
        [(1, 1), (2, 1), (0, 2), (1, 2)],
        [(0, 0), (0, 1), (1, 1), (1, 2)],
    ],
    "Z": [
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        [(2, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (1, 2), (2, 2)],
        [(1, 0), (0, 1), (1, 1), (0, 2)],
    ],
    "J": [
        [(0, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (2, 2)],
        [(1, 0), (1, 1), (0, 2), (1, 2)],
    ],
    "L": [
        [(2, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        [(0, 1), (1, 1), (2, 1), (0, 2)],
        [(0, 0), (1, 0), (1, 1), (1, 2)],
    ],
}

SHAPE_COLORS = {
    "I": (0, 240, 240),
    "O": (240, 240, 0),
    "T": (180, 0, 240),
    "S": (0, 240, 0),
    "Z": (240, 0, 0),
    "J": (0, 0, 240),
    "L": (240, 160, 0),
}

# 消行得分
LINE_SCORES = {1: 100, 2: 300, 3: 500, 4: 800}


class Piece:
  """当前下落的方块"""

  def __init__(self, shape_name: str):
    self.name = shape_name
    self.rotation = 0
    self.x = COLS // 2 - 2
    self.y = 0
    self.color = SHAPE_COLORS[shape_name]

  @property
  def cells(self) -> list[tuple[int, int]]:
    return SHAPES[self.name][self.rotation]

  def rotated_cells(self, direction: int = 1) -> list[tuple[int, int]]:
    new_rotation = (self.rotation + direction) % 4
    return SHAPES[self.name][new_rotation]


class TetrisGame:
  def __init__(self):
    pygame.init()
    pygame.display.set_caption("俄罗斯方块")
    self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
    self.clock = pygame.time.Clock()
    self.font = pygame.font.SysFont("arial", 22)
    self.small_font = pygame.font.SysFont("arial", 16)
    self.reset()

  def reset(self):
    self.board: list[list[str | None]] = [[None] * COLS for _ in range(ROWS)]
    self.score = 0
    self.level = 1
    self.lines_cleared = 0
    self.game_over = False
    self.paused = False
    self.current = self._new_piece()
    self.next_piece_name = self._random_shape()
    self.fall_time = 0
    self.fall_speed = 500  # 毫秒

  def _random_shape(self) -> str:
    return random.choice(list(SHAPES.keys()))

  def _new_piece(self) -> Piece:
    name = self.next_piece_name if hasattr(self, "next_piece_name") else self._random_shape()
    self.next_piece_name = self._random_shape()
    piece = Piece(name)
    if not self._is_valid(piece.x, piece.y, piece.cells):
      self.game_over = True
    return piece

  def _is_valid(self, x: int, y: int, cells: list[tuple[int, int]]) -> bool:
    for cx, cy in cells:
      nx, ny = x + cx, y + cy
      if nx < 0 or nx >= COLS or ny >= ROWS:
        return False
      if ny >= 0 and self.board[ny][nx] is not None:
        return False
    return True

  def _lock_piece(self):
    for cx, cy in self.current.cells:
      nx, ny = self.current.x + cx, self.current.y + cy
      if 0 <= ny < ROWS:
        self.board[ny][nx] = self.current.name

    cleared = self._clear_lines()
    if cleared:
      self.lines_cleared += cleared
      self.score += LINE_SCORES.get(cleared, cleared * 100) * self.level
      self.level = self.lines_cleared // 10 + 1
      self.fall_speed = max(100, 500 - (self.level - 1) * 40)

    self.current = self._new_piece()

  def _clear_lines(self) -> int:
    new_board = [row for row in self.board if any(cell is None for cell in row)]
    cleared = ROWS - len(new_board)
    while len(new_board) < ROWS:
      new_board.insert(0, [None] * COLS)
    self.board = new_board
    return cleared

  def _move(self, dx: int, dy: int) -> bool:
    if self._is_valid(self.current.x + dx, self.current.y + dy, self.current.cells):
      self.current.x += dx
      self.current.y += dy
      return True
    return False

  def _rotate(self, direction: int = 1):
    new_cells = self.current.rotated_cells(direction)
    # 简单 wall kick：尝试原位置及左右偏移
    for kick in (0, -1, 1, -2, 2):
      if self._is_valid(self.current.x + kick, self.current.y, new_cells):
        self.current.x += kick
        self.current.rotation = (self.current.rotation + direction) % 4
        return

  def _hard_drop(self):
    while self._move(0, 1):
      self.score += 2
    self._lock_piece()

  def _ghost_y(self) -> int:
    ghost_y = self.current.y
    while self._is_valid(self.current.x, ghost_y + 1, self.current.cells):
      ghost_y += 1
    return ghost_y

  def handle_event(self, event: pygame.event.Event):
    if event.type == pygame.QUIT:
      pygame.quit()
      sys.exit()

    if event.type == pygame.KEYDOWN:
      if event.key == pygame.K_ESCAPE:
        pygame.quit()
        sys.exit()

      if self.game_over:
        if event.key == pygame.K_r:
          self.reset()
        return

      if event.key == pygame.K_p:
        self.paused = not self.paused
        return

      if self.paused:
        return

      if event.key in (pygame.K_LEFT, pygame.K_a):
        self._move(-1, 0)
      elif event.key in (pygame.K_RIGHT, pygame.K_d):
        self._move(1, 0)
      elif event.key in (pygame.K_DOWN, pygame.K_s):
        if self._move(0, 1):
          self.score += 1
      elif event.key in (pygame.K_UP, pygame.K_w):
        self._rotate(1)
      elif event.key == pygame.K_z:
        self._rotate(-1)
      elif event.key == pygame.K_SPACE:
        self._hard_drop()

  def update(self, dt: int):
    if self.game_over or self.paused:
      return

    self.fall_time += dt
    if self.fall_time >= self.fall_speed:
      self.fall_time = 0
      if not self._move(0, 1):
        self._lock_piece()

  def _draw_cell(self, x: int, y: int, color: tuple[int, int, int], alpha: int = 255):
    rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    surface.fill((*color, alpha))
    self.screen.blit(surface, rect.topleft)
    pygame.draw.rect(self.screen, WHITE, rect, 1)

  def _draw_board(self):
    # 网格背景
    for row in range(ROWS):
      for col in range(COLS):
        rect = pygame.Rect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(self.screen, GRID_COLOR, rect, 1)

    # 已固定的方块
    for row in range(ROWS):
      for col in range(COLS):
        name = self.board[row][col]
        if name:
          self._draw_cell(col, row, SHAPE_COLORS[name])

    if self.game_over:
      return

    # 幽灵方块（落点预览）
    ghost_y = self._ghost_y()
    for cx, cy in self.current.cells:
      self._draw_cell(self.current.x + cx, ghost_y + cy, self.current.color, alpha=60)

    # 当前方块
    for cx, cy in self.current.cells:
      nx, ny = self.current.x + cx, self.current.y + cy
      if ny >= 0:
        self._draw_cell(nx, ny, self.current.color)

  def _draw_next_piece(self):
    sidebar_x = COLS * CELL_SIZE + 20
    title = self.font.render("下一个", True, WHITE)
    self.screen.blit(title, (sidebar_x, 30))

    preview_cells = SHAPES[self.next_piece_name][0]
    color = SHAPE_COLORS[self.next_piece_name]
    offset_x = sidebar_x
    offset_y = 70
    for cx, cy in preview_cells:
      rect = pygame.Rect(offset_x + cx * 24, offset_y + cy * 24, 24, 24)
      pygame.draw.rect(self.screen, color, rect)
      pygame.draw.rect(self.screen, WHITE, rect, 1)

  def _draw_sidebar(self):
    sidebar_x = COLS * CELL_SIZE + 20
    pygame.draw.line(
      self.screen, GRAY, (COLS * CELL_SIZE, 0), (COLS * CELL_SIZE, HEIGHT), 2
    )

    self._draw_next_piece()

    info_y = 180
    infos = [
      f"得分: {self.score}",
      f"等级: {self.level}",
      f"消行: {self.lines_cleared}",
    ]
    for i, text in enumerate(infos):
      surface = self.font.render(text, True, WHITE)
      self.screen.blit(surface, (sidebar_x, info_y + i * 35))

    controls = [
      "操作说明:",
      "← → 移动",
      "↑ 旋转",
      "↓ 加速下落",
      "空格 硬降",
      "P 暂停",
      "R 重新开始",
      "ESC 退出",
    ]
    for i, text in enumerate(controls):
      color = WHITE if i == 0 else GRAY
      font = self.font if i == 0 else self.small_font
      surface = font.render(text, True, color)
      self.screen.blit(surface, (sidebar_x, 320 + i * 22))

  def _draw_overlay(self, message: str, sub_message: str = ""):
    overlay = pygame.Surface((COLS * CELL_SIZE, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    self.screen.blit(overlay, (0, 0))

    text = self.font.render(message, True, WHITE)
    text_rect = text.get_rect(center=(COLS * CELL_SIZE // 2, HEIGHT // 2 - 20))
    self.screen.blit(text, text_rect)

    if sub_message:
      sub = self.small_font.render(sub_message, True, GRAY)
      sub_rect = sub.get_rect(center=(COLS * CELL_SIZE // 2, HEIGHT // 2 + 20))
      self.screen.blit(sub, sub_rect)

  def draw(self):
    self.screen.fill(BLACK)
    self._draw_board()
    self._draw_sidebar()

    if self.paused and not self.game_over:
      self._draw_overlay("已暂停", "按 P 继续")
    elif self.game_over:
      self._draw_overlay("游戏结束", "按 R 重新开始")

    pygame.display.flip()

  def run(self):
    while True:
      dt = self.clock.tick(FPS)
      for event in pygame.event.get():
        self.handle_event(event)
      self.update(dt)
      self.draw()


def main():
  game = TetrisGame()
  game.run()


if __name__ == "__main__":
  main()
