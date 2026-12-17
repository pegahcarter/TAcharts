#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
""" The recurrence y[t] = b * y[t - 1] + a * u[t], solved in numpy.

Within a block of values that starts from the carry y = c,

    y[j] = a * b**j * cumsum(b**-i * u[i])[j] + b**(j + 1) * c

The rounding error at each step is about eps * a**-2 times the recent |y|, as in a
sequential loop, because b**j scales the cumulative sum back down.  The carries
from block to block follow the same recurrence with decay b**B, so they are solved
the same way, until the decay is small enough to cut the recurrence off.
"""
from __future__ import absolute_import, division, print_function, unicode_literals

import math

import numpy as np

_BLOCK = 32
# b**-j stays below 2**_MAX_GROWTH, so with |u| < 2**512 every product and block
# sum stays finite
_MAX_GROWTH = 100
# With b at most this, y[t - 2] enters y[t] scaled by b**2 <= 2**-60, below the
# rounding of y[t] itself
_NEGLIGIBLE = 2.0 ** -30


def _in_range(u):
    """ True if every value of `u` is finite and below 2**512 in magnitude """

    with np.errstate(over="ignore"):
        return math.isfinite(u @ u)


def _scan(u, a, b, y0):
    """ y[t] = b * y[t - 1] + a * u[t] with y[-1] = y0, for 0 <= b < 1, a > 0, and
    `u` and `y0` _in_range. """

    N = len(u)
    if N == 0:
        return np.empty(0)
    if b <= _NEGLIGIBLE:
        y = a * u
        y[0] += b * y0
        y[1:] += b * y[:-1]
        return y

    B = min(_BLOCK, int(_MAX_GROWTH / -math.log2(b)))
    m = -(-N // B)
    full = N // B
    powers = b ** np.arange(B)

    buf = np.empty((m, B))
    blocks = u[: full * B].reshape(full, B)
    np.multiply(blocks, 1.0 / powers, out=buf[:full])
    if full < m:
        tail = N - full * B
        np.multiply(u[full * B :], 1.0 / powers[:tail], out=buf[full, :tail])
        buf[full, tail:] = 0

    # carries[k] is y just before block k; every block but the last is whole
    carries = np.empty(m)
    carries[0] = y0
    if m > 1:
        ends = a * blocks[: m - 1].dot(powers[::-1])
        carries[1:] = _scan(ends, 1.0, b ** B, y0)

    # b**(j + 1) * c == a * b**j * (c * b / a), so the carry enters the cumsum
    buf[:, 0] += carries * (b / a)
    np.cumsum(buf, axis=1, out=buf)
    buf *= a * powers
    return buf.ravel()[:N]

