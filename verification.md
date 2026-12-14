# Numerical verification

## Running the scripts

From the repo root, run:

```
pip install -r requirements.txt
```

## Toy Example

For the following examples, we use the data distribution:

$$
p_0(x_0) = 0.3 N(x_0; -2, 0.5^2) + 0.7 N(x_0; 1, 1^2) \qquad (14)
$$

as a toy example.

## Tweedie's Formula

The following visually verifies 1-dimensional [Tweedie's formula](proofs/tweedies-formula-1d.md) for (14) with $\sigma = 1$.

We calculate $\mathbb{E}[x_0 \mid x_\sigma]$ by direct calculation via Bayes' rule and by Tweedie's formula. Both methods give the same result:

<img src="figures/bayes-tweedie-comparison.png" alt="Tweedie's formula vs. exact Bayes posterior mean for a Gaussian mixture" width="500">

We also show that we can apply KDE to 5000 samples of $x_\sigma$ to obtain estimates of $\mathbb{E}[x_0 \mid x_\sigma]$ that are close to those obtained with knowledge of the true prior predictive distribution.

<img src="figures/tweedie-kde-comparison.png" alt="Applying Tweedie's formula to estimated density" width="500">

Regenerate: `python scripts/verify_tweedie.py`

## Sampling

Noising $p_0$ (14) as in [Setup: additive Gaussian noise in 1 dimension](README.md#setup-additive-gaussian-noise-in-1-dimension) gives:

$$
p(x; \sigma) = 0.3 N(x; -2, 0.5^2 + \sigma^2) + 0.7 N(x; 1, 1^2 + \sigma^2)
$$

Consider evolving a sample $x(\sigma_1)$ from $p(\cdot; \sigma_1)$ into a sample $x(\sigma_2)$ from $p(\cdot; \sigma_2)$ by following the ODE $\frac{dx}{d\sigma} = v(x, \sigma)$ with $v$ from (13).

Since we know $p(\cdot; \sigma)$ exactly, we can calculate the exact trajectory using the quantile matching argument from [the proof of the continuity equation](proofs/continuity-equation.md), which shows that $x(\sigma_2)$ must satisfy:

$$
\int_{-\infty}^{x(\sigma_1)} p(y; \sigma_1) dy = \int_{-\infty}^{x(\sigma_2)} p(y; \sigma_2) dy
$$

This approach is only available because the toy example gives us $p(\cdot; \sigma)$ exactly. In most other examples we don't know $p$ or $p_0$, only (an approximation of) $\mathbb{E}[x_0 \mid x_\sigma]$, so we can't use it and must solve the ODE numerically.

The exact trajectories produced by this direct solve are compared to numerical solutions produced using the Euler method and Heun's method below:

<img src="figures/diffusion-euler-heun-comparison.png" alt="Exact ODE trajectories for the toy mixture compared with Euler and Heun solutions, ending in its density" width="500">

We compare 40 steps with Euler to 20 steps with Heun since they use a similar NFE. We can see that Heun's method more closely follows the exact solution, especially in the tails of the distribution. This is consistent with the [Karras et al. (2022)](https://arxiv.org/abs/2206.00364) suggestion that Heun gives a good trade-off between NFE and truncation error.

The plot below shows the maximum error at $\sigma = 0.03$ against NFE for both methods. We measure at $\sigma = 0.03$ rather than $\sigma = 0$ because both methods take their final step as an Euler step, which obscures the overall comparison of the two methods. The error falls linearly for the Euler method and quadratically for Heun's method, matching the dotted reference slopes. Therefore, beyond the smallest NFE, Heun's method is clearly the better choice.

<img src="figures/nfe-error-comparison.png" alt="Log-log plot of maximum error at σ = 0.03 against NFE for Euler and Heun on the toy mixture" width="500">

Karras et al. (2022) also suggest an alternative stochastic sampling method. This method adds a little fresh noise, turning a sample from $p(\cdot; \sigma)$ into a sample from $p(\cdot; \hat{\sigma})$ (for $\hat{\sigma} > \sigma$), before taking a Heun step. This makes the sampler more robust to errors made in previous sampling steps. We do not justify the method here, but the figure below shows 20 example trajectories and a histogram of endpoints for 10,000 samples:

<img src="figures/diffusion-stochastic-trajectories.png" alt="Trajectories of the stochastic sampler for the toy mixture, with a histogram of their endpoints over its density" width="500">

Google DeepMind's GenCast ([Price et al., 2024](https://arxiv.org/abs/2312.15796)) also uses this method when generating weather trajectories, and we use their settings here, but with $S_{\text{noise}} = 1$.

GenCast and Karras et al. (2022) use $S_{\text{noise}} > 1$, which adds a bit *more* noise than required to preserve $p$. This helps to counteract a slight regression to the mean in the trained denoiser.

Regenerate: `python scripts/verify_ode.py`