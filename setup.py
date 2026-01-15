"""
YOLO 手势识别系统安装脚本
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="yolo-gesture-recognition",
    version="2.0.0",
    author="azrael-hao",
    author_email="your.email@example.com",
    description="基于 YOLO11 + 人脸识别的特定人员手势动作识别系统",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/azrael-hao/yolo",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Image Recognition",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "yolo-gesture=tools.realtime_quick_start:main",
            "yolo-gesture-cli=tools.gesture_cli:main",
            "yolo-gesture-test=tools.quick_test:main",
        ],
    },
)
