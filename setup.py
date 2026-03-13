from setuptools import setup, find_packages

setup(
    name="dataspec",
    version="0.1.0",
    packages=find_packages(),
    install_requires=["numpy", "pandas", "pyyaml", "matplotlib"],
    entry_points={"console_scripts": ["dataspec=dataspec.cli:main"]},
    author="Shridhar Panigrahi",
    author_email="sridharpanigrahi2006@gmail.com",
    description="A lightweight framework for scientific dataset specification and validation",
    python_requires=">=3.8",
)
