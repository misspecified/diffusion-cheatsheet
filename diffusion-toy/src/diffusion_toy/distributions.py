"""
Gaussian and two-component mixture distributions
"""

import numpy as np
from scipy.stats import norm

class Gaussian:
    def __init__(self, mu, sd):
        self.mu = mu
        self.sd = sd

    def clean_given_noisy(self, x_sigma, sigma):
        precision_posterior = (1/sigma**2) + (1/self.sd**2)
        variance_posterior = 1/precision_posterior
        sd_posterior = np.sqrt(variance_posterior)
        mu_posterior = variance_posterior * (x_sigma/sigma**2 + self.mu/self.sd**2)
        return Gaussian(mu_posterior, sd_posterior)

    def mean(self):
        return self.mu

    def noised(self, sigma):
        return Gaussian(self.mu, np.sqrt(self.sd**2 + sigma**2))
    
    def density(self, x):
        return norm.pdf(x, self.mu, self.sd)

    def density_derivative(self, x):
        return -((x - self.mu)/self.sd**2)*self.density(x)

    def sample(self, n, rng):
        return rng.normal(self.mu, self.sd, n)

class TwoComponentGaussianMixture:
    def __init__(self, gaussians, weights):
        self.weights = np.asarray(weights, dtype=float)
        self.gaussians = list(gaussians)
        if not (len(self.gaussians) == 2 and self.weights.shape == (2,)):
            raise ValueError("gaussians and weights must all have exactly 2 entries")
        if not all(isinstance(g, Gaussian) for g in self.gaussians):
            raise TypeError("gaussians must all be Gaussian objects")
    
    def clean_given_noisy(self, x_sigma, sigma):
        posterior_gaussians = [self.gaussians[0].clean_given_noisy(x_sigma, sigma), self.gaussians[1].clean_given_noisy(x_sigma, sigma)]
        densities = [self.gaussians[0].noised(sigma).density(x_sigma), self.gaussians[1].noised(sigma).density(x_sigma)]
        weighted = self.weights * densities
        posterior_weights = weighted / weighted.sum()
        return TwoComponentGaussianMixture(posterior_gaussians, posterior_weights)

    def mean(self):
        return self.weights[0]*self.gaussians[0].mu + self.weights[1]*self.gaussians[1].mu

    def noised(self, sigma):
        return TwoComponentGaussianMixture(
            [self.gaussians[0].noised(sigma), self.gaussians[1].noised(sigma)],
            self.weights
        )

    def density(self, x):
        return self.weights[0]*self.gaussians[0].density(x) + self.weights[1]*self.gaussians[1].density(x)

    def density_derivative(self, x):
        return self.weights[0]*self.gaussians[0].density_derivative(x) + self.weights[1]*self.gaussians[1].density_derivative(x)

    def sample(self, n, rng):
        components = rng.choice(2, size=n, p=self.weights)
        mus = np.array([self.gaussians[0].mu, self.gaussians[1].mu])
        sds = np.array([self.gaussians[0].sd, self.gaussians[1].sd])
        return rng.normal(mus[components], sds[components])

TOY_MIXTURE = TwoComponentGaussianMixture([Gaussian(-2, 0.5), Gaussian(1, 1)], [0.3, 0.7])