"""
Generate the Tweedie verification figures into ../figures/.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import gaussian_kde
from diffusion_toy.distributions import Gaussian, TwoComponentGaussianMixture

FIGURE_DIRECTORY = Path(__file__).resolve().parent.parent / "figures"
SEED = 0
MUS = [-2, 1]
SIGMAS = [0.5, 1]
WEIGHTS = [0.3, 0.7]
SIGMA = 1
N_SAMPLES = 5000

class GaussianKDE:
    def __init__(self, samples):
        self.kde = gaussian_kde(samples)

    def density(self, x_sigma):
        return self.kde(x_sigma)

    def derivative(self, x_sigma):
        """
        Only valid on a sorted, finely spaced grid of points.
        """
        return np.gradient(self.density(x_sigma), x_sigma)

def tweedie(p_sigma, x_sigma, sigma):
    return x_sigma + sigma**2 * p_sigma.derivative(x_sigma) / p_sigma.density(x_sigma)

def make_x_sigma_grid(mixture, width=3, n_points=500):
    mus = [mixture.gaussians[0].mu, mixture.gaussians[1].mu]
    sigmas = [mixture.gaussians[0].sigma, mixture.gaussians[1].sigma]
    return np.linspace(
        np.min(mus) - width*np.max(sigmas),
        np.max(mus) + width*np.max(sigmas),
        n_points
    )

def bayes_tweedie_comparison(mixture, sigma=1):
    """
    Plot the posterior mean from Bayes' rule and Tweedie's formula for a given Gaussian mixture.
    """
    noised_mixture = mixture.noised(sigma)
    x_sigma_grid = make_x_sigma_grid(noised_mixture)

    posteriors = [mixture.posterior(x, sigma) for x in x_sigma_grid]
    posterior_means = np.array([posterior.mean() for posterior in posteriors])

    tweedie_means = tweedie(
        noised_mixture,
        x_sigma_grid,
        sigma
    )

    fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
    ax.plot(x_sigma_grid, posterior_means, lw=2, label="Bayes")
    ax.plot(x_sigma_grid, tweedie_means, ls="--", label="Tweedie")
    ax.legend(loc="upper left", frameon=False)
    ax.set(xlim=(x_sigma_grid[0], x_sigma_grid[-1]), xlabel=r"$x_\sigma$", ylabel=r"$\mathbb{E}[x_0 \mid x_\sigma]$")
    fig.savefig(FIGURE_DIRECTORY / "bayes-tweedie-comparison.png")
    plt.show()

def kde_tweedie_comparison(mixture, rng, n=5000, sigma=1):
    """
    Plot Tweedie's formula for an exact density and a KDE of the same density.
    """
    noised_mixture = mixture.noised(sigma)
    x_sigma_grid = make_x_sigma_grid(noised_mixture)

    tweedie_means = tweedie(
        noised_mixture,
        x_sigma_grid,
        sigma
    )

    samples = noised_mixture.sample(n, rng)
    estimated_distribution = GaussianKDE(samples)
    estimated_tweedie = tweedie(
        estimated_distribution,
        x_sigma_grid,
        sigma
    )

    fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
    ax.plot(x_sigma_grid, tweedie_means, lw=2, label="Exact Tweedie")
    ax.plot(x_sigma_grid, estimated_tweedie, ls="--", label="KDE Tweedie")
    ax.legend(loc="upper left", frameon=False)
    ax.set(xlim=(x_sigma_grid[0], x_sigma_grid[-1]), xlabel=r"$x_\sigma$", ylabel=r"$\mathbb{E}[x_0 \mid x_\sigma]$")
    fig.savefig(FIGURE_DIRECTORY / "tweedie-kde-comparison.png")
    plt.show()

def main():
    rng = np.random.default_rng(SEED)
    mixture = TwoComponentGaussianMixture(
        [Gaussian(MUS[0], SIGMAS[0]), Gaussian(MUS[1], SIGMAS[1])],
        WEIGHTS
    )
    bayes_tweedie_comparison(mixture, SIGMA)
    kde_tweedie_comparison(mixture, rng, N_SAMPLES, SIGMA)

if __name__ == "__main__":
    main()
