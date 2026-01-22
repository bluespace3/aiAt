#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
常驻桌面AI宠物 - 安装脚本
"""

from setuptools import setup, find_packages
import os

# 读取README
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# 读取requirements
def read_requirements():
    requirements = []
    if os.path.exists("requirements.txt"):
        with open("requirements.txt", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and not line.startswith("tkinter") and not line.startswith("platform"):
                    requirements.append(line)
    return requirements

setup(
    name="desktop-ai-pet",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="常驻桌面AI宠物应用",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/desktop-ai-pet",
    packages=find_packages(),
    package_dir={"": "."},
    include_package_data=True,
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Sound/Audio :: Speech",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    entry_points={
        "console_scripts": [
            "ai-pet=src.main:main",
        ],
    },
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "flake8>=5.0.0",
            "black>=22.0.0",
            "mypy>=0.971",
        ],
    },
)