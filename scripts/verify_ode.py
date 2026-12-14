"""
Generate the ODE verification figures into ../figures/.
"""

from dataclasses import replace
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from diffusion_toy.distributions import TOY_MIXTURE
from diffusion_toy.sampling import GENCAST_SETTINGS, Denoiser, Sampler, karras_noise_levels

FIGURE_DIRECTORY = Path(__file__).resolve().parent.parent / "figures"
SIGMA_MIN = 0.03
SIGMA_MAX = 80
RHO = 7
HEUN_STEPS = 20
METHOD_STEPS = {"euler": 2*HEUN_STEPS, "heun": HEUN_STEPS}
LEVEL_MIN = 0.01
LEVEL_MAX = 0.99
N_COMPARISON_LEVELS = 15
N_STOCHASTIC_SAMPLES = 10000
N_STOCHASTIC_PLOTTED = 20
SEED = 42
STOCHASTIC_SETTINGS = replace(GENCAST_SETTINGS, S_noise=1.0)
EXACT_COLOUR = "#84b9f3"
NUMERIC_COLOUR = "#1f2937"
METHOD_STYLES = {
    "euler": {"linestyle": "--", "marker": "o", "markerfacecolor": "white"},
    "heun": {"linestyle": "-", "marker": "o"},
}


def exact_trajectories(data_distribution, levels, sigma_grid):
    trajectories = [data_distribution.noised(sigma).quantile(levels) for sigma in sigma_grid]
    return np.array(trajectories)


def numeric_trajectories(data_distribution, levels, noise_levels, method, rng=None):
    starts = data_distribution.noised(noise_levels[0]).quantile(levels)
    sampler = Sampler(Denoiser(data_distribution), noise_levels)
    if method == "euler":
        return sampler.euler(starts)
    if method == "heun":
        return sampler.heun(starts)
    if method == "stochastic":
        return sampler.stochastic(starts, STOCHASTIC_SETTINGS, rng)
    raise ValueError(f"Unknown method: {method}")


def trajectory_figure(data_distribution):
    fig, (ax, ax_density) = plt.subplots(
        1, 2, sharey=True, figsize=(7, 4), dpi=200,
        gridspec_kw={"width_ratios": [5, 1], "wspace": 0},
    )
    fig.subplots_adjust(bottom=0.15)
    ax.set_xscale("symlog", linthresh=SIGMA_MIN)
    sigma_limits = (SIGMA_MAX, 0)
    x_limits = data_distribution.quantile([0.0001, 0.9999])
    ax.set(xlim=sigma_limits, ylim=x_limits, xlabel=r"$\sigma$", ylabel=r"$x(\sigma)$")

    x_grid = np.linspace(*x_limits, 500)
    density = data_distribution.density(x_grid)
    ax_density.fill_betweenx(x_grid, 0, density, color="C0", alpha=0.3)
    ax_density.plot(density, x_grid, color="C0", lw=1)
    ax_density.set(xlim=(0, None), xticks=[], xlabel=r"$p_0(x)$")
    ax_density.tick_params(left=False)
    for side in ["top", "right", "bottom"]:
        ax_density.spines[side].set_visible(False)

    return fig, ax, ax_density


def plot_exact_and_numeric_trajectories(data_distribution):
    fig, ax, _ = trajectory_figure(data_distribution)

    sigma_grid = np.append(np.geomspace(SIGMA_MAX, SIGMA_MIN, 400), 0.0)
    levels = np.linspace(LEVEL_MIN, LEVEL_MAX, N_COMPARISON_LEVELS)
    exact = exact_trajectories(data_distribution, levels, sigma_grid)

    exact_lines = ax.plot(sigma_grid, exact, color=EXACT_COLOUR, lw=2)
    exact_lines[0].set_label("Exact")
    for method, style in METHOD_STYLES.items():
        n_steps = METHOD_STEPS[method]
        noise_levels = karras_noise_levels(n_steps, SIGMA_MIN, SIGMA_MAX, RHO)
        trajectories = numeric_trajectories(data_distribution, levels, noise_levels, method)
        lines = ax.plot(noise_levels, trajectories, color=NUMERIC_COLOUR, lw=1, markersize=3, **style)
        lines[0].set_label(f"{method.capitalize()}, {n_steps} steps")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False)

    fig.savefig(FIGURE_DIRECTORY / "diffusion-euler-heun-comparison.png")
    plt.show()


