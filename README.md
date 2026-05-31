# Camouflage — Genetic Algorithm Simulator

An interactive Python visualization that demonstrates how **genetic algorithms** can evolve colored circles to match a target color, simulating natural camouflage adaptation.

## Overview

This project showcases the core mechanics of evolutionary computation:
- **Selection** — Tournament selection picks the fittest parents
- **Crossover** — Genetic material (RGB channels) is mixed from two parents
- **Mutation** — Random variations are introduced for diversity
- **Elitism** — The best individual always survives to the next generation

Watch 25 colored circles gradually shift to blend with the background, achieving the camouflage effect in real-time.

## Algorithm Parameters

| Parameter | Value | Meaning |
|-----------|-------|---------|
| **Population Size** | 25 | Number of individuals (circles) per generation |
| **Generations** | 100 | Maximum evolutionary cycles |
| **Mutation Rate** | 0.01 | 1% chance per color channel mutates each generation |
| **Mutation Intensity** | 0.001 | Mutation strength scaled to ±25 color units |

## How It Works

1. **Initialization**: 25 random RGB colors are created
2. **Evaluation**: Each color's fitness is calculated (distance to target color)
3. **Selection**: Tournament selection picks two parents (best of 3 random candidates)
4. **Crossover**: RGB channels are randomly inherited from either parent
5. **Mutation**: Each channel has 1% chance of random variation (±25 units)
6. **Repeat**: New generation replaces the old; process repeats until convergence

## Fitness Function

Fitness is the inverse of color distance in RGB space:

```
distance = √((R₁-R₂)² + (G₁-G₂)² + (B₁-B₂)²)
fitness = 1.0 - (distance / max_distance)
```

Where:
- `1.0` = exact color match (perfect camouflage)
- `0.0` = opposite color

## Installation

### Requirements
- Python 3.8+
- pygame

### Setup

```bash
pip install -r requirements.txt
```

Or install pygame directly:
```bash
pip install pygame==2.6.1
```

## Running

```bash
python main.py
```

## UI Controls

| Key | Action |
|-----|--------|
| **SPACE** | Pause / Resume evolution |
| **R** | Randomize target color and restart |
| **ESC** | Quit application |

## Visual Layout

### Left Panel (600×600)
- **Background**: Target color (what circles are trying to match)
- **Circles**: 5×5 grid of individuals showing their current RGB colors
- Each circle's color represents one individual's "genes"

### Right Panel (320×600)
- **Generation Counter**: Current generation / max generations
- **Fitness Metrics**: Best, Average, and Worst fitness values
- **Color Swatches**: Target color and best individual color
- **History Graph**: Real-time plot of best fitness over generations
- **Controls**: Keyboard shortcuts reference

## Example Scenario

Starting state:
```
Generation 0: Circles are random colors (red, blue, yellow, etc.)
Target: Forest green (34, 139, 34)
```

After ~50 generations:
```
Most circles have shifted toward greenish tones
Best fitness: 0.7+
```

After ~100 generations:
```
Circles blend almost perfectly with the green background
Best fitness: 0.95+
```

The camouflage effect is visually apparent — the circles "disappear" into the background.

## Project Structure

```
AI_Camouflage/
├── main.py              # Main executable
├── requirements.txt     # Dependencies
└── README.md           # This file
```

## Key Functions

| Function | Purpose |
|----------|---------|
| `fitness(color, target)` | Calculate how close a color is to the target |
| `random_color()` | Generate random RGB tuple |
| `init_population()` | Create 25 random individuals |
| `tournament_select()` | Select fittest from k random candidates |
| `crossover(p1, p2)` | Mix two parents' genes |
| `mutate(color)` | Introduce random variation |
| `next_generation()` | Create new population via selection, crossover, mutation |

## Learning Concepts

This project demonstrates:
- **Genetic Algorithms**: Evolution of solutions through selection pressure
- **Fitness Functions**: Quantifying how well a solution meets the goal
- **Population Dynamics**: How diversity affects convergence
- **Color Space**: RGB representation and distance metrics
- **Pygame Basics**: Event handling, drawing, animation loops

## Extensions & Ideas

- Change the fitness function (e.g., match gradients, shapes)
- Increase population size for faster convergence
- Implement different crossover strategies
- Add elitist vs. generational GA comparison
- Track genetic diversity metrics
- Allow multi-target colors simultaneously

## Performance Notes

- At `FPS = 8`, 100 generations take ~12.5 seconds
- With 25 individuals × 3 genes, fitness evaluations are fast
- Suitable for educational / visualization purposes
- Scales poorly beyond ~1000 individuals or complex fitness functions

## License

Educational project — free to modify and use.

## Author

Created as a genetic algorithm visualization and camouflage simulation study.
