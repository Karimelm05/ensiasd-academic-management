"""Generate the illustrative occupancy heatmap used in the v2 slides.

The real heatmap is produced by ``scripts/make_heatmap.py`` (backend) from the
database. This script only builds deterministic synthetic data for the slides,
labelled as an example.
"""

from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


ROOMS = ["Amphi A", "Amphi B", "Room 101", "Room 102", "CS Lab 1", "CS Lab 2"]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
SLOTS = ["08:30", "10:15", "14:30"]


def build_matrix() -> np.ndarray:
    """Return a deterministic, realistic-looking hours matrix."""
    columns = [f"{day} {slot}" for day in DAYS for slot in SLOTS]
    matrix = np.zeros((len(ROOMS), len(columns)))
    peaks = {(0, 0), (1, 4), (2, 7), (3, 10), (4, 13), (5, 2), (2, 12), (5, 8)}
    for row in range(len(ROOMS)):
        for col in range(len(columns)):
            value = 0.0
            if (row + col) % 5 != 0:
                value = 1.75 if (row + col) % 3 else 3.5
            if (row, col) in peaks:
                value = 3.5
            matrix[row, col] = value
    return matrix


def main() -> Path:
    columns = [f"{day} {slot}" for day in DAYS for slot in SLOTS]
    matrix = build_matrix()

    fig, ax = plt.subplots(figsize=(10, 5.2))
    image = ax.imshow(matrix, cmap="YlOrRd", aspect="auto", vmin=0, vmax=3.5)
    ax.set_xticks(range(len(columns)))
    ax.set_xticklabels(columns, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(len(ROOMS)))
    ax.set_yticklabels(ROOMS, fontsize=9)
    ax.set_title("Room occupancy (hours): synthetic example", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Time slots (day + hour)", fontsize=10, labelpad=8)
    ax.set_ylabel("Rooms", fontsize=10, labelpad=8)
    colorbar = fig.colorbar(image, ax=ax, fraction=0.03, pad=0.02)
    colorbar.set_label("Occupied hours", fontsize=9)
    fig.tight_layout()

    output = Path(__file__).with_name("occupancy_heatmap.png")
    fig.savefig(output, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return output


if __name__ == "__main__":
    print(main())
