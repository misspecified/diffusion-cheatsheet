Assume the setup as in [ODE formulation](../README.md#ode-formulation).

We aim to show:

$$
v(x, \sigma) = -\sigma \frac{\partial}{\partial x} \log{p(x; \sigma)}
$$

First, suppose the samples have density $p$ at every $\sigma$, so $q = p$ in the continuity equation (12). We solve for $v$ to find all possible candidate velocities. Substituting (9) gives:

$$
\sigma \frac{\partial^2 p}{\partial x^2} = -\frac{\partial}{\partial x} (v p)
$$

Integrate both sides from $-\infty$ to $x$:

$$
\sigma \left[ \frac{\partial p}{\partial x} \right]_{-\infty}^{x} = -\left[ v p \right]_{-\infty}^{x}
$$

Both boundary terms at $-\infty$ vanish. On the left-hand side, $\frac{\partial p}{\partial x} \to 0$ as $x \to -\infty$, since $p$ is $p_0$ blurred by a Gaussian. On the right-hand side, from the [proof of the continuity equation](continuity-equation.md):

$$
vp + \int_{-\infty}^{x} \frac{\partial}{\partial \sigma} p(x'; \sigma) dx' = 0
$$

so $vp \to 0$ as $x \to -\infty$, since the integral tends to 0. Therefore:

$$
\sigma \frac{\partial p}{\partial x} = -vp
$$

Solving for $v$:

$$
v(x, \sigma) = -\frac{\sigma}{p(x; \sigma)} \frac{\partial p}{\partial x} = -\sigma \frac{\partial}{\partial x} \log{p(x; \sigma)}
$$

All statements reverse. Therefore, if $v$ takes this form, $p$ is a solution to the continuity equation (12).

Substituting this formula for $v$ gives $vp = -\sigma \frac{\partial p}{\partial x}$, which tends to 0 as $x \to -\infty$, as above.

By the uniqueness statement in the [ODE formulation](../README.md#ode-formulation), $p(x; \sigma)$ is indeed the density of the moving samples at every $\sigma$ when the samples start with density $p(\cdot; \sigma_0)$ at $\sigma_0$.