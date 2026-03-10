# Errors Log

This file captures command failures and exceptions for debugging and prevention.

## Format Template

```markdown
## [ERR-YYYYMMDD-XXX] skill_or_command_name

**Logged**: ISO-8601 timestamp
**Priority**: high
**Status**: pending
**Area**: frontend | backend | infra | tests | docs | config

### Summary
Brief description of what failed

### Error
```
Actual error message or output
```

### Context
- Command/operation attempted
- Input or parameters used
- Environment details if relevant

### Suggested Fix
If identifiable, what might resolve this

### Metadata
- Reproducible: yes | no | unknown
- Related Files: path/to/file.ext
- See Also: ERR-20250110-001 (if recurring)

---
```

## Entries

## [ERR-20260310-001] duckduckgo_search_empty_results

**Logged**: 2026-03-10T20:30:00+08:00
**Priority**: medium
**Status**: pending
**Area**: infra

### Summary
Initial DuckDuckGo search path returned empty results without useful output for web research.

### Error
```
Queries executed through the older duckduckgo_search path produced no results, even though the queries were valid.
```

### Context
- Command/operation attempted: web research for AI agent monetization examples
- Input or parameters used: multiple text queries with timelimit='y' and max_results=5
- Environment details if relevant: local Python environment had both `duckduckgo_search` and `ddgs` installed

### Suggested Fix
Prefer the newer `ddgs` package/backend for search execution when the legacy adapter returns empty result sets.

### Metadata
- Reproducible: unknown
- Related Files: ~/.openclaw/workspace/skills/duckduckgo-search/SKILL.md

---

<!-- New errors will be appended below -->

