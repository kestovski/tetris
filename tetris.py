import pygame
import random


pygame.init()
pygame.font.init()
WIDTH, HEIGHT = 300, 600
BLOCK_SIZE = 30
GRID_WIDTH = WIDTH // BLOCK_SIZE  
GRID_HEIGHT = HEIGHT // BLOCK_SIZE  
FPS=30
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
CYAN = (0, 255, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
ORANGE = (255, 165, 0)

SHAPES = [
    [[1, 1, 1, 1]],  
    [[1, 1], [1, 1]],  
    [[0, 1, 0], [1, 1, 1]], 
    [[1, 0, 0], [1, 1, 1]],  
    [[0, 0, 1], [1, 1, 1]],  
    [[0, 1, 1], [1, 1, 0]],  
    [[1, 1, 0], [0, 1, 1]]   
]

SHAPES_COLORS = [CYAN, YELLOW, PURPLE, ORANGE, BLUE, GREEN, RED]

class Tetris:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("tetris")
        self.clock = pygame.time.Clock()
        self.grid = [[0] * GRID_WIDTH for _ in range(GRID_HEIGHT)]
        self.score = 0
        self.level = 1
        self.lines_cleared_total = 0
        self.game_over = False
        self.new_piece()

    def new_piece(self):
        self.current_shape = random.choice(SHAPES)
        self.current_color = SHAPES_COLORS[SHAPES.index(self.current_shape)]
        self.current_x = GRID_WIDTH // 2 - len(self.current_shape[0]) // 2
        self.current_y = 0

        if self.collision():
            self.game_over = True

    def collision(self):
        for y, row in enumerate(self.current_shape):
            for x, cell in enumerate(row):
                if cell:
                    grid_x = self.current_x + x
                    grid_y = self.current_y + y
                    if (grid_x < 0 or grid_x >= GRID_WIDTH or 
                        grid_y >= GRID_HEIGHT or 
                        (grid_y >= 0 and self.grid[grid_y][grid_x])):
                        return True
        return False

    def merge(self):
        for y, row in enumerate(self.current_shape):
            for x, cell in enumerate(row):
                if cell:
                    self.grid[self.current_y + y][self.current_x + x] = self.current_color
        self.clear_lines()
        self.new_piece()

    def clear_lines(self):
        lines_cleared = 0
        y = GRID_HEIGHT - 1
        while y >= 0:
            if all(self.grid[y]):
                del self.grid[y]
                self.grid.insert(0, [0] * GRID_WIDTH)
                lines_cleared += 1
            else:
                y -= 1
        
        if lines_cleared:
            self.score += [0, 100, 300, 500, 800][lines_cleared]
            self.lines_cleared_total += lines_cleared
            new_level = self.lines_cleared_total // 10 + 1
            if new_level > self.level:
                self.level = new_level

    def move(self, dx, dy):
        self.current_x += dx
        self.current_y += dy
        if self.collision():
            self.current_x -= dx
            self.current_y -= dy
            if dy > 0:
                self.merge()
            return False
        return True

    def hard_drop(self):
        """Мгновенное падение фигуры без начисления очков"""
        while self.move(0, 1):
            pass

    def rotate(self):
        old_shape = self.current_shape
        self.current_shape = [list(row) for row in zip(*self.current_shape[::-1])]
        if self.collision():
            self.current_shape = old_shape

    def reset(self):
        self.grid = [[0] * GRID_WIDTH for _ in range(GRID_HEIGHT)]
        self.score = 0
        self.game_over = False
        self.new_piece()

    def draw(self):
        self.screen.fill(BLACK)
        
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x]:
                    pygame.draw.rect(self.screen, self.grid[y][x], 
                                   (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE-1, BLOCK_SIZE-1))
        
        for y, row in enumerate(self.current_shape):
            for x, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(self.screen, self.current_color,
                                   ((self.current_x + x) * BLOCK_SIZE, 
                                    (self.current_y + y) * BLOCK_SIZE, 
                                    BLOCK_SIZE-1, BLOCK_SIZE-1))
        font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        level_text = font.render(f"Level: {self.level}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(level_text, (10, 50))
        
        pygame.display.flip()

    def run(self):
        fall_time = 0
        
        while not self.game_over:
            fall_speed = max(50, 500 - (self.level - 1) * 50)
            
            fall_time += self.clock.tick(FPS)
            
            if fall_time >= fall_speed:
                self.move(0, 1)
                fall_time = 0
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.game_over = True
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        self.move(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        self.move(1, 0)
                    elif event.key == pygame.K_DOWN:
                        self.move(0, 1)
                    elif event.key == pygame.K_UP:
                        self.rotate()
                    elif event.key == pygame.K_SPACE:
                        self.hard_drop()
                    elif event.key == pygame.K_r:
                        self.reset()
            
            self.draw()
        
        font = pygame.font.Font(None, 48)
        game_over_text = font.render("GAME OVER", True, WHITE)
        final_score_text = font.render(f"Final Score: {self.score}", True, WHITE)
        restart_text = font.render("PRESS R", True, WHITE)
        game_over_rect = game_over_text.get_rect()
        final_score_rect = final_score_text.get_rect()
        restart_rect = restart_text.get_rect()
        
        center_x = WIDTH // 2
        game_over_y = HEIGHT // 2 - 80
        final_score_y = HEIGHT // 2 - 20
        restart_y = HEIGHT // 2 + 40
        
        self.screen.blit(game_over_text, (center_x - game_over_rect.width // 2, game_over_y))
        self.screen.blit(final_score_text, (center_x - final_score_rect.width // 2, final_score_y))
        self.screen.blit(restart_text, (center_x - restart_rect.width // 2, restart_y))
        pygame.display.flip()
        
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    waiting = False
                    self.game_over = True
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.reset()
                    waiting = False
                    self.run()
        
        pygame.quit()

if __name__ == "__main__":
    game = Tetris()
    game.run()