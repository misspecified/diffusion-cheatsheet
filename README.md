# Diffusion Cheatsheet

## Setup: additive Gaussian noise in 1 dimension

$x_0$ is a real-valued quantity with density $p_0$. We consider the situation where we can only observe $x_\sigma$, a *noisy* observation of $x_0$:

$$
x_\sigma = x_0 + \sigma \varepsilon, \qquad \varepsilon \sim N(0, 1) \text{ independent of } x_0,
$$

where $\sigma > 0$ is known.

Denote the density of $x_\sigma$ by $p_\sigma$.

### Tweedie's formula

The expected value of $x_0$, given an observation of $x_\sigma$, can be calculated using only $x_\sigma$, $\sigma$, and $p_\sigma$.

$$
\mathbb{E}[x_0 \mid x_\sigma] = x_\sigma + \sigma^2 \frac{d}{dx_\sigma} \log p_\sigma(x_\sigma) \qquad (1)
$$

[Proof](proofs/tweedies-formula-1d.md)

This is a convenient property since it allows us to estimate $x_0$ using only the distribution of the noisy observations, without knowing $p_0$.

This result is checked against simulation in the [numerical verification](verification.md).

#### Aside: Robbins' formula

$x$ is a count with $x \mid \theta \sim \text{Poisson}(\theta)$. Suppose also that we have a $\theta \sim g$ prior. Let $p$ be the marginal pmf of $x$.

Then:

$$
\mathbb{E}[\theta \mid x] = (x + 1) \frac{p(x + 1)}{p(x)}
$$

[Proof](proofs/robbins-formula.md)

Note the similarities to (1). We can estimate the latent $\theta$ value using only the distribution of the observations, without knowing $g$. In addition, we only depend on $p$ through $p(x + 1)$ and $p(x)$, which is the discrete equivalent of only depending on $p$ and $p'$.

## Setup: additive Gaussian noise in $n$ dimensions


$`\mathbf{x}_0`$ is a real-valued vector quantity with density $p_0$. We consider the situation where we can only observe $`\mathbf{x}_\sigma`$, a *noisy* observation of $`\mathbf{x}_0`$:

$$
\mathbf{x}_\sigma = \mathbf{x}_0 + \sigma \boldsymbol{\varepsilon}, \qquad \boldsymbol{\varepsilon} \sim N(\mathbf{0}, \Sigma) \text{ independent of } \mathbf{x}_0, \qquad (5)
$$

where $\sigma > 0$ and the symmetric, positive-definite matrix $\Sigma$ are known.

Denote the density of $`\mathbf{x}_\sigma`$ by $p_\sigma$.

### Tweedie's formula

The expected value of $`\mathbf{x}_0`$, given an observation of $`\mathbf{x}_\sigma`$, can be calculated using only $`\mathbf{x}_\sigma`$, $\Sigma$, $\sigma$, and $p_\sigma$.

$$
\mathbb{E}[\mathbf{x}_0 \mid \mathbf{x}_\sigma] = \mathbf{x}_\sigma + \sigma^2 \Sigma \nabla_{\mathbf{x}_\sigma} \log p_\sigma(\mathbf{x}_\sigma) \qquad (6)
$$

[Proof](proofs/tweedies-formula-nd.md)

## Denoisers

A denoiser is a function $`D(\,\cdot\,; \sigma) : \mathbb{R}^n \to \mathbb{R}^n`$ that takes the noisy value $`\mathbf{x}_\sigma`$ and outputs an estimate for $`\mathbf{x}_0`$.

For some choice of $D$, we can define its loss by:

$$
L_\sigma(D) = \mathbb{E} \lVert D(\mathbf{x}_\sigma; \sigma) - \mathbf{x}_0 \rVert^2
$$

The choice of $D$ that minimises this loss is given by:

$$
D(\mathbf{x}_\sigma; \sigma) = \mathbb{E}[\mathbf{x}_0 \mid \mathbf{x}_\sigma] \qquad (7)
$$

[Proof](proofs/loss-is-minimised-by-conditional-expectation.md)

For this $D$ and the setup in equation (5):

