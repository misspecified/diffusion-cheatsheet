"""
Gaussian and two-component mixture distributions
"""

import numpy as np
from scipy.stats import norm

class Gaussian:
    def __init__(self, mu, sigma):
        self.mu = mu
        self.sigma = sigma

    def posterior(self, x_sigma, sigma):
        precision_posterior = (1/sigma**2) + (1/self.sigma**2)
        variance_posterior = 1/precision_posterior
        sigma_posterior = np.sqrt(variance_posterior)
        mu_posterior = variance_posterior * (x_sigma/sigma**2 + self.mu/self.sigma**2)
        return Gaussian(mu_posterior, sigma_posterior)

    def noised(self, sigma):
        return Gaussian(self.mu, np.sqrt(self.sigma**2 + sigma**2))
    
    def density(self, x_sigma):
        return norm.pdf(x_sigma, self.mu, self.sigma)

    def derivative(self, x_sigma):
        return -((x_sigma - self.mu)/self.sigma**2)*self.density(x_sigma)

    def sample(self, rng):
        return rng.normal(self.mu, self.sigma)

class TwoComponentGaussianMixture:
    def __init__(self, gaussians, weights):
        self.weights = np.asarray(weights, dtype=float)
        self.gaussians = list(gaussians)
        if not (len(self.gaussians) == 2 and self.weights.shape == (2,)):
            raise ValueError("gaussians and weights must all have exactly 2 entries")
        if not all(isinstance(g, Gaussian) for g in self.gaussians):
            raise TypeError("gaussians must all be Gaussian objects")
    
    def posterior(self, x_sigma, sigma):
        posterior_gaussians = [self.gaussians[0].posterior(x_sigma, sigma), self.gaussians[1].posterior(x_sigma, sigma)]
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

    def density(self, x_sigma):
        return self.weights[0]*self.gaussians[0].density(x_sigma) + self.weights[1]*self.gaussians[1].density(x_sigma)
    
    def derivative(self, x_sigma):
        return self.weights[0]*self.gaussians[0].derivative(x_sigma) + self.weights[1]*self.gaussians[1].derivative(x_sigma)

    def sample(self, n, rng):
        components = rng.choice(2, size=n, p=self.weights)
        gaussian_choice = [self.gaussians[i] for i in components]
        sample = [gaussian.sample(rng) for gaussian in gaussian_choice]
        return sample
