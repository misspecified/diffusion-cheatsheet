Assume the setup as in [ODE formulation](../README.md#ode-formulation).

We aim to show two things. First, the density $q$ of the moving samples satisfies:

$$
\frac{\partial q}{\partial \sigma} = -\frac{\partial}{\partial x} (v q) \qquad (13)
$$

Second, any solution $f$ of this equation with $vf \to 0$ as $x \to -\infty$ and $f(\cdot; \sigma_0) = q(\cdot; \sigma_0)$ is equal to $q$.

#### The continuity equation

Fix a point $`(\sigma^{\ast}, x^{\ast})`$, and let $a(\sigma)$ be the trajectory of a sample passing through it, so that $`a(\sigma^{\ast}) = x^{\ast}`$ and $a'(\sigma) = v(a(\sigma), \sigma)$. This trajectory is fully determined by the ODE and the point. Therefore, different trajectories cannot cross. If they intersected at some point, following the velocity forwards and backwards would leave us on identical curves.

![Trajectories visualisation](../figures/continuity-equation-trajectories.png)

Let $X(\sigma)$ be the trajectory of a random sample. Since the trajectories never cross, if $X(\sigma)$ is at or below $a(\sigma)$ for some $\sigma$, it must be at or below $a(\sigma)$ for *all* $\sigma$.

Define $Q(x; \sigma) = \mathbb{P}(X(\sigma) \leq x)$. Then, $Q(a(\sigma); \sigma) = \mathbb{P}(X(\sigma) \leq a(\sigma))$ is constant in $\sigma$, so the trajectories are quantile curves.

Since $Q(a(\sigma); \sigma)$ is constant in $\sigma$, differentiating it using the multivariate chain rule gives:

$$
0 = \frac{d}{d\sigma} Q(a(\sigma); \sigma) = \left. \frac{\partial Q}{\partial x} \right|_{x = a(\sigma)} a'(\sigma) + \left. \frac{\partial Q}{\partial \sigma} \right|_{x = a(\sigma)}
$$

We have that:

$$
\frac{\partial Q}{\partial x} = \frac{\partial}{\partial x} \int_{-\infty}^x q(x'; \sigma) dx' = q(x; \sigma)
$$

and

$$
\frac{\partial Q}{\partial \sigma} = \frac{\partial}{\partial \sigma} \int_{-\infty}^x q(x'; \sigma) dx' = \int_{-\infty}^x \frac{\partial}{\partial \sigma} q(x'; \sigma) dx'
$$

Substituting these into the chain rule, and evaluating at $`\sigma = \sigma^{\ast}`$, where $`a(\sigma^{\ast}) = x^{\ast}`$ and $`a'(\sigma^{\ast}) = v(x^{\ast}, \sigma^{\ast})`$:

$$
v(x^{\ast}, \sigma^{\ast}) q(x^{\ast}; \sigma^{\ast}) + \int_{-\infty}^{x^{\ast}} \frac{\partial}{\partial \sigma} q(x'; \sigma^{\ast}) dx' = 0
$$

Since $`(\sigma^{\ast}, x^{\ast})`$ was arbitrary, this holds at every point $(\sigma, x)$:

$$
v(x, \sigma) q(x; \sigma) + \int_{-\infty}^{x} \frac{\partial}{\partial \sigma} q(x'; \sigma) dx' = 0
$$

Now, differentiate with respect to $x$:

$$
\frac{\partial}{\partial x} \left( v(x, \sigma) q(x; \sigma) \right) + \frac{\partial}{\partial \sigma} q(x; \sigma) = 0
$$

Rearranging this gives the result:

$$
\frac{\partial q}{\partial \sigma} = -\frac{\partial}{\partial x} (v q)
$$

#### Uniqueness

Let $F$ be the CDF of $f$.

Integrating (13) from $-\infty$ to $x$ gives:

$$
\frac{\partial}{\partial \sigma} \int_{-\infty}^x f(x'; \sigma) dx' = -\left[ v f \right]_{-\infty}^{x}
$$

Using $vf \to 0$ as $x \to -\infty$:

$$
\frac{\partial F}{\partial \sigma} = -vf
$$

Let $a(\sigma)$ be a trajectory defined by $v$, so that $a'(\sigma) = v(a(\sigma), \sigma)$. Then:

$$
\begin{aligned}
\frac{d}{d\sigma} F(a(\sigma); \sigma)
&= \left. \frac{\partial F}{\partial x} \right|_{x = a(\sigma)} a'(\sigma) + \left. \frac{\partial F}{\partial \sigma} \right|_{x = a(\sigma)} \\
&= f(a(\sigma); \sigma) a'(\sigma) - v(a(\sigma), \sigma) f(a(\sigma); \sigma) \\
&= 0
\end{aligned}
$$

So $F$ is constant along $a(\sigma)$.
$Q$ is also constant along $a(\sigma)$, by the previous non-crossing argument.

Since $F$ and $Q$ agree at $\sigma_0$, they must agree along every trajectory. Since every point lies on some trajectory, they agree everywhere. So $F = Q$ everywhere, and $f = q$.