def plot_stochastic_trajectories(data_distribution):
    fig, ax, ax_density = trajectory_figure(data_distribution)

    rng = np.random.default_rng(SEED)
    levels = rng.uniform(size=N_STOCHASTIC_SAMPLES)
    noise_levels = karras_noise_levels(HEUN_STEPS, SIGMA_MIN, SIGMA_MAX, RHO)
    trajectories = numeric_trajectories(
        data_distribution, levels, noise_levels, method="stochastic", rng=rng
    )

    plotted = trajectories[:, :N_STOCHASTIC_PLOTTED]
    ax.plot(noise_levels, plotted, color=NUMERIC_COLOUR, lw=0.8, alpha=0.5)
    ax.scatter(
        np.zeros(N_STOCHASTIC_PLOTTED), plotted[-1], s=10, color=NUMERIC_COLOUR, zorder=3, clip_on=False
    )

    ax_density.hist(
        trajectories[-1], bins=60, density=True, orientation="horizontal",
        histtype="step", color=NUMERIC_COLOUR, lw=1,
    )

    fig.savefig(FIGURE_DIRECTORY / "diffusion-stochastic-trajectories.png")
    plt.show()


def error_by_nfe(data_distribution, method):
    nfe = np.array([16, 32, 64, 128, 256, 512])
    if method == "euler":
        steps = nfe + 1
    else:
        steps = nfe//2 + 1

    levels = np.linspace(LEVEL_MIN, LEVEL_MAX, N_COMPARISON_LEVELS)
    exact = exact_trajectories(data_distribution, levels, [SIGMA_MIN])

    errors = []
    for n_steps in steps:
        noise_levels = karras_noise_levels(n_steps, SIGMA_MIN, SIGMA_MAX, RHO)
        trajectories = numeric_trajectories(data_distribution, levels, noise_levels, method=method)
        error = np.abs(exact[-1] - trajectories[-2])
        errors.append(np.max(error))

    return nfe, np.array(errors)


def plot_nfe_error_comparison(data_distribution):
    fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set(xlabel="NFE", ylabel=rf"Maximum error ($\sigma = {SIGMA_MIN}$)")

    orders = {"euler": 1, "heun": 2}

    for method, style in METHOD_STYLES.items():
        nfe, error = error_by_nfe(data_distribution, method)
        ax.plot(nfe, error, color=NUMERIC_COLOUR, lw=1, markersize=6, label=method.capitalize(), **style)
        order = orders[method]
        x0, y0 = nfe[-1], 0.5*error[-1]
        ax.axline((x0, y0), (x0/2, y0*2**order), color="0.6", lw=1, ls=":", zorder=1)
        ax.annotate(
            rf"$\propto \mathrm{{NFE}}^{{-{order}}}$", xy=(x0/2, y0*2**order),
            xytext=(-6, -6), textcoords="offset points",
            ha="right", va="top", color="0.4", fontsize=9,
        )
    ax.plot([], [], color="0.6", lw=1, ls=":", label="Reference slope")
    ax.set_xticks(nfe, labels=nfe)
    ax.minorticks_off()
    ax.legend(frameon=False)
    fig.savefig(FIGURE_DIRECTORY / "nfe-error-comparison.png")
    plt.show()


def main():
    plot_exact_and_numeric_trajectories(TOY_MIXTURE)
    plot_stochastic_trajectories(TOY_MIXTURE)
    plot_nfe_error_comparison(TOY_MIXTURE)


if __name__ == "__main__":
    main()
