# Phase 9 Controlled Component Reproduction

Datasets: gaussian, real:sift_base.fvecs, sparse
Seeds: 40, 41

This run measures implemented scalar quantizers, rotation, global calibration, and per-vector norm renormalization. It is component-level empirical evidence, not a full reproduction of the TurboQuant paper.

| Dataset | Method | Dimension | Bits | Normalized MSE | 95% CI | Cosine | Norm error |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gaussian | gaussian_lloyd_max_rotated | 64 | 1 | 3.534898e-01 | [3.467667e-01, 3.602129e-01] | 0.804084 | 2.023314e-01 |
| gaussian | gaussian_lloyd_max_rotated | 64 | 4 | 9.197884e-03 | [8.373051e-03, 1.002272e-02] | 0.995546 | 1.373727e-02 |
| gaussian | gaussian_lloyd_max_rotated | 128 | 1 | 3.593200e-01 | [3.247168e-01, 3.939233e-01] | 0.800430 | 2.023320e-01 |
| gaussian | gaussian_lloyd_max_rotated | 128 | 4 | 9.144871e-03 | [7.838207e-03, 1.045153e-02] | 0.995487 | 9.955350e-03 |
| gaussian | spherical_calibrated | 64 | 1 | 3.534949e-01 | [3.470085e-01, 3.599814e-01] | 0.804084 | 2.024980e-01 |
| gaussian | spherical_calibrated | 64 | 4 | 9.123711e-03 | [8.826768e-03, 9.420653e-03] | 0.995568 | 1.286623e-02 |
| gaussian | spherical_calibrated | 128 | 1 | 3.593140e-01 | [3.246106e-01, 3.940174e-01] | 0.800430 | 1.992034e-01 |
| gaussian | spherical_calibrated | 128 | 4 | 9.136001e-03 | [7.590796e-03, 1.068121e-02] | 0.995493 | 1.005445e-02 |
| gaussian | spherical_no_rotation | 64 | 1 | 3.613050e-01 | [3.061699e-01, 4.164400e-01] | 0.799186 | 1.990674e-01 |
| gaussian | spherical_no_rotation | 64 | 4 | 9.109027e-03 | [7.693095e-03, 1.052496e-02] | 0.995581 | 1.369218e-02 |
| gaussian | spherical_no_rotation | 128 | 1 | 3.598470e-01 | [3.359854e-01, 3.837086e-01] | 0.800096 | 2.006889e-01 |
| gaussian | spherical_no_rotation | 128 | 4 | 9.094848e-03 | [8.758929e-03, 9.430768e-03] | 0.995512 | 1.003155e-02 |
| gaussian | spherical_rotated | 64 | 1 | 3.534586e-01 | [3.467084e-01, 3.602088e-01] | 0.804084 | 1.990674e-01 |
| gaussian | spherical_rotated | 64 | 4 | 9.108589e-03 | [8.991458e-03, 9.225720e-03] | 0.995568 | 1.263493e-02 |
| gaussian | spherical_rotated | 128 | 1 | 3.593137e-01 | [3.246396e-01, 3.939877e-01] | 0.800430 | 2.006888e-01 |
| gaussian | spherical_rotated | 128 | 4 | 9.122557e-03 | [7.586529e-03, 1.065858e-02] | 0.995493 | 9.401258e-03 |
| gaussian | spherical_unit_renorm | 64 | 1 | 3.918317e-01 | [3.834032e-01, 4.002602e-01] | 0.804084 | 3.329478e-08 |
| gaussian | spherical_unit_renorm | 64 | 4 | 8.863655e-03 | [8.139136e-03, 9.588174e-03] | 0.995568 | 3.841706e-08 |
| gaussian | spherical_unit_renorm | 128 | 1 | 3.991408e-01 | [3.557606e-01, 4.425210e-01] | 0.800430 | 3.050081e-08 |
| gaussian | spherical_unit_renorm | 128 | 4 | 9.013870e-03 | [7.441774e-03, 1.058597e-02] | 0.995493 | 3.725290e-08 |
| gaussian | uniform_rotated | 64 | 1 | 1.056733e+01 | [1.053362e+01, 1.060104e+01] | 0.804084 | 3.000000e+00 |
| gaussian | uniform_rotated | 64 | 4 | 2.377005e-02 | [2.372422e-02, 2.381589e-02] | 0.988521 | 1.876414e-02 |
| gaussian | uniform_rotated | 128 | 1 | 1.059656e+01 | [1.042303e+01, 1.077009e+01] | 0.800430 | 3.000000e+00 |
| gaussian | uniform_rotated | 128 | 4 | 2.348804e-02 | [2.347360e-02, 2.350247e-02] | 0.988548 | 1.460622e-02 |
| real:sift_base.fvecs | gaussian_lloyd_max_rotated | 128 | 1 | 3.725381e-01 | [2.622604e-01, 4.828159e-01] | 0.792144 | 2.023320e-01 |
| real:sift_base.fvecs | gaussian_lloyd_max_rotated | 128 | 4 | 1.165943e-02 | [-1.318252e-02, 3.650138e-02] | 0.994292 | 1.566482e-02 |
| real:sift_base.fvecs | spherical_calibrated | 128 | 1 | 3.724930e-01 | [2.631127e-01, 4.818732e-01] | 0.792144 | 2.093324e-01 |
| real:sift_base.fvecs | spherical_calibrated | 128 | 4 | 1.176063e-02 | [-1.415919e-02, 3.768046e-02] | 0.994216 | 1.343620e-02 |
| real:sift_base.fvecs | spherical_no_rotation | 128 | 1 | 6.816614e-01 | [5.548808e-01, 8.084420e-01] | 0.598789 | 2.006885e-01 |
| real:sift_base.fvecs | spherical_no_rotation | 128 | 4 | 1.239037e-02 | [6.080137e-03, 1.870061e-02] | 0.994264 | 2.504676e-02 |
| real:sift_base.fvecs | spherical_rotated | 128 | 1 | 3.725589e-01 | [2.620540e-01, 4.830639e-01] | 0.792144 | 2.006888e-01 |
| real:sift_base.fvecs | spherical_rotated | 128 | 4 | 1.180055e-02 | [-1.470306e-02, 3.830415e-02] | 0.994216 | 1.534902e-02 |
| real:sift_base.fvecs | spherical_unit_renorm | 128 | 1 | 4.157116e-01 | [2.774612e-01, 5.539620e-01] | 0.792144 | 2.421439e-08 |
| real:sift_base.fvecs | spherical_unit_renorm | 128 | 4 | 1.156782e-02 | [-1.348531e-02, 3.662096e-02] | 0.994216 | 3.329478e-08 |
| real:sift_base.fvecs | uniform_rotated | 128 | 1 | 1.066285e+01 | [1.010985e+01, 1.121584e+01] | 0.792144 | 3.000000e+00 |
| real:sift_base.fvecs | uniform_rotated | 128 | 4 | 2.366456e-02 | [2.256264e-02, 2.476648e-02] | 0.988417 | 1.370491e-02 |
| sparse | gaussian_lloyd_max_rotated | 64 | 1 | 3.551379e-01 | [3.354268e-01, 3.748490e-01] | 0.803051 | 2.023314e-01 |
| sparse | gaussian_lloyd_max_rotated | 64 | 4 | 9.011355e-03 | [7.702793e-03, 1.031992e-02] | 0.995620 | 1.281780e-02 |
| sparse | gaussian_lloyd_max_rotated | 128 | 1 | 3.637778e-01 | [3.083338e-01, 4.192217e-01] | 0.797635 | 2.023320e-01 |
| sparse | gaussian_lloyd_max_rotated | 128 | 4 | 9.526610e-03 | [6.300440e-03, 1.275278e-02] | 0.995306 | 1.030110e-02 |
| sparse | spherical_calibrated | 64 | 1 | 3.551925e-01 | [3.364067e-01, 3.739784e-01] | 0.803051 | 2.028592e-01 |
| sparse | spherical_calibrated | 64 | 4 | 8.884381e-03 | [6.787382e-03, 1.098138e-02] | 0.995692 | 1.361663e-02 |
| sparse | spherical_calibrated | 128 | 1 | 3.638103e-01 | [3.080647e-01, 4.195559e-01] | 0.797635 | 1.963596e-01 |
| sparse | spherical_calibrated | 128 | 4 | 9.510548e-03 | [5.965748e-03, 1.305535e-02] | 0.995316 | 1.122312e-02 |
| sparse | spherical_no_rotation | 64 | 1 | 1.170476e+00 | [1.129899e+00, 1.211053e+00] | 0.294043 | 1.990679e-01 |
| sparse | spherical_no_rotation | 64 | 4 | 1.481465e-01 | [9.098388e-02, 2.053091e-01] | 0.949007 | 2.663887e-01 |
| sparse | spherical_no_rotation | 128 | 1 | 1.255309e+00 | [1.243324e+00, 1.267294e+00] | 0.239950 | 2.006894e-01 |
| sparse | spherical_no_rotation | 128 | 4 | 2.262254e-01 | [2.023012e-01, 2.501495e-01] | 0.923456 | 3.557180e-01 |
| sparse | spherical_rotated | 64 | 1 | 3.551134e-01 | [3.353216e-01, 3.749052e-01] | 0.803051 | 1.990674e-01 |
| sparse | spherical_rotated | 64 | 4 | 8.876932e-03 | [6.903376e-03, 1.085049e-02] | 0.995692 | 1.357712e-02 |
| sparse | spherical_rotated | 128 | 1 | 3.637805e-01 | [3.082220e-01, 4.193391e-01] | 0.797635 | 2.006888e-01 |
| sparse | spherical_rotated | 128 | 4 | 9.509363e-03 | [6.010542e-03, 1.300818e-02] | 0.995316 | 1.067320e-02 |
| sparse | spherical_unit_renorm | 64 | 1 | 3.938978e-01 | [3.691872e-01, 4.186084e-01] | 0.803051 | 4.004687e-08 |
| sparse | spherical_unit_renorm | 64 | 4 | 8.615611e-03 | [7.069963e-03, 1.016126e-02] | 0.995692 | 4.121102e-08 |
| sparse | spherical_unit_renorm | 128 | 1 | 4.047292e-01 | [3.352214e-01, 4.742369e-01] | 0.797635 | 3.632158e-08 |
| sparse | spherical_unit_renorm | 128 | 4 | 9.368199e-03 | [6.049917e-03, 1.268648e-02] | 0.995316 | 4.074536e-08 |
| sparse | uniform_rotated | 64 | 1 | 1.057559e+01 | [1.047675e+01, 1.067443e+01] | 0.803051 | 3.000000e+00 |
| sparse | uniform_rotated | 64 | 4 | 2.370749e-02 | [2.000051e-02, 2.741446e-02] | 0.988504 | 1.804519e-02 |
| sparse | uniform_rotated | 128 | 1 | 1.061892e+01 | [1.034089e+01, 1.089694e+01] | 0.797635 | 3.000000e+00 |
| sparse | uniform_rotated | 128 | 4 | 2.375029e-02 | [2.237114e-02, 2.512945e-02] | 0.988449 | 1.552420e-02 |

RaBitQ, production kernels, and exact paper figure/table protocols remain unimplemented.
