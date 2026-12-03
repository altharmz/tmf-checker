# Agents

- **Using tmf-checker** to test an API: read [docs/agents.md](docs/agents.md) (safety
  rules, running it, reading the output). [llms.txt](llms.txt) has a short summary.
- **Working on this repository**: follow [CLAUDE.md](CLAUDE.md) (commands, layout, rules)
  and [docs/plan.md](docs/plan.md) (plan and decisions). The key rules: every check is
  proven both ways in tests; a false positive is worse than a missed gap; never edit the
  bundled specs; tests use the local stub server, never real services.
