import numpy as np
from scipy.stats import norm

def black_scholes_delta(S, K, T, r, sigma, option_type):
    if T <= 0 or sigma <= 0:
        return None

    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))

    return norm.cdf(d1) if option_type == 'call' else norm.cdf(d1) - 1
