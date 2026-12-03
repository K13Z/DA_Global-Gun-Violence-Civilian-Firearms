## Non-intrusive execution

- Prioritize Power BI MCP, Report CLI, Desktop Bridge, and direct file operations.
- Do not use Computer Use, PyAutoGUI, mouse automation, keyboard automation, or foreground window manipulation without explicit permission.
- The user must remain able to use the computer during execution.
- If GUI interaction is unavoidable, request permission before proceeding.
- Check for unsaved changes before reloading Power BI.
- Never silently fall back to GUI automation.
