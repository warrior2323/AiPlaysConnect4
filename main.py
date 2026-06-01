"""CONNECT 4: 
Game Rules:
- Players take turns placing checkers into grid (6x7)
- Game ends when one player has 4 checkers in a row.
"""
import os
import sys
import pygame
import pygame.freetype
import math
import numpy as np

from classes.Piece import Piece
from classes.Players import Human, Bot

pygame.init()
pygame.font.init()
FONT = pygame.font.SysFont('Comic Sans MS', 24)

BOARD_DIM = (7, 6) # columns, rows
BUFFER_PIXELS = 25
DISPLAY_DIM = (1200, 650)
DISPLAY = pygame.display.set_mode(DISPLAY_DIM)
CLOCK = pygame.time.Clock()

PIECE_IMGS = {-1: pygame.image.load('imgs/red_piece.png'), 1: pygame.image.load('imgs/yellow_piece.png')}
PIECE_DIM = (PIECE_IMGS[-1].get_width(), PIECE_IMGS[-1].get_height())
BOARD_IMG = pygame.image.load('imgs/board.png')

def main(p1_type='player', p2_type='bot', max_games=10):
    # SETUP & HELPER FUNCTIONS ======================================================
    SCORE_COUNTS = {-1: 0.0, 1: 0.0}
    WIN_RATES =    {-1: 0.0, 1: 0.0}
    games_played = 0

    def refresh_game():
        global BOARD_ARRAY
        global PIECE_ARRAYS
        global PLACED_PIECES
        global RESULT

        BOARD_ARRAY = np.zeros(tuple(reversed(BOARD_DIM)))
        PIECE_ARRAYS = {-1: np.zeros_like(BOARD_ARRAY), 1: np.zeros_like(BOARD_ARRAY)}
        PLACED_PIECES = []
        RESULT = None

    refresh_game()

    def render_scores():
        score_x = BUFFER_PIXELS + BOARD_DIM[0]*PIECE_DIM[0] + 50
        score_y = BUFFER_PIXELS
        DISPLAY.blit(FONT.render(f"P1 (Red): Win rate={WIN_RATES[-1]}", False, (0,0,0)), (score_x, score_y))
        DISPLAY.blit(FONT.render(f"P2 (Yellow): Win rate={WIN_RATES[1]}", False, (0,0,0)), (score_x, score_y*3))
        DISPLAY.blit(FONT.render(f"Games Played: {games_played}", False, (0,0,0)), (score_x, score_y*6))

    def render_board():
        DISPLAY.blit(BOARD_IMG, (0 ,0))

    def render_pieces():
        for piece in PLACED_PIECES:
            DISPLAY.blit(PIECE_IMGS[piece.turn], piece.coords)

    def check_connect_4_piece(connect_n: int, piece_array: np.ndarray, placed_coord) -> bool:
        """Determines if the placement of a new piece at @placed_coord results in connect 4."""
        crawl_axes = np.array([
            [1, 0], # vertical
            [0, 1], # horizontal
            [1, 1], # diagonal 1
            [-1, 1] # diagonal 2
        ])
        
        def coord_is_inbounds(coord, board) -> bool:
            return (0 <= coord[0] < board.shape[0]) and (0 <= coord[1] < board.shape[1])
        
        axes_sums = []
        for crawl_dir in crawl_axes:
            sum_dir = 1
            search_sides = [True, True] # left, right

            for n in range(connect_n-1):
                left = placed_coord - (n+1)*crawl_dir
                right = placed_coord + (n+1)*crawl_dir
                for i, side in enumerate([left, right]):
                    if search_sides[i] and coord_is_inbounds(side, piece_array):
                        if piece_array[tuple(side)] == 0:
                            search_sides[i] = False # cut the chain
                        else:
                            sum_dir += 1
                    else:
                        search_sides[i] = False
                if not any(search_sides):
                    break 
            axes_sums.append(sum_dir)
        
        return any([s >= connect_n for s in axes_sums])

    def place_piece(turn, col):
        """Places piece, updates boards, then assesses board and determines if connect 4 OR draw is found"""
        sum_col = sum(BOARD_ARRAY[:, col])
        is_legal_move = sum_col < BOARD_ARRAY.shape[0]
        if not is_legal_move:
            return f'win-illegal_{str(-turn)}'
        
        if sum_col == 0:
            y_row = BOARD_ARRAY.shape[0]-1
        else:
            y_row = BOARD_ARRAY[:, col].argmax()-1

        y_coord = (y_row*PIECE_DIM[0]) + BUFFER_PIXELS
        x_coord = col*PIECE_DIM[0] + 25
        piece = Piece(turn=turn, coords=(x_coord, y_coord))
        PLACED_PIECES.append(piece)
        
        BOARD_ARRAY[y_row, col] = 1
        PIECE_ARRAYS[turn][y_row, col] = 1

        connect_4 = check_connect_4_piece(4, PIECE_ARRAYS[turn], placed_coord=(y_row, col))
        board_full = (BOARD_ARRAY == 1).all()
        
        if connect_4:
            return f'win-connect4_{str(turn)}'
        elif board_full:
            return 'draw'
        return None

    # MAIN GAME LOOP ==============================================================
    global RESULT
    
    # Initialize the two players
# Initialize the two players
    player_classes = {'player': Human, 'bot': Bot}
    players = {
        -1: player_classes[p1_type](name=p1_type, turn=-1, test=False),
         1: player_classes[p2_type](name=p2_type, turn=1, test=False)
    }
    
    first_turn = -1
    curr_turn = first_turn
    curr_player = players[curr_turn]
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            # Human Turn (Mouse Click)
            if event.type == pygame.MOUSEBUTTONDOWN and curr_player.name == 'player' and RESULT is None:
                col = math.floor((event.pos[0] - BUFFER_PIXELS) / PIECE_DIM[0])
                if 0 <= col < 7:
                    if BOARD_ARRAY[0, col] == 0:
                        RESULT = place_piece(curr_turn, col)
                        curr_turn *= -1
                        curr_player = players[curr_turn]
                        
        # Bot Turn
        if 'bot' in curr_player.name and RESULT is None:
            # We pass the BOARD_ARRAY to the standard bot so it can find empty slots
            col = curr_player.move(BOARD_ARRAY)
            RESULT = place_piece(curr_turn, col)
            curr_turn *= -1
            curr_player = players[curr_turn]

        # Draw Graphics
        DISPLAY.fill("white")
        render_pieces()
        render_board()
        render_scores()
        pygame.display.flip()
        CLOCK.tick(60)

        # Game Over / Score Logging Logic
        if RESULT is not None:
            games_played += 1
            
            # Update scores based on who won
            if 'draw' in RESULT:
                SCORE_COUNTS[-1] += 0.5
                SCORE_COUNTS[1] += 0.5
            else:
                win_side = int(RESULT.split('_')[-1])
                SCORE_COUNTS[win_side] += 1.0
                
            WIN_RATES[-1] = round(SCORE_COUNTS[-1] / games_played, 2)
            WIN_RATES[1] = round(SCORE_COUNTS[1] / games_played, 2)

            # Wait 1.5 seconds before clearing the board so the player can see the winning piece
            pygame.time.delay(1500) 

            # Stop the program if we've reached the maximum number of games
            if games_played >= max_games:
                pygame.quit()
                sys.exit()

            # Reset board for the next game and swap who goes first
            refresh_game()
            first_turn *= -1
            curr_turn = first_turn
            curr_player = players[curr_turn]

if __name__=="__main__":
    # Play a 10-game match of Human vs Bot
    main(p1_type='player', p2_type='bot', max_games=10)