$$
\nabla_{\mathbf{x}} \log p_\sigma(\mathbf{x}) = (\sigma^2 \Sigma)^{-1}(D(\mathbf{x}; \sigma) - \mathbf{x})
$$

This is a simple corollary, obtained by substituting (7) into (6) and rearranging.

### Training a denoiser

We can't usually calculate $`\mathbb{E}[\mathbf{x}_0 \mid \mathbf{x}_\sigma]`$ directly.
$p_0$ may be unknown and complex.
For example, denoisers can be used to generate images by starting from pure noise and repeatedly refining.
This aims to produce a sample from $p_0$, but the true distribution of all possible images is both unknown and complex.
Using the obvious finite approximation (the empirical distribution of the training set) will only be capable of producing images from the training set itself as $\sigma \to 0$.

In this case, we would still like to be able to fit a denoiser.
[Karras et al. (2022)](https://arxiv.org/abs/2206.00364) suggest fitting the form:

$$
D_\theta(\mathbf{x}_\sigma; \sigma) = c_{\text{skip}}(\sigma) \mathbf{x}_\sigma + c_{\text{out}}(\sigma) F_\theta(c_{\text{in}}(\sigma) \mathbf{x}_\sigma; c_{\text{noise}}(\sigma))
$$

where $F_\theta$ is a neural network to be fitted, and each $c$ is a deterministic function of $\sigma$.

This form reflects the fact that we can choose the target of $F_\theta$. There are two basic regimes we could consider:
 * Target the noise, $`\boldsymbol{\varepsilon}`$, so $`D_\theta(\mathbf{x}_\sigma; \sigma) = \mathbf{x}_\sigma - \sigma F_\theta(\cdot)`$.
 * Target the clean value, $`\mathbf{x}_0`$, so $`D_\theta(\mathbf{x}_\sigma; \sigma) = F_\theta(\cdot)`$.

For small $\sigma$, we would prefer to be in the first regime. The noisy value should already be very close to the clean value, and $\sigma$ scales down the errors in $F_\theta$. In the second regime, $F_\theta$ would have to reproduce $`\mathbf{x}_\sigma`$ almost exactly, and the errors in $F_\theta$ would pass straight into $D_\theta$ with nothing to shrink them. For large $\sigma$, we would prefer to be in the second regime. The noisy value does not give much information about the clean value. In the first regime, the large $\sigma$ would scale up the errors in $F_\theta$.

In practice, we can choose the $c$ functions to sit partway between both regimes, depending on the value of $\sigma$.


The squared loss can be written as:

$$
L_\sigma(D_\theta) = \mathbb{E} \lVert D_\theta(\mathbf{x}_\sigma; \sigma) - \mathbf{x}_0 \rVert^2
= c_{\text{out}}(\sigma)^2 \thinspace \mathbb{E} \left\lVert F_\theta(c_{\text{in}}(\sigma) \mathbf{x}_\sigma; c_{\text{noise}}(\sigma)) - \frac{\mathbf{x}_0 - c_{\text{skip}}(\sigma) \mathbf{x}_\sigma}{c_{\text{out}}(\sigma)} \right\rVert^2
$$

Therefore, $F_\theta$ can be fit on squared loss with target $`\frac{\mathbf{x}_0 - c_{\text{skip}}(\sigma) \mathbf{x}_\sigma}{c_{\text{out}}(\sigma)}`$.

#### Preconditioning

Neural networks behave best when their inputs and targets are on the same scale (e.g. both unit variance).
Additionally, we want $c_{\text{out}}(\sigma)$ to be small, since this scales down the errors in $F_\theta$.
Suppose that $\text{Var}(x_{0,i}) = \sigma_{\text{data}}^2$ and $\Sigma_{ii} = 1$ for $i = 1, 2, \dots, n$.
Imposing these properties gives:

$$
c_{\text{in}}(\sigma) = \frac{1}{\sqrt{\sigma_{\text{data}}^2 + \sigma^2}}
$$

$$
c_{\text{out}}(\sigma) = \frac{\sigma \sigma_{\text{data}}}{\sqrt{\sigma_{\text{data}}^2 + \sigma^2}}
$$

$$
c_{\text{skip}}(\sigma) = \frac{\sigma_{\text{data}}^2}{\sigma_{\text{data}}^2 + \sigma^2}
$$


[Proof](proofs/sensible-choices-of-c.md)

## Sampling

### Aim

The aim is to use the ideas above to draw a random sample from a complex distribution $p_0$. Two applications:

* generating realistic-looking images;
* generating statistically realistic weather forecasts, as in GenCast.

We have just seen how to train a denoiser that approximates $`\mathbb{E}[\mathbf{x}_0 \mid \mathbf{x}_\sigma]`$ by minimising a squared loss with a sensible target.
This doesn't immediately give us a way to sample from $p_0$. The overall idea is to:

1. draw a sample from $p_\sigma$ for a large $\sigma$, where it is close to pure noise;
2. refine it repeatedly, lowering $\sigma$ each time, until it is a sample from $p_0$.

Each refinement step must turn a sample from $p_\sigma$ into a sample from $p_{\sigma'}$ at the next, lower noise level.
Simply applying the denoiser does not do this: it returns the posterior mean, not a sample.

#### ODE formulation

To keep things easy to visualise, we work in the [1-dimensional setup](#setup-additive-gaussian-noise-in-1-dimension).
Since $\sigma$ will now vary continuously, we write the density of $x_{\sigma}$ as $p(x; \sigma)$ rather than $p_{\sigma}$.


We can show that:

$$
\frac{\partial p}{\partial \sigma} = \sigma \frac{\partial^2 p}{\partial x^2} \qquad (9)
$$

[Proof](proofs/how-p-varies-with-sigma.md)

Now suppose each sample moves according to the ODE $\frac{dx}{d\sigma} = v(x, \sigma)$ for some smooth function $v$, and let $q(x; \sigma)$ be the density of the moving samples at level $\sigma$. The continuity equation says that:

$$
\frac{\partial q}{\partial \sigma} = -\frac{\partial}{\partial x} (v q) \qquad (12)
$$

Conversely, among solutions with $vq \to 0$ as $x \to -\infty$, (12) has only one with a given starting density $q(\cdot; \sigma_0)$. So a solution with $vq \to 0$ is the density of the moving samples if and only if it has the right density at $\sigma_0$.

This is a standard result in fluid dynamics; here is a [sketch proof](proofs/continuity-equation.md).

To sample from $p_0$, we will sample from $p(x; \sigma)$ for very large $\sigma$ and evolve this sample according to some $v(x, \sigma)$.
We need to choose $v(x, \sigma)$ such that if $x(\sigma_0)$ has density $p(\cdot; \sigma_0)$, then $x(\sigma)$ has density $p(\cdot; \sigma)$ for all $\sigma$.
Combining the previous results, we find that the only choice of $v$ is:

$$
v(x, \sigma) = -\sigma \frac{\partial}{\partial x} \log{p(x; \sigma)} \qquad (13)
$$

[Proof](proofs/how-x-varies-with-sigma.md)

#### Application

Combining (1) and (7), we can write the velocity (13) that keeps the samples' density equal to $p$ in terms of the optimal denoiser:

$$
v(x, \sigma) = \frac{x - D(x; \sigma)}{\sigma}
$$

Therefore, if we know $D$, we can use standard techniques for numerically solving differential equations to evolve a sample from pure noise with high $\sigma$ into an approximate sample from $p_0$. This is an approximation for three reasons:

1. We usually do not know the optimal denoiser exactly; it has to be trained from data using the procedure in [Training a denoiser](#training-a-denoiser).
2. We do not solve the differential equation exactly, so we introduce some truncation error.
3. The initial sample is an approximation, using that $p(x; \sigma)$ is approximately $N(0, \sigma^2)$ for sufficiently large $\sigma$.

The fitted denoiser can be expensive to compute, so we would like to use solvers that minimise the number of function evaluations (NFE) of $D_{\theta}$. This is a trade-off against choosing a method that minimises truncation error. [Karras et al. (2022)](https://arxiv.org/abs/2206.00364) suggest that Heun's 2nd order method provides "an excellent tradeoff between truncation error and NFE".