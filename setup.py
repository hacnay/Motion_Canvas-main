"""
Setup script for Motion Canvas V-2
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="motion-canvas",
    version="2.0",
    author="Subhang",
    author_email="",
    description="Interactive drawing application using hand gestures",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/hacnay/Motion_Canvas",
    packages=find_packages(exclude=['tests', 'docs']),
    include_package_data=True,
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Multimedia :: Graphics",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "opencv-python>=4.8.0,<5.0.0",
        "numpy>=1.24.0,<2.0.0",
        "mediapipe>=0.10.0,<1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "motion-canvas=motion_canvas.main:main",
            "motioncanvas=motion_canvas.main:main",
        ],
    },
)
