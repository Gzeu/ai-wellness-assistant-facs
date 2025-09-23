#!/usr/bin/env python3
"""Setup script for AI Wellness Assistant - FACS."""

from setuptools import setup, find_packages
import os

# Read the contents of README file
this_directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

# Read requirements
with open('requirements.txt', 'r', encoding='utf-8') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="ai-wellness-assistant-facs",
    version="1.0.0",
    author="George Pricop",
    author_email="pricopgeorge@gmail.com",
    description="AI Wellness Assistant with FACS-based facial analysis for emotion detection and wellness monitoring",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Gzeu/ai-wellness-assistant-facs",
    project_urls={
        "Bug Reports": "https://github.com/Gzeu/ai-wellness-assistant-facs/issues",
        "Source": "https://github.com/Gzeu/ai-wellness-assistant-facs",
        "Documentation": "https://github.com/Gzeu/ai-wellness-assistant-facs/docs",
    },
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Healthcare Industry",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Image Recognition",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Multimedia :: Graphics :: Capture :: Digital Camera",
        "Topic :: Scientific/Engineering :: Medical Science Apps.",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.2.0",
            "pytest-cov>=2.12.0",
            "black>=21.0.0",
            "isort>=5.9.0",
            "flake8>=3.9.0",
            "mypy>=0.910",
            "pre-commit>=2.15.0",
        ],
        "api": [
            "flask>=2.0.0",
            "flask-cors>=3.0.0",
            "gunicorn>=20.1.0",
        ],
        "docs": [
            "sphinx>=4.0.0",
            "sphinx-rtd-theme>=0.5.0",
            "sphinx-autodoc-typehints>=1.12.0",
        ],
        "testing": [
            "pytest-mock>=3.6.0",
            "pytest-benchmark>=3.4.0",
            "coverage>=5.5.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "wellness-facs=src.main:main",
            "facs-analyzer=src.facs_analyzer.detector:main",
        ],
    },
    include_package_data=True,
    package_data={
        "facs_analyzer": ["models/*.pkl", "models/*.json"],
        "": ["data/**/*", "docs/**/*"],
    },
    zip_safe=False,
    keywords=[
        "facial-analysis",
        "emotion-recognition", 
        "FACS",
        "wellness",
        "computer-vision",
        "mediapipe",
        "opencv",
        "machine-learning",
        "ai",
        "health-monitoring",
        "biometrics",
        "facial-expressions",
        "stress-detection",
        "mood-analysis",
    ],
)
