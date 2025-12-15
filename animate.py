#!/usr/bin/env python3
"""
Animation script for visualizing the painting steps.
Generates an animated GIF showing how the stacks are painted.
"""

import subprocess
import re
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation
import numpy as np
from PIL import Image
import io

def parse_moves(output):
    """Parse moves from Go program output."""
    moves = []
    lines = output.strip().split('\n')
    
    for line in lines:
        if 'Horizontal stroke' in line:
            match = re.search(r'height (\d+) from (\d+) to (\d+)', line)
            if match:
                h, left, right = map(int, match.groups())
                moves.append(('H', h, left, right))
        elif 'Vertical stroke' in line:
            match = re.search(r'fence (\d+)', line)
            if match:
                idx = int(match.group(1))
                moves.append(('V', idx))
    
    return moves

def get_heights():
    """Extract heights from the Go program."""
    # Read the Go file to get heights
    with open('main.go', 'r') as f:
        content = f.read()
        match = re.search(r'hs := \[\]int\{([\d,\s]+)\}', content)
        if match:
            heights_str = match.group(1)
            heights = [int(x.strip()) for x in heights_str.split(',')]
            return heights
    return [2, 4, 2, 5, 2, 4, 7, 3]  # default

def run_go_program():
    """Run the Go program and get moves."""
    result = subprocess.run(['go', 'run', 'main.go'], 
                          capture_output=True, text=True)
    return result.stdout

def create_frame(heights, painted, move_info=None, step=0, total_moves=0):
    """Create a single frame of the animation."""
    n = len(heights)
    hmax = max(heights)
    
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.set_xlim(-0.5, n - 0.5)
    ax.set_ylim(-0.5, hmax + 1.5)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_facecolor('white')
    
    # Draw unpainted blocks (gray outline)
    for i, h in enumerate(heights):
        for y in range(h):
            rect = patches.Rectangle((i - 0.45, y), 0.9, 1, 
                                    linewidth=2.5, edgecolor='#666666', 
                                    facecolor='#e0e0e0', alpha=0.4)
            ax.add_patch(rect)
    
    # Draw painted blocks (colored)
    for i in range(n):
        for y in range(heights[i]):
            if painted[i][y]:
                rect = patches.Rectangle((i - 0.45, y), 0.9, 1, 
                                        linewidth=2.5, edgecolor='#1a4d7a', 
                                        facecolor='#4a90e2', alpha=0.9)
                ax.add_patch(rect)
    
    # Highlight current move
    if move_info:
        move_type, *args = move_info
        if move_type == 'H':
            h, left, right = args
            # Draw horizontal line highlight
            for i in range(left, right + 1):
                if h <= heights[i]:
                    rect = patches.Rectangle((i - 0.45, h - 1), 0.9, 1, 
                                            linewidth=4, edgecolor='#ff4444', 
                                            facecolor='#ffaaaa', alpha=0.7)
                    ax.add_patch(rect)
        elif move_type == 'V':
            idx = args[0]
            # Draw vertical line highlight
            if heights[idx] > 0:
                rect = patches.Rectangle((idx - 0.45, 0), 0.9, heights[idx], 
                                        linewidth=4, edgecolor='#ff4444', 
                                        facecolor='#ffaaaa', alpha=0.7)
                ax.add_patch(rect)
    
    # Add labels
    for i in range(n):
        ax.text(i, -0.25, f'Fence {i}', ha='center', va='top', fontsize=11, fontweight='bold')
        ax.text(i, heights[i] + 0.3, f'h={heights[i]}', ha='center', va='bottom', fontsize=10, 
                bbox=dict(boxstyle='round,pad=0.3', facecolor='wheat', alpha=0.7))
    
    # Add title
    title = f'Step {step}'
    if move_info:
        move_type, *args = move_info
        if move_type == 'H':
            h, left, right = args
            title += f': Horizontal stroke at height {h} from fence {left} to {right}'
        elif move_type == 'V':
            idx = args[0]
            title += f': Vertical stroke at fence {idx}'
    else:
        if step == 0:
            title = 'Initial state (unpainted)'
        elif total_moves > 0 and step >= total_moves:
            title = f'Final state (all painted) - Step {step}'
        else:
            title = f'After step {step}'
    ax.set_title(title, fontsize=15, fontweight='bold', pad=20)
    
    return fig

def create_animation():
    """Create the full animation."""
    # Get heights and moves
    heights = get_heights()
    output = run_go_program()
    moves = parse_moves(output)
    
    print(f"Heights: {heights}")
    print(f"Number of moves: {len(moves)}")
    print(f"Moves: {moves}")
    
    n = len(heights)
    hmax = max(heights)
    
    # Initialize painted state (painted[i][h] means block at position i, height h is painted)
    painted = [[False] * hmax for _ in range(n)]
    
    frames = []
    
    # Initial frame (nothing painted)
    fig = create_frame(heights, painted, None, 0, len(moves))
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    frames.append(Image.open(buf))
    plt.close(fig)
    
    # Apply each move
    for step, move in enumerate(moves, 1):
        move_type, *args = move_info = move
        
        # Show frame before applying move
        fig = create_frame(heights, painted, move_info, step, len(moves))
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        frames.append(Image.open(buf))
        plt.close(fig)
        
        # Apply the move
        if move_type == 'H':
            h, left, right = args
            # Paint horizontal line at height h from left to right
            for i in range(left, right + 1):
                if h <= heights[i]:
                    painted[i][h - 1] = True
        elif move_type == 'V':
            idx = args[0]
            # Paint vertical line at fence idx
            for y in range(heights[idx]):
                painted[idx][y] = True
        
        # Show frame after applying move
        fig = create_frame(heights, painted, None, step, len(moves))
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        frames.append(Image.open(buf))
        plt.close(fig)
    
    # Final frame (everything painted)
    fig = create_frame(heights, painted, None, len(moves), len(moves))
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    frames.append(Image.open(buf))
    plt.close(fig)
    
    # Save as GIF
    if frames:
        frames[0].save('animation.gif', 
                      save_all=True, 
                      append_images=frames[1:], 
                      duration=800,  # milliseconds per frame
                      loop=0)
        print(f"\nAnimation saved to animation.gif with {len(frames)} frames")
    else:
        print("No frames to save!")

if __name__ == '__main__':
    create_animation()

