"""A fully specified teaching model. Run with Python 3; no learned checkpoint."""
from math import exp

WEIGHT = [[1, -1], [0, 1]]
READOUT = [[0, 1], [1, 0]]


def matmul(left, right):
    return [[sum(a * b for a, b in zip(row, col))
             for col in zip(*right)] for row in left]


def row_softmax(row):
    offset = max(row)
    weights = [exp(x - offset) for x in row]
    return [x / sum(weights) for x in weights]


def forward(x):
    projected = matmul(x, WEIGHT)
    active = [[max(0, v) for v in row] for row in projected]
    residual = [[u + v for u, v in zip(row, delta)]
                for row, delta in zip(x, active)]
    scores = matmul(residual, READOUT)
    return [row_softmax(row) for row in scores]


if __name__ == "__main__":
    print(forward([[2, 1], [1, 3]]))
