Assume the setup as in [ODE formulation](../README.md#ode-formulation).

We aim to show:

$$
\frac{dx}{d\sigma} = v(x, \sigma) = -\sigma \frac{\partial}{\partial x} \log{p(x; \sigma)}
$$

First, we can show that:

$$
\frac{\partial p}{\partial \sigma} = \sigma \frac{\partial^2 p}{\partial x^2} \qquad (10)
$$

[Proof](how-p-varies-with-sigma.md)

Next, suppose each sample moves according to the ODE $\frac{dx}{d\sigma} = v(x, \sigma)$ for some smooth function $v$, and let $q(x; \sigma)$ be the density of the moving samples at level $\sigma$. The continuity equation says that:

$$
\frac{\partial q}{\partial \sigma} = -\frac{\partial}{\partial x} (v q) \qquad (13)
$$

Conversely, among solutions with $vq \to 0$ as $x \to -\infty$, (13) has only one with a given starting density $q(\cdot; \sigma_0)$. So a solution with $vq \to 0$ is the density of the moving samples if and only if it has the right density at $\sigma_0$.

This is a standard result in fluid dynamics; here is a [sketch proof](continuity-equation.md).

Now, suppose the samples have density $p$ at every $\sigma$, so $q = p$ in the continuity equation (13). We solve for $v$ to find all possible candidate velocities. Substituting (10) gives:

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

All statements reverse. Therefore, if $v$ takes this form, $p$ is a solution to the continuity equation (13).

Substituting this formula for $v$ gives $vp = -\sigma \frac{\partial p}{\partial x}$, which tends to 0 as $x \to -\infty$, as above.

By the uniqueness statement above, $p(x; \sigma)$ is indeed the density of the moving samples at every $\sigma$ when the samples start with density $p(\cdot; \sigma_0)$ at $\sigma_0$.