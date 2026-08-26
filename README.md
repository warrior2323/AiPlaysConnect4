# AI Plays Connect 4 — Reinforcement Learning with DDQN

A Connect 4 AI agent trained using **Double Deep Q-Network (DDQN)** reinforcement learning through self-play. The agent learns to play Connect 4 by playing thousands of games, gradually improving its strategy.

## Project Structure

```
connect4/
├── main.py                  # Game loop, training loop, CLI
├── classes/
│   ├── __init__.py
│   ├── Players.py           # Player classes: Human, Bot, RLBot, RLBotDDQN
│   └── Piece.py             # Piece dataclass
├── imgs/
│   ├── board.png
│   ├── red_piece.png
│   └── yellow_piece.png
├── models/                  # Saved model checkpoints (auto-created)
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

### Prerequisites
- Python 3.8+

### Install Dependencies

```bash
pip install -r requirements.txt
```

For PyTorch with GPU support, follow [pytorch.org](https://pytorch.org/get-started/locally/) for your platform.

## Usage

### Human vs Random Bot (default)
```bash
python main.py
```

### Bot vs Bot
```bash
python main.py --p1 bot --p2 bot --epochs 100
```

### Train RLBot (basic Q-learning) vs Random Bot
```bash
python main.py --p1 RLbot --p2 bot --epochs 5000 --expr-dir rlbot_vs_bot
```

### Train RLBotDDQN (Double DQN) vs Random Bot
```bash
python main.py --p1 RLbotDDQN --p2 bot --epochs 5000 --expr-dir ddqn_vs_bot
```

### Self-Play Training (DDQN vs itself)
```bash
python main.py --p1 RLbotDDQN --p2 RLbotDDQN --epochs 5000 --self-play --expr-dir ddqn_selfplay
```

### Test a Saved Model
```bash
python main.py --p1 RLbotDDQN --p2 bot --epochs 100 --test-p1 models/ddqn_vs_bot/<experiment>/model.pth
```

## CLI Reference

| Argument | Default | Description |
|----------|---------|-------------|
| `--p1` | `player` | Player 1 type: `player`, `bot`, `RLbot`, `RLbotDDQN` |
| `--p2` | `bot` | Player 2 type: `player`, `bot`, `RLbot`, `RLbotDDQN` |
| `--epochs` | `1000` | Number of game epochs to run |
| `--self-play` | `False` | Enable self-play mode (RL agent trains against copy of itself) |
| `--expr-dir` | `base_sims` | Experiment directory name under `models/` |
| `--test-p1` | `None` | Path to saved model weights for Player 1 (enables test mode) |
| `--test-p2` | `None` | Path to saved model weights for Player 2 (enables test mode) |

## Architecture

### State Representation
The board (6×7) is represented as two separate binary arrays — one per player — stacked into a 2×6×7 tensor and flattened to 84 elements for the neural network input.

### Neural Network
```
Input (84) → Linear(150) → ReLU → Linear(100) → ReLU → Linear(7) → Q-values
```

### Player Types

| Type | Description |
|------|-------------|
| `player` | Human player (mouse clicks) |
| `bot` | Random bot (picks random valid column) |
| `RLbot` | Basic Deep Q-Learning agent (online training) |
| `RLbotDDQN` | Double DQN with experience replay and target network |

### Reward Structure

| Event | Reward |
|-------|--------|
| Win | +10 |
| Loss | -10 |
| Draw | +5 |
| Move | 0 |

### DDQN Hyperparameters

| Parameter | Value |
|-----------|-------|
| Learning Rate | 0.001 |
| Gamma (γ) | 0.9 |
| Epsilon Start | 0.5 |
| Epsilon Decay | 0.0007 (multiplicative) |
| Batch Size | 200 |
| Replay Buffer | 1,000 transitions |
| Target Sync | Every 200 moves |
| Early Stopping Patience | 200 steps |

## Training Output

During training, the Pygame window displays:
- Current win rates for both players
- Games played count
- P1's current minimum loss
- P1's loss steps (early stopping counter)
- P1's current epsilon (exploration rate)

After training completes, the following files are saved to `models/<expr-dir>/<experiment>/`:
- `model.pth` — trained model weights
- `losses.csv` — loss history
- `results.png` — loss and reward curves
- `avg_win_rates.png` — win rate progression
- `results_df.csv` — per-game results log
