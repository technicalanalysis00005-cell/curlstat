from setuptools import setup, find_packages

setup(
    name="curlstat",
    version="1.0.0",
    description="CLI tool that shows HTTP connection timing breakdown as a visual bar chart",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="curlstat contributors",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.7",
    entry_points={
        "console_scripts": [
            "curlstat=curlstat.__main__:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: System :: Networking",
        "Topic :: Utilities",
    ],
)
