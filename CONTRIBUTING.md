# Contributing to AI Wellness Assistant - FACS

We welcome contributions to the AI Wellness Assistant project! This document provides guidelines for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Documentation](#documentation)

## Code of Conduct

This project adheres to a code of conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to [pricopgeorge@gmail.com](mailto:pricopgeorge@gmail.com).

## Getting Started

### Prerequisites

- Python 3.8+
- Git
- Virtual environment (recommended)

### Development Setup

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/ai-wellness-assistant-facs.git
   cd ai-wellness-assistant-facs
   ```

3. **Set up virtual environment**:
   ```bash
   python -m venv wellness_env
   source wellness_env/bin/activate  # On Windows: wellness_env\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```

5. **Set up pre-commit hooks** (optional but recommended):
   ```bash
   pip install pre-commit
   pre-commit install
   ```

## How to Contribute

### Reporting Bugs

- Use the GitHub issue tracker
- Check if the issue already exists
- Provide detailed information:
  - OS and Python version
  - Steps to reproduce
  - Expected vs actual behavior
  - Error messages and stack traces

### Suggesting Features

- Use GitHub issues with the "enhancement" label
- Provide clear description of the feature
- Explain the use case and benefits
- Consider implementation complexity

### Code Contributions

1. **Find an issue** to work on or create one
2. **Comment** on the issue to let others know you're working on it
3. **Create a branch** from main:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Make your changes**
5. **Test your changes**
6. **Submit a pull request**

## Pull Request Process

1. **Update documentation** if needed
2. **Add tests** for new functionality
3. **Ensure all tests pass**:
   ```bash
   pytest tests/
   ```
4. **Update the CHANGELOG.md** with your changes
5. **Follow the pull request template**
6. **Request review** from maintainers

### Pull Request Guidelines

- Keep changes focused and atomic
- Write clear, descriptive commit messages
- Include tests for new features
- Update documentation as needed
- Ensure backwards compatibility when possible

## Coding Standards

### Python Style Guide

- Follow **PEP 8** style guide
- Use **Black** for code formatting:
  ```bash
  black src/ tests/
  ```
- Use **isort** for import sorting:
  ```bash
  isort src/ tests/
  ```
- Use **flake8** for linting:
  ```bash
  flake8 src/ tests/
  ```

### Code Quality

- Write self-documenting code
- Add docstrings to all public functions and classes
- Use type hints where appropriate
- Keep functions small and focused
- Follow SOLID principles

### Documentation Strings

```python
def analyze_facial_expression(image: np.ndarray, model_path: str) -> Dict[str, float]:
    """
    Analyze facial expression from an image.
    
    Args:
        image: Input image as numpy array
        model_path: Path to the trained model
        
    Returns:
        Dictionary containing emotion probabilities
        
    Raises:
        ValueError: If image is invalid
        FileNotFoundError: If model file doesn't exist
    """
    pass
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_detector.py

# Run with verbose output
pytest -v
```

### Writing Tests

- Write tests for all new functionality
- Use descriptive test names
- Test edge cases and error conditions
- Mock external dependencies
- Aim for high test coverage (>80%)

### Test Structure

```python
import pytest
from src.facs_analyzer.detector import FacsDetector

class TestFacsDetector:
    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.detector = FacsDetector()
    
    def test_analyze_valid_image(self):
        """Test analysis with valid image input."""
        # Test implementation
        pass
    
    def test_analyze_invalid_image(self):
        """Test analysis with invalid image input."""
        with pytest.raises(ValueError):
            # Test implementation
            pass
```

## Documentation

### Types of Documentation

- **Code comments**: Explain complex logic
- **Docstrings**: Document functions, classes, and modules
- **README updates**: Keep installation and usage instructions current
- **API documentation**: Document public interfaces
- **Examples**: Provide usage examples

### Documentation Standards

- Use clear, concise language
- Provide examples where helpful
- Keep documentation up to date with code changes
- Use proper markdown formatting

## Development Workflow

### Branch Naming Convention

- `feature/description` - New features
- `bugfix/description` - Bug fixes
- `docs/description` - Documentation updates
- `refactor/description` - Code refactoring
- `test/description` - Test improvements

### Commit Message Format

```
type(scope): short description

Longer description if needed

Fixes #issue_number
```

Types: feat, fix, docs, style, refactor, test, chore

### Example Commit Messages

```
feat(detector): add support for video input

Implement video frame processing with MediaPipe
for real-time facial analysis.

Fixes #123
```

## Release Process

1. Update version numbers
2. Update CHANGELOG.md
3. Create release notes
4. Tag the release
5. Deploy to PyPI (maintainers only)

## Getting Help

- **GitHub Issues**: For bug reports and feature requests
- **Discussions**: For questions and general discussion
- **Email**: [pricopgeorge@gmail.com](mailto:pricopgeorge@gmail.com) for private matters

## Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes
- Project documentation

Thank you for contributing to AI Wellness Assistant - FACS!
