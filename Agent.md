## Non-intrusive execution

- Prioritize Power BI MCP, Report CLI, Desktop Bridge, and direct file operations.
- Do not use Computer Use, PyAutoGUI, mouse automation, keyboard automation, or foreground window manipulation without explicit permission.
- The user must remain able to use the computer during execution.
- If GUI interaction is unavoidable, request permission before proceeding.
- Check for unsaved changes before reloading Power BI.
- Never silently fall back to GUI automation.

## Cross-device Power BI workflow

- Keep this repository at `C:\Projects\DA_Global-Gun-Violence-Civilian-Firearms` on both computers and preserve its relative folder structure.
- Open `PowerBI\Test_gun_Analysis.pbip`. Before syncing, confirm Power Query has no pending unapplied edits; apply intended edits with **Close & Apply**.
- Refresh from **Home > Refresh** and verify completion in Desktop. The four CSVs remain in `enrichment\processed`.
- Save PBIP/TMDL changes and review git diff before syncing. Do not commit source CSV changes unless requested.
- `ProjectRoot` is the single text parameter for the shared project root. Update it before refresh if the checkout moves.

## Git Workflow

Follow GIT_WORKFLOW.md before and after every task
that modifies the project.

Do not skip the pre-task and post-task checks.