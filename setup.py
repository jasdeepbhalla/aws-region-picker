#!/usr/bin/env python3
"""Setup script for aws-region-picker."""

from setuptools import setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="aws-region-picker",
    version="1.0.0",
    description="A lightweight tool to recommend optimal AWS regions based on latency, cost, and geography",
    long_description=long_description,
    long_description_content_type="text/markdown",
    py_modules=["aws_region_picker"],
    python_requires=">=3.6",
    entry_points={
        "console_scripts": [
            "aws-region-picker=aws_region_picker:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: System :: Systems Administration",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
