package main

import (
	"fmt"
	"slices"
)

type Move interface {
	repr() string
}

type H struct {
	height int
	left   int
	right  int
}

func (h H) repr() string {
	return fmt.Sprintf("Horizontal stroke at height %d from %d to %d", h.height, h.left, h.right)
}

type V struct {
	index int
}

func (v V) repr() string {
	return fmt.Sprintf("Vertical stroke at fence %d", v.index)
}

type Subproblem struct {
	i, j, h int
}

type Entry struct {
	cost        int
	move        Move
	subproblems []Subproblem
}

func cost(t [100][100][100]Entry, i int, j int, h int, hmax int, n int) int {
	if h > hmax {
		return 0
	}

	if i > j || i < 0 || j >= n {
		return 0
	}

	return t[i][j][h].cost
}

func traverse(t [100][100][100]Entry, i int, j int, h int, hmax int, n int) []Move {
	var moves []Move = []Move{}

	entry := t[i][j][h]
	if entry.move != nil {
		moves = append(moves, entry.move)
	}

	if len(entry.subproblems) == 0 {
		return moves
	}

	for _, subproblem := range entry.subproblems {
		moves = append(moves, traverse(t, subproblem.i, subproblem.j, subproblem.h, hmax, n)...)
	}

	return moves
}

type Hole struct {
	height    int
	start     int
	nextFence int
}

func (h Hole) repr() string {
	return fmt.Sprintf("Hole at height %d from %d to %d. Next fence: %d", h.height, h.start, h.nextFence-1, h.nextFence)
}

type Table [100][100][100]Entry

func findHole(hs []int, i int, j int, h int) *Hole {
	for start := i; start <= j; start++ {
		if hs[start] < h {
			for nextFence := start + 1; nextFence <= j; nextFence++ {
				if hs[nextFence] >= h {
					return &Hole{height: h, start: start, nextFence: nextFence}
				}
			}
			return nil
		}
	}
	return nil
}

func main() {
	var t Table

	hs := []int{3, 1, 4, 7, 2, 6, 5, 2, 3, 4}
	n := len(hs)
	hmax := slices.Max(hs)

	for i := range n {
		for h := 1; h <= hmax; h++ {
			if h > hs[i] {
				t[i][i][h] = Entry{cost: 0, move: nil, subproblems: []Subproblem{}}
				continue
			}

			t[i][i][h] = Entry{cost: 1, move: V{index: i}, subproblems: []Subproblem{}}
		}
	}

	for h := hmax; h >= 1; h-- {
		for w := 2; w <= n; w++ {
			for i := 0; i <= n-w; i++ {
				j := i + w - 1

				hole := findHole(hs, i, j, h)

				if hole != nil {
					if i == hole.start {
						// if we are at the start of the hole, we can only move to the next fence
						sub := Subproblem{i: hole.nextFence, j: j, h: h}
						t[i][j][h] = Entry{
							cost:        cost(t, hole.nextFence, j, h, hmax, n),
							move:        nil,
							subproblems: []Subproblem{sub},
						}
					} else {
						// if we are not at the start of the hole, we do a horizontal stroke until the start of the hole
						left := Subproblem{i: i, j: hole.start - 1, h: h}
						right := Subproblem{i: hole.nextFence, j: j, h: h}

						t[i][j][h] = Entry{
							cost:        cost(t, i, hole.start-1, h, hmax, n) + cost(t, hole.nextFence, j, h, hmax, n),
							move:        nil,
							subproblems: []Subproblem{left, right}}
					}
				} else {
					// full horizontal stroke
					sub := Subproblem{i: i, j: j, h: h + 1}
					t[i][j][h] = Entry{
						cost:        1 + cost(t, i, j, h+1, hmax, n),
						move:        H{height: h, left: i, right: j},
						subproblems: []Subproblem{sub},
					}
				}

				for k := i; k <= j; k++ {
					// full vertical stroke plus the cost of the subproblems
					left := Subproblem{i: i, j: k - 1, h: h}
					right := Subproblem{i: k + 1, j: j, h: h}
					newCost := 1 + cost(t, i, k-1, h, hmax, n) + cost(t, k+1, j, h, hmax, n)
					if newCost < t[i][j][h].cost {
						t[i][j][h] = Entry{
							cost:        newCost,
							move:        V{index: k},
							subproblems: []Subproblem{left, right},
						}
					}
				}

			}
		}
	}

	result := t[0][n-1][1]

	fmt.Printf("Result: %d\n", result.cost)
	moves := (traverse(t, 0, n-1, 1, hmax, n))
	for _, move := range moves {
		fmt.Println(move.repr())
	}
}
