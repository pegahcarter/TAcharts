#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-

import os.path
import codecs
import setuptools

keywords = [
  'TA',
  'technical-analysis',
  'mathematics',
  'algorithms',
  'trading',
  'statistics',
  'crypto',
  'cryptocurrency',
  'ohlc',
  'ohlcv'
]

# Get the long description from the relevant file
here = os.path.abspath(os.path.dirname(__file__))
with codecs.open(os.path.join(here, 'README.md'), encoding='utf-8') as readme:
    long_description = readme.read()
    
contributors = [
  '@rnarciso',
  '@t3ch9'
]

setuptools.setup(

    name='TAcharts',

    version='0.0.30',

    author='Carl Farterson',

    author_email='carlfarterson@gmail.com',

    license='MIT',

    description='TA Charting tool',

    keywords=keywords,

    long_description=long_description,

    long_description_content_type='text/markdown',

    url='https://github.com/carlfarterson/TAcharts',

    packages=setuptools.find_packages(),

    # pandas 1.3 imports pkg_resources when TAcharts registers its matplotlib
    # converters, and setuptools 82 no longer ships pkg_resources. numpy 1.19.3
    # and matplotlib 3.3.3 are the oldest releases with Python 3.9 wheels.
    install_requires=[
        'pandas>=1.4.0',
        'numpy>=1.19.3',
        'matplotlib>=3.3.3'
    ],

    extras_require={
        # pytest.ini sets `pythonpath`, which pytest added in 7.0.
        'test': ['pytest>=7.0.0']
    },

    classifiers=[
        'Development Status :: 3 - Alpha',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
        'Programming Language :: Python :: 3.14',
        'Programming Language :: Python :: 3.15',
        'License :: OSI Approved :: MIT License',
        'Intended Audience :: Developers'
    ],

    python_requires='>=3.9'

)
