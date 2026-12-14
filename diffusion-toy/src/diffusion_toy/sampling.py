from dataclasses import dataclass
from itertools import pairwise
from functools import partial
import numpy as np


class Denoiser:
    def __init__(self, data_distribution):
        self.data_distribution = data_distribution

    def denoise(self, x_sigma, sigma):
        posteriors = [self.data_distribution.clean_given_noisy(x, sigma) for x in x_sigma]
        posterior_means = np.array([posterior.mean() for posterior in posteriors])
        return posterior_means


class Sampler:
    def __init__(self, denoiser, noise_levels):
        self.denoiser = denoiser
        self.noise_levels = noise_levels

    def euler(self, starts):
        return self._run(starts, self._euler_step)

    def heun(self, starts):
        return self._run(starts, self._heun_step)

    def stochastic(self, starts, settings, rng):
        step = partial(self._stochastic_step, settings=settings, rng=rng)
        return self._run(starts, step)

    def velocity(self, x, sigma):
        return (x - self.denoiser.denoise(x, sigma))/sigma

    def _run(self, starts, step):
        trajectories = [starts]
        for sigma, sigma_next in pairwise(self.noise_levels):
            trajectories.append(step(trajectories[-1], sigma, sigma_next))

        return np.array(trajectories)

    def _euler_step(self, x, sigma, sigma_next):
        return x + (sigma_next - sigma)*self.velocity(x, sigma)

    def _heun_step(self, x, sigma, sigma_next):
        v = self.velocity(x, sigma)
        x_next = x + (sigma_next - sigma)*v
        if sigma_next != 0.0:
            v_next = self.velocity(x_next, sigma_next)
            x_next = x + (sigma_next - sigma)*(v/2 + v_next/2)
        return x_next

    def _stochastic_step(self, x, sigma, sigma_next, settings, rng):
        noise = rng.normal(0, settings.S_noise, size=len(x))
        n_steps = len(self.noise_levels) - 1

        if settings.S_tmin <= sigma <= settings.S_tmax:
            gamma = min(settings.S_churn/n_steps, np.sqrt(2) - 1)
        else:
            gamma = 0.0

        sigma_hat = sigma + gamma*sigma
        x_hat = x + np.sqrt(sigma_hat**2 - sigma**2)*noise
        x_next = self._heun_step(x_hat, sigma_hat, sigma_next)
        return x_next


@dataclass(frozen=True)
class StochasticSettings:
    S_churn: float
    S_tmin: float
    S_tmax: float
    S_noise: float


GENCAST_SETTINGS = StochasticSettings(S_churn=2.5, S_tmin=0.75, S_tmax=80, S_noise=1.05)


def karras_noise_levels(n_steps, sigma_min, sigma_max, rho):
    i = np.arange(n_steps)
    noise_levels = (sigma_max**(1/rho) + (i/(n_steps - 1))*(sigma_min**(1/rho) - sigma_max**(1/rho)))**rho
    return np.append(noise_levels, 0.0)
