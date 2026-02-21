# Notion Assistant Test

End-to-end test repository for [Notion Assistant](https://github.com/zhangdaqian-net) — validating automated workflows that read tasks from Notion, execute code changes via AI agents, and submit pull requests.

## Overview

This repository serves as the target environment for Notion Assistant's E2E test suite. Notion Assistant is a system that:

- Reads development tasks from a Notion database
- Dispatches AI agents (Claude, Codex, Gemini) to implement code changes
- Creates pull requests with the results
- Reports status back to Notion

The tests exercise the full pipeline against this repo to ensure issues are picked up, branches are created, code is modified correctly, and PRs are opened as expected.

## Prerequisites

- [Git](https://git-scm.com/) 2.30+
- [GitHub CLI (`gh`)](https://cli.github.com/) 2.0+
- A GitHub account with access to this repository
- A `GH_TOKEN` environment variable with repo permissions

## Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/zhangdaqian-net/notion-assistant-test.git
   cd notion-assistant-test
   ```

2. **Verify GitHub CLI authentication**

   ```bash
   gh auth status
   ```

3. **Ensure your token is configured**

   ```bash
   export GH_TOKEN="your_github_token"
   ```

## Usage

### Running E2E Tests

The Notion Assistant pipeline creates issues in this repo, then processes them automatically. A typical cycle looks like:

1. A task is created in the Notion database with details about the change needed.
2. Notion Assistant picks up the task and opens a GitHub issue (labeled `ai-fix`).
3. An AI agent creates a feature branch (`ai-fix/<repo>-issue-<number>`), implements the change, and opens a PR against `main`.
4. The result is reported back to Notion.

### Manual Testing

To simulate the workflow manually:

```bash
# Create a test branch
git checkout -b ai-fix/test-issue-1

# Make changes
echo "test change" >> test-file.txt

# Commit and push
git add test-file.txt
git commit -m "Test change for issue #1"
git push -u origin ai-fix/test-issue-1

# Open a PR
gh pr create --title "Fix #1: Test change" --body "Automated test change"
```

### Verifying Results

After the pipeline runs, verify:

```bash
# List open PRs
gh pr list

# Check a specific PR
gh pr view <pr-number>

# Review branch naming
git branch -r | grep ai-fix
```

## Project Structure

```
.
├── README.md          # Project documentation (this file)
└── (test files)       # Files created/modified during E2E test runs
```

> **Note:** This repo is intentionally minimal. Files may be added or modified by automated test runs and then cleaned up.

## Contributing

Contributions are welcome! Please follow these guidelines:

### Reporting Issues

- Use [GitHub Issues](https://github.com/zhangdaqian-net/notion-assistant-test/issues) to report bugs or suggest improvements.
- Include steps to reproduce, expected behavior, and actual behavior.

### Submitting Changes

1. Fork the repository.
2. Create a feature branch from `main`:
   ```bash
   git checkout -b feature/your-change
   ```
3. Make your changes and commit with a clear message:
   ```bash
   git commit -m "Add: description of your change"
   ```
4. Push to your fork and open a pull request against `main`.

### Code Style

- Write clear, descriptive commit messages.
- Keep PRs focused — one change per pull request.
- Ensure any new scripts or workflows are documented.

### Branch Naming

| Prefix | Purpose |
|--------|---------|
| `ai-fix/` | Automated AI agent changes |
| `feature/` | New features |
| `fix/` | Bug fixes |
| `docs/` | Documentation updates |

## License

This project is provided under the [MIT License](https://opensource.org/licenses/MIT).

Copyright (c) 2024 zhangdaqian-net

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
