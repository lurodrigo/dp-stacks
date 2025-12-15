# Fence Painting Optimization

A dynamic programming solution for finding the minimum number of strokes needed to paint a sequence of fence stacks using horizontal and vertical strokes.

## Problem Description

Given a sequence of fence stacks with heights `hs[i]`, find the optimal sequence of painting strokes that covers all blocks with the minimum number of strokes. Each stroke can be either:
- **Horizontal (H)**: Paints a horizontal line at a specific height across multiple fences
- **Vertical (V)**: Paints a vertical line at a specific fence position from bottom to top

## Algorithm

The solution uses dynamic programming with a 3D table `t[i][j][h]` representing the minimum cost to paint fences from index `i` to `j` starting at height `h`. The algorithm:

1. Initializes base cases for single fences
2. Processes subproblems bottom-up by height and width
3. Considers both horizontal and vertical stroke options
4. Handles "holes" (fences shorter than the current height) optimally
5. Traverses the solution to extract the optimal sequence of moves

## Example Animation

The following animation shows the step-by-step painting process for the example input:

![Animation showing the painting steps](animation.gif)

## Getting Started

### Prerequisites

- Go 1.24+ 
- Python 3.8+ (for animation script)
- matplotlib, Pillow, numpy (for animation)

### Running the Program

```bash
# Run the dynamic programming solution
go run main.go

# Build the project
go build

# Run tests
go test ./...
```

### Generating the Animation

```bash
# Set up Python virtual environment (first time only)
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Generate the animation GIF
python3 animate.py
```

The animation script will:
1. Extract the fence heights from `main.go`
2. Run the Go program to get the optimal moves
3. Generate an animated GIF showing each painting step

## Input Format

The fence heights are defined in `main.go`:

```go
hs := []int{3, 1, 4, 7, 2, 6, 5, 2, 3, 3}
```

Modify this array to test with different inputs.

## Output

The program outputs:
- The minimum number of strokes required
- The sequence of optimal moves (horizontal and vertical strokes)

Example output:
```
Result: 7
Horizontal stroke at height 1 from 0 to 9
Vertical stroke at fence 1
...
```

## Visualization

The animation shows:
- **Gray blocks**: Unpainted blocks
- **Blue blocks**: Painted blocks
- **Red highlight**: Current stroke being applied
- **Labels**: Fence indices and heights

Each frame shows:
1. The state before applying a stroke (with red highlight)
2. The state after applying the stroke

## Project Structure

```
dp/
├── main.go           # Main dynamic programming solution
├── animate.py        # Animation script
├── requirements.txt  # Python dependencies
├── animation.gif     # Generated animation
└── README.md         # This file
```

## Dependencies

- Go: `github.com/samber/lo` (for utility functions)

## License

This project is open source and available for educational purposes.
