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

Consider evolving a sample $x(\sigma_1)$ from $p(\cdot; \sigma_1)$ into a sample $x(\sigma_2)$ from $p(\cdot; \sigma_2)$ by following the ODE $\frac{dx}{d\sigma} = v(x, \sigma)$ with $v$ from (13). Usually, this needs a numerical solver, but since we know $p(\cdot; \sigma)$ exactly, we can find the trajectory directly and compare it with the numerical solution. The quantile matching argument from [the proof of the continuity equation](proofs/continuity-equation.md) shows that $x(\sigma_2)$ must satisfy:

$$
\int_{-\infty}^{x(\sigma_1)} p(y; \sigma_1) dy = \int_{-\infty}^{x(\sigma_2)} p(y; \sigma_2) dy 
$$

This is a one-dimensional root-find, which we can solve to machine precision.

The trajectories produced by this direct solve are shown below:

<img src="figures/diffusion-direct-calculation.png" alt="Exact ODE trajectories for the toy mixture, ending in its density" width="500">

Regenerate: `python scripts/verify_ode.py`