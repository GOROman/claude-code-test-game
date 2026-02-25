#!/usr/bin/env python3
"""
Space Invaders - ターミナルで遊べるシューティングゲーム

操作:
    A/D または 矢印キー: 左右移動
    スペース: 弾を発射
    Q: 終了

必要: pip install keyboard (Linux/macOSではsudo必要な場合あり)
"""

import os
import sys
import time
import random
import threading
from dataclasses import dataclass, field


# =============================================================================
# ゲーム設定
# =============================================================================
WIDTH = 40
HEIGHT = 20
PLAYER_CHAR = "▲"
ENEMY_CHARS = ["👾", "👽", "🛸"]
BULLET_CHAR = "│"
ENEMY_BULLET_CHAR = "•"


@dataclass
class Player:
    x: int = WIDTH // 2
    y: int = HEIGHT - 2
    lives: int = 3
    score: int = 0


@dataclass
class Bullet:
    x: int
    y: int
    direction: int = -1  # -1: 上, 1: 下


@dataclass
class Enemy:
    x: int
    y: int
    char: str = "👾"
    points: int = 10


@dataclass
class Game:
    player: Player = field(default_factory=Player)
    bullets: list = field(default_factory=list)
    enemy_bullets: list = field(default_factory=list)
    enemies: list = field(default_factory=list)
    running: bool = True
    game_over: bool = False
    win: bool = False
    level: int = 1
    enemy_direction: int = 1
    last_enemy_move: float = 0
    enemy_move_interval: float = 0.5


def clear_screen():
    """画面クリア"""
    os.system('cls' if os.name == 'nt' else 'clear')


def create_enemies(level: int) -> list:
    """敵を生成"""
    enemies = []
    rows = min(3 + level // 2, 5)
    cols = min(6 + level, 10)

    for row in range(rows):
        for col in range(cols):
            x = 3 + col * 3
            y = 2 + row * 2
            if x < WIDTH - 3:
                char = random.choice(ENEMY_CHARS)
                points = (rows - row) * 10
                enemies.append(Enemy(x=x, y=y, char=char, points=points))

    return enemies


def render(game: Game) -> str:
    """ゲーム画面を描画"""
    # 空のグリッドを作成
    grid = [[" " for _ in range(WIDTH)] for _ in range(HEIGHT)]

    # 境界線
    for x in range(WIDTH):
        grid[0][x] = "═"
        grid[HEIGHT-1][x] = "═"
    for y in range(HEIGHT):
        grid[y][0] = "║"
        grid[y][WIDTH-1] = "║"
    grid[0][0] = "╔"
    grid[0][WIDTH-1] = "╗"
    grid[HEIGHT-1][0] = "╚"
    grid[HEIGHT-1][WIDTH-1] = "╝"

    # 敵を描画
    for enemy in game.enemies:
        if 0 < enemy.x < WIDTH-1 and 0 < enemy.y < HEIGHT-1:
            grid[enemy.y][enemy.x] = enemy.char[0] if len(enemy.char) > 1 else enemy.char

    # 弾を描画
    for bullet in game.bullets:
        if 0 < bullet.x < WIDTH-1 and 0 < bullet.y < HEIGHT-1:
            grid[bullet.y][bullet.x] = BULLET_CHAR

    # 敵の弾を描画
    for bullet in game.enemy_bullets:
        if 0 < bullet.x < WIDTH-1 and 0 < bullet.y < HEIGHT-1:
            grid[bullet.y][bullet.x] = ENEMY_BULLET_CHAR

    # プレイヤーを描画
    if 0 < game.player.x < WIDTH-1:
        grid[game.player.y][game.player.x] = PLAYER_CHAR

    # グリッドを文字列に変換
    screen = "\n".join("".join(row) for row in grid)

    # ステータスバー
    status = f"\n Score: {game.player.score:06d}  Lives: {'♥' * game.player.lives}  Level: {game.level}"
    controls = "\n [A/D] Move  [SPACE] Shoot  [Q] Quit"

    return screen + status + controls


def move_player(game: Game, direction: int):
    """プレイヤーを移動"""
    new_x = game.player.x + direction
    if 1 < new_x < WIDTH - 2:
        game.player.x = new_x


def shoot(game: Game):
    """弾を発射"""
    if len(game.bullets) < 3:  # 同時に3発まで
        game.bullets.append(Bullet(x=game.player.x, y=game.player.y - 1))


def enemy_shoot(game: Game):
    """敵が弾を発射"""
    if game.enemies and random.random() < 0.02:
        enemy = random.choice(game.enemies)
        game.enemy_bullets.append(Bullet(x=enemy.x, y=enemy.y + 1, direction=1))


def update_bullets(game: Game):
    """弾を更新"""
    # プレイヤーの弾
    new_bullets = []
    for bullet in game.bullets:
        bullet.y += bullet.direction
        if 0 < bullet.y < HEIGHT - 1:
            new_bullets.append(bullet)
    game.bullets = new_bullets

    # 敵の弾
    new_enemy_bullets = []
    for bullet in game.enemy_bullets:
        bullet.y += bullet.direction
        if 0 < bullet.y < HEIGHT - 1:
            new_enemy_bullets.append(bullet)
    game.enemy_bullets = new_enemy_bullets


def check_collisions(game: Game):
    """衝突判定"""
    # 弾と敵の衝突
    bullets_to_remove = []
    enemies_to_remove = []

    for bullet in game.bullets:
        for enemy in game.enemies:
            if bullet.x == enemy.x and bullet.y == enemy.y:
                bullets_to_remove.append(bullet)
                enemies_to_remove.append(enemy)
                game.player.score += enemy.points

    for bullet in bullets_to_remove:
        if bullet in game.bullets:
            game.bullets.remove(bullet)

    for enemy in enemies_to_remove:
        if enemy in game.enemies:
            game.enemies.remove(enemy)

    # 敵の弾とプレイヤーの衝突
    for bullet in game.enemy_bullets[:]:
        if bullet.x == game.player.x and bullet.y == game.player.y:
            game.enemy_bullets.remove(bullet)
            game.player.lives -= 1
            if game.player.lives <= 0:
                game.game_over = True


def move_enemies(game: Game):
    """敵を移動"""
    current_time = time.time()
    if current_time - game.last_enemy_move < game.enemy_move_interval:
        return

    game.last_enemy_move = current_time

    # 端に到達したか確認
    hit_edge = False
    for enemy in game.enemies:
        if enemy.x <= 2 and game.enemy_direction == -1:
            hit_edge = True
            break
        if enemy.x >= WIDTH - 3 and game.enemy_direction == 1:
            hit_edge = True
            break

    if hit_edge:
        game.enemy_direction *= -1
        for enemy in game.enemies:
            enemy.y += 1
            if enemy.y >= game.player.y:
                game.game_over = True
    else:
        for enemy in game.enemies:
            enemy.x += game.enemy_direction


def next_level(game: Game):
    """次のレベルへ"""
    game.level += 1
    game.enemies = create_enemies(game.level)
    game.enemy_move_interval = max(0.1, 0.5 - game.level * 0.05)
    game.bullets.clear()
    game.enemy_bullets.clear()


def game_loop_simple(game: Game):
    """シンプルなゲームループ（キーボードライブラリなし）"""
    import select
    import tty
    import termios

    old_settings = termios.tcgetattr(sys.stdin)

    try:
        tty.setcbreak(sys.stdin.fileno())

        while game.running and not game.game_over:
            # 入力チェック
            if select.select([sys.stdin], [], [], 0.05)[0]:
                key = sys.stdin.read(1)
                if key == 'q' or key == 'Q':
                    game.running = False
                elif key == 'a' or key == 'A':
                    move_player(game, -1)
                elif key == 'd' or key == 'D':
                    move_player(game, 1)
                elif key == ' ':
                    shoot(game)
                elif key == '\x1b':  # エスケープシーケンス（矢印キー）
                    if select.select([sys.stdin], [], [], 0.01)[0]:
                        sys.stdin.read(1)  # '['
                        if select.select([sys.stdin], [], [], 0.01)[0]:
                            arrow = sys.stdin.read(1)
                            if arrow == 'D':  # 左矢印
                                move_player(game, -1)
                            elif arrow == 'C':  # 右矢印
                                move_player(game, 1)

            # ゲーム状態を更新
            update_bullets(game)
            move_enemies(game)
            enemy_shoot(game)
            check_collisions(game)

            # 敵を全滅させたら次のレベル
            if not game.enemies:
                next_level(game)

            # 描画
            clear_screen()
            print(render(game))

            time.sleep(0.05)

    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)


def main():
    """メイン関数"""
    clear_screen()

    print("""
    ╔═══════════════════════════════════════╗
    ║       🚀 SPACE INVADERS 🚀            ║
    ║                                       ║
    ║   操作:                               ║
    ║     A/D or ←/→ : 左右移動             ║
    ║     SPACE      : 弾を発射             ║
    ║     Q          : 終了                 ║
    ║                                       ║
    ║   Press ENTER to start...             ║
    ╚═══════════════════════════════════════╝
    """)

    input()

    game = Game()
    game.enemies = create_enemies(game.level)

    try:
        game_loop_simple(game)
    except KeyboardInterrupt:
        pass

    clear_screen()

    if game.game_over:
        print(f"""
    ╔═══════════════════════════════════════╗
    ║           💀 GAME OVER 💀             ║
    ║                                       ║
    ║   Final Score: {game.player.score:06d}                 ║
    ║   Level Reached: {game.level}                      ║
    ║                                       ║
    ╚═══════════════════════════════════════╝
        """)
    elif not game.running:
        print(f"""
    ╔═══════════════════════════════════════╗
    ║         👋 See you again! 👋          ║
    ║                                       ║
    ║   Score: {game.player.score:06d}                      ║
    ║   Level: {game.level}                              ║
    ║                                       ║
    ╚═══════════════════════════════════════╝
        """)


if __name__ == "__main__":
    main()
