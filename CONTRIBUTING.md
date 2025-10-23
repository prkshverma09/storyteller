# Contributing to StoryTeller

Thank you for your interest in contributing to StoryTeller! We welcome contributions from the community and are grateful for your help in making this project better.

## How to Contribute

### Reporting Issues

If you find a bug or have a feature request, please:

1. Check if the issue already exists in our [Issues](https://github.com/yourusername/storyteller/issues) page
2. Create a new issue with:
   - A clear, descriptive title
   - Detailed description of the problem or feature request
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - Environment details (Python version, OS, etc.)

### Contributing Code

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
   - Follow the existing code style
   - Add tests for new functionality
   - Update documentation as needed
4. **Test your changes**
   ```bash
   pip install -r requirements-dev.txt
   pytest
   black src/
   isort src/
   flake8 src/
   ```
5. **Commit your changes**
   ```bash
   git commit -m "Add: brief description of your changes"
   ```
6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```
7. **Create a Pull Request**

## Development Setup

### Prerequisites

- Python 3.8 or higher
- Git
- Deepgram API key (for testing)

### Setup

```bash
# Clone your fork
git clone https://github.com/yourusername/storyteller.git
cd storyteller

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install

# Set up environment variables
cp env.example .env
# Edit .env with your Deepgram API key
```

### Code Style

We use the following tools to maintain code quality:

- **Black** for code formatting
- **isort** for import sorting
- **flake8** for linting
- **mypy** for type checking
- **pytest** for testing

Run these before committing:
```bash
black src/
isort src/
flake8 src/
mypy src/
pytest
```

### Testing

- Write tests for new functionality
- Ensure all tests pass
- Aim for good test coverage
- Use descriptive test names

### Documentation

- Update README.md for user-facing changes
- Add docstrings for new functions/classes
- Update API documentation as needed
- Include examples for new features

## Types of Contributions

### Bug Fixes
- Fix existing issues
- Improve error handling
- Add better validation

### Features
- New voice models support
- Additional audio formats
- Enhanced script processing
- UI improvements

### Documentation
- Improve README
- Add tutorials
- API documentation
- Code comments

### Testing
- Add test cases
- Improve test coverage
- Performance testing

## Pull Request Guidelines

### Before Submitting

- [ ] Code follows the project's style guidelines
- [ ] All tests pass
- [ ] Documentation is updated
- [ ] Commit messages are clear and descriptive
- [ ] PR description explains the changes and motivation

### PR Description Template

```markdown
## Description
Brief description of the changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Test improvement
- [ ] Other (please describe)

## Testing
- [ ] Tests pass locally
- [ ] New tests added (if applicable)
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes (or documented)
```

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inspiring community for all. We pledge to:

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Respect different viewpoints and experiences
- Show empathy towards other community members

### Expected Behavior

- Use welcoming and inclusive language
- Be respectful of differing viewpoints
- Accept constructive criticism gracefully
- Focus on what's best for the community
- Show empathy towards other community members

### Unacceptable Behavior

- Harassment, trolling, or inappropriate comments
- Personal attacks or political discussions
- Public or private harassment
- Publishing private information without permission
- Other unprofessional conduct

## Getting Help

If you need help:

- Check the [Documentation](docs/)
- Look at existing [Issues](https://github.com/yourusername/storyteller/issues)
- Start a [Discussion](https://github.com/yourusername/storyteller/discussions)
- Contact maintainers

## Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Project documentation

Thank you for contributing to StoryTeller! 🎭
