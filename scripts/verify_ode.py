from pathlib import Path
from diffusion_toy.distributions import TOY_MIXTURE
import numpy as np
import matplotlib.pyplot as plt

FIGURE_DIRECTORY = Path(__file__).resolve().parent.parent / "figures"
SIGMA_MIN = 0.03
SIGMA_MAX = 80
LEVEL_MIN = 0.01
LEVEL_MAX = 0.99

def direct_trajectories(data_distribution):
    sigma_grid = np.append(np.geomspace(SIGMA_MAX, SIGMA_MIN, 400), 0.0)

    levels = np.linspace(LEVEL_MIN, LEVEL_MAX, 50)
    trajectories = [data_distribution.noised(sigma).quantile(levels) for sigma in sigma_grid]
    x_limits = data_distribution.quantile([0.0001, 0.9999])

    fig, (ax, ax_density) = plt.subplots(
        1, 2, sharey=True, figsize=(7, 4), dpi=200,
        gridspec_kw={"width_ratios": [5, 1], "wspace": 0},
    )
    ax.plot(sigma_grid, trajectories, color="C0", lw=0.8, alpha=0.6)
    ax.set_xscale("symlog", linthresh=SIGMA_MIN)
    ax.set(xlim=(sigma_grid[0], 0), ylim=x_limits, xlabel=r"$\sigma$", ylabel=r"$x(\sigma)$")

    x_grid = np.linspace(*x_limits, 500)
    density = data_distribution.density(x_grid)
    ax_density.fill_betweenx(x_grid, 0, density, color="C0", alpha=0.3)
    ax_density.plot(density, x_grid, color="C0", lw=1)
    ax_density.set(xlim=(0, None), xticks=[], xlabel=r"$p_0(x)$")
    ax_density.tick_params(left=False)
    for side in ["top", "right", "bottom"]:
        ax_density.spines[side].set_visible(False)

    fig.savefig(FIGURE_DIRECTORY / "diffusion-direct-calculation.png")
    plt.show()


def main():
    direct_trajectories(TOY_MIXTURE)


if __name__ == "__main__":
    main()
