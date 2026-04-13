# Contributing

Thank you for your interest in contributing to the WhatsApp AI Bot project! This guide provides instructions for contributing code, documentation, and ideas.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
- [Development Workflow](#development-workflow)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Commit Guidelines](#commit-guidelines)
- [Issue Reporting](#issue-reporting)
- [Types of Contributions](#types-of-contributions)

---

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive experience for everyone. Please:

- Use welcoming and inclusive language
- Be respectful of differing viewpoints and experiences
- Gracefully accept constructive criticism
- Focus on what is best for the community
- Show empathy towards other community members

### Unacceptable Behavior

- Harassment or intimidation
- Discriminatory jokes and language
- Sharing private information without consent
- Other unethical conduct

---

## Getting Started

### 1. Fork the Repository

Click the **Fork** button at the top right of the repository page.

### 2. Clone Your Fork

```bash
git clone https://github.com/YOUR_USERNAME/05-WhatsappAIBot.git
cd 05-WhatsappAIBot
```

### 3. Set Up Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your configuration
```

### 4. Create a Branch

```bash
git checkout -b feature/your-feature-name
```

---

## How to Contribute

### Reporting Bugs

**Before submitting a bug report:**

- Check existing issues to avoid duplicates
- Try to reproduce with the latest version
- Gather information: error messages, logs, steps to reproduce

**Submit a bug report:**

1. Open an issue using the **Bug Report** template
2. Include:
   - Clear, descriptive title
   - Detailed description
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Environment details (OS, Python version, Docker version)
   - Screenshots or logs if applicable

### Suggesting Features

**Before suggesting a feature:**

- Check existing issues and roadmap
- Consider if it aligns with project goals

**Submit a feature request:**

1. Open an issue using the **Feature Request** template
2. Include:
   - Clear description of the feature
   - Use case or problem it solves
   - Proposed solution (if you have one)
   - Examples of how it would work

### Contributing Code

1. **Find or create an issue** to work on
2. **Fork the repository** and create a branch
3. **Implement your changes** following coding standards
4. **Test your changes** thoroughly
5. **Update documentation** if needed
6. **Submit a pull request**

### Improving Documentation

Documentation improvements are always welcome:

- Fix typos or clarify existing docs
- Add missing sections
- Translate documentation
- Add examples and tutorials

---

## Development Workflow

### Branch Naming Convention

```
feature/add-new-llm-provider
fix/webhook-validation-error
docs/update-installation-guide
refactor/extract-helper-functions
test/add-unit-tests
chore/update-dependencies
```

### Making Changes

```bash
# Ensure you're on the latest main
git checkout main
git pull origin main

# Create feature branch
git checkout -b feature/your-feature

# Make changes and commit
git add .
git commit -m "feat(llm): add Anthropic support"

# Push to your fork
git push origin feature/your-feature
```

### Keeping Your Fork Updated

```bash
# Add upstream remote
git remote add upstream https://github.com/GabrielDLobo/05-WhatsappAIBot.git

# Fetch upstream changes
git fetch upstream

# Rebase your branch
git checkout main
git rebase upstream/main
git push origin main
```

---

## Pull Request Process

### Before Submitting

- [ ] Code follows project's coding standards
- [ ] All tests pass (if applicable)
- [ ] Documentation is updated
- [ ] Commit messages follow guidelines
- [ ] Branch is up to date with main

### Submitting a PR

1. **Go to the original repository**
2. **Click "New Pull Request"**
3. **Select your fork and branch**
4. **Fill out the PR template:**

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
How did you test these changes?

## Screenshots (if applicable)
Add screenshots of UI changes

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
```

### PR Review Process

1. **Maintainer reviews PR**
   - Code quality
   - Functionality
   - Testing
   - Documentation
2. **Feedback provided** (if needed)
3. **Changes requested** (if needed)
4. **PR approved and merged**

### After Merge

- Delete your feature branch
- Update your fork from upstream
- Celebrate! 🎉

---

## Coding Standards

### Python Code

Follow the project's [Guidelines & Standards](guidelines.md):

- **PEP 8** style guide
- **4 spaces** indentation
- **Type hints** for all functions
- **Docstrings** for all public functions
- **Maximum line length**: 120 characters

### Example Function

```python
from typing import Optional
import requests

def send_whatsapp_message(number: str, text: str) -> Optional[requests.Response]:
    """Send a text message to a WhatsApp number using Evolution API.
    
    Args:
        number: WhatsApp phone number in international format.
        text: Message text to send.
    
    Returns:
        Response object if successful, None otherwise.
    """
    url = f'{EVOLUTION_API_URL}/message/sendText/{EVOLUTION_INSTANCE_NAME}'
    
    headers = {
        'apikey': EVOLUTION_AUTHENTICATION_API_KEY,
        'Content-Type': 'application/json'
    }
    
    payload = {
        'number': number,
        'text': text,
    }
    
    try:
        response = requests.post(url=url, json=payload, headers=headers)
        return response
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to send message to {number}: {str(e)}")
        return None
```

### Code Formatting

Use **Black** for automatic formatting:

```bash
pip install black
black .
```

### Import Order

```python
# 1. Standard library
import os
import asyncio
from typing import Dict, Any

# 2. Third-party
import requests
from fastapi import FastAPI

# 3. Local application
from config import LLM_PROVIDER
from memory import get_session_history
```

---

## Commit Guidelines

### Conventional Commits

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>(<scope>): <description>

[optional body]

[optional footer(s)]
```

### Types

| Type | Description | Example |
|------|-------------|---------|
| `feat` | New feature | `feat(llm): add Groq provider support` |
| `fix` | Bug fix | `fix(buffer): prevent duplicate message processing` |
| `docs` | Documentation | `docs(readme): update installation instructions` |
| `style` | Code style | `style: format code with Black` |
| `refactor` | Refactoring | `refactor(chains): extract helper functions` |
| `test` | Tests | `test(webhook): add unit tests` |
| `chore` | Maintenance | `chore: update dependencies` |
| `perf` | Performance | `perf(vectorstore): optimize chunking strategy` |
| `ci` | CI/CD | `ci: add GitHub Actions workflow` |
| `build` | Build system | `build: update Dockerfile` |

### Scope Examples

- `llm` - LLM provider changes
- `buffer` - Message buffering
- `webhook` - Webhook handling
- `rag` - RAG system
- `vectorstore` - Vector store
- `config` - Configuration
- `prompts` - Prompt templates
- `docs` - Documentation
- `docker` - Docker configuration

### Commit Message Examples

```bash
feat(llm): add Anthropic Claude provider support

Add support for Anthropic's Claude models as an alternative LLM provider.
Users can now set LLM_PROVIDER=anthropic in .env to use Claude.

Closes #42
```

```bash
fix(buffer): reset debounce timer on new message

Prevent premature message processing by resetting the debounce
timer when new messages arrive within the debounce window.

Fixes #38
```

```bash
docs(installation): add Windows WSL2 instructions

Add detailed instructions for setting up the project on Windows
using WSL2, including Docker Desktop configuration.
```

---

## Issue Reporting

### Issue Template

When creating an issue, use the appropriate template:

#### Bug Report

```markdown
**Describe the bug**
Clear description of the bug

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '....'
3. See error

**Expected behavior**
What should happen

**Logs**
Add relevant logs

**Environment:**
- OS: [e.g. Ubuntu 22.04]
- Docker: [e.g. 24.0.5]
- Python: [e.g. 3.13]

**Additional context**
Any other details
```

#### Feature Request

```markdown
**Is your feature request related to a problem?**
Describe the problem

**Describe the solution you'd like**
Describe what you want to happen

**Describe alternatives considered**
Other solutions you've considered

**Additional context**
Any other details or mockups
```

---

## Types of Contributions

### 1. Code Contributions

- Bug fixes
- New features
- Performance improvements
- Test coverage

### 2. Documentation

- Fix typos
- Add missing sections
- Improve clarity
- Add examples

### 3. Testing

- Write unit tests
- Write integration tests
- Manual testing procedures
- Performance benchmarks

### 4. Design

- UI/UX improvements
- Architecture diagrams
- Flow charts
- Logo or branding

### 5. Community

- Answer questions
- Review PRs
- Triage issues
- Spread the word

---

## First-Time Contributors

### Good First Issues

Look for issues labeled `good first issue`:

- These are beginner-friendly
- Clear requirements
- Good for learning the codebase

### Getting Help

- **Questions**: Open a discussion or comment on an issue
- **Code review**: Ask for feedback on a draft PR
- **Guidance**: Tag maintainers for assistance

### Contribution Steps

1. Find a `good first issue`
2. Comment that you'd like to work on it
3. Fork and create a branch
4. Implement the fix
5. Submit a PR
6. Get it merged! 🎉

---

## Recognition

Contributors are recognized in:

- **README.md** - Contributors section
- **Release Notes** - Acknowledgments
- **GitHub Contributors** - Automatic tracking

---

## Questions?

If you have questions about contributing:

- Open a **Discussion**
- Comment on an **Issue**
- Contact maintainers

Thank you for contributing! 🙏
