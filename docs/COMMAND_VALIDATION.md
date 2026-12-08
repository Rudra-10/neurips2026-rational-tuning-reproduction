# Command validation, 2026-12-08

The existing Python 3.11.9 environment is used only to run unit tests, CLI help, static validation and saved aggregate AUC replay. No installer or optimization is executed. Current outputs are in `release-audit/`.

| README command | Validation scope |
|---|---|
| unittest discovery | Executed against publication source; optional raw-cache test skips without external inputs. |
| recalculate_auc.py | Executed on saved aggregate curves; no threshold search/test tuning. |
| validate_publication.py | Executed: syntax, local Markdown links, referenced entry points and pattern scan. |
| venv creation / pip install lock | Not executed in a fresh publication environment; existing recorded Python 3.11.9 environment used. Installation and fresh resolution remain untested. |
| clone / checkout / environment-variable assignment / check_upstream.py | Current portable workflow not executed end to end. Historical external checks are retained separately. |
| offline_pilot.py | Source reviewed; portable invocation not run; historical pilot is not proof that this packaging command runs end to end. |
| hebo_sensitivity.py / upper_bound.py | CLI help only executed; actual portable commands not run. |
| POSIX / Git Bash equivalents | Not executed or claimed compatible end to end. |

All referenced local entry points exist. Help success proves argument parsing only. No scientific acceptance or Table 8 verification follows from release checks.
