# Contributing to Amtron Wallbox

First off, thank you for considering contributing to this project! It's people like you that make open source great.

## Code of Conduct

This project and everyone participating in it is governed by our [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code.

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check existing issues to avoid duplicates. When you create a bug report, include as many details as possible using the [bug report template](.github/ISSUE_TEMPLATE/bug_report.md).

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. Use the [feature request template](.github/ISSUE_TEMPLATE/feature_request.md) and provide:

- A clear and descriptive title
- A detailed description of the proposed feature
- Any relevant examples or mockups

### Pull Requests

1. **Fork** the repository
2. **Clone** your fork: `git clone https://github.com/YOUR-USERNAME/amtron-home-assistant-hacs.git`
3. **Create a branch**: `git checkout -b feature/my-new-feature`
4. **Make your changes** and commit them with clear messages
5. **Push** to your fork: `git push origin feature/my-new-feature`
6. **Open a Pull Request** using the PR template

#### Commit Message Guidelines

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `ci`: CI/CD changes
- `chore`: Maintenance tasks

**Examples:**
```
feat(sensor): add phase current sensors
fix(coordinator): handle connection timeout gracefully
docs(readme): update installation instructions
```

#### Development Setup

```bash
# Clone the repository
git clone https://github.com/daneb255/amtron-home-assistant-hacs.git
cd amtron-home-assistant-hacs

# Create a virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install pymodbus>=3.6.0
pip install homeassistant  # For testing

# Run syntax checks
python3 -m py_compile custom_components/amtron_wallbox/*.py

# Validate JSON files
python3 -c "import json; json.load(open('custom_components/amtron_wallbox/manifest.json'))"
```

#### Code Style

- Follow [PEP 8](https://pep8.org/) for Python code
- Use type hints where possible
- Write docstrings for public functions and classes
- Keep lines under 120 characters

## Project Structure

```
amtron-home-assistant-hacs/
├── custom_components/
│   └── amtron_wallbox/
│       ├── __init__.py          # Integration setup
│       ├── manifest.json        # Integration metadata
│       ├── const.py             # Constants and Modbus registers
│       ├── config_flow.py       # UI configuration flow
│       ├── coordinator.py       # Data update coordinator
│       ├── entity.py            # Base entity class
│       ├── sensor.py            # Sensor entities
│       ├── binary_sensor.py     # Binary sensor entities
│       ├── number.py            # Number entities (controls)
│       ├── select.py            # Select entities
│       ├── switch.py            # Switch entities
│       ├── strings.json         # UI strings
│       └── translations/        # Translation files
├── .github/
│   ├── workflows/               # CI/CD workflows
│   ├── ISSUE_TEMPLATE/          # Issue templates
│   └── PULL_REQUEST_TEMPLATE.md # PR template
├── tests/                       # Test files
├── hacs.json                    # HACS metadata
├── README.md                    # Project documentation
├── CONTRIBUTING.md              # This file
├── CODE_OF_CONDUCT.md           # Code of conduct
├── SECURITY.md                  # Security policy
├── CHANGELOG.md                 # Version history
└── LICENSE                      # MIT License
```

## Testing

Before submitting a PR, please:

1. Verify Python syntax: `python3 -m py_compile custom_components/amtron_wallbox/*.py`
2. Validate JSON files
3. Test with a real wallbox if possible
4. Document any testing limitations in your PR

## Questions?

Feel free to open an issue with the "question" label or reach out to the maintainers.

Thank you for contributing! 🎉
