# Community Template Review Agent

## Review Scope

Review scenario guides, dashboards, monitors, screenshots, and scenario index entries added or changed by a PR. If the validation script or CI changes, verify that the checks match the contribution guide. Follow the [contribution guide](CONTRIBUTING.md) and run `python3 scripts/validate_templates.py` before reviewing the affected components.

- **Dashboards.** Verify that query data sources, fields, filters, aggregations, grouping, time granularity, and handling of missing values match what each chart measures. Check variable sources, defaults, dependencies, and behavior with multiple selections or no selection. Verify that units match the measurements and scaling. Use the scenario's troubleshooting questions to check whether representative charts help users decide what to investigate next.
- **Monitors.** Check thresholds, comparison operators, severity levels, grouping, evaluation periods, and consecutive evaluation counts. Verify recovery conditions, required time windows, no-data behavior, and handling of delayed data. Consider false positives during deployments, restarts, short-lived fluctuations, or normal exits, as applicable. Check that event messages tell responders what action to take.
- **Previews.** For scenarios with `dashboard.json`, check for a clear, publicly shareable `preview.png` in the same directory and a relative-path image embed in the scenario README. Verify the image source, representative charts, and redaction. Previews are optional for monitor-only scenarios.
- **Configuration semantics.** Compare the submitted configuration with the previous version or the original export. Preserve the behavior of queries, variable references, units, thresholds, schedules, and event messages. Require a rationale for intentional behavior changes. Preserve unknown fields and valid settings when addressing static validation failures.
- **Redaction and migration.** Check JSON files, documentation, and images for credentials, customer data, internal addresses, and real environment identifiers. Review settings that can vary by workspace, including workspace IDs, data sources, indexes, fixed filter values, dashboard drill-down links, alert routing, and bindings to members and tickets. Require the scenario guide to document what to reconfigure and which defaults to verify in the target workspace.

## Review Output

For each finding, state the impact, provide evidence that others can verify, and cite the file location. Prefer `path:line` references. For JSON, a JSON Pointer such as `/main/charts/0/queries/0` in `dashboard.json` can identify the location. Explain what triggers the issue and the expected behavior. List issues affecting imports, data accuracy, security, or alerts first.

Record the static checks you ran and their results. Verify evidence for imports in a non-production workspace, data shown in representative charts, interactions between variables, and monitor trigger, recovery, and no-data behavior. Mark applicable items without evidence as “Pending verification” and state what evidence is missing. Report a test as passed only when evidence supports it. Test only in authorized workspaces and redact sensitive details from review evidence.

A preview captured from an existing interface can show that the displayed charts had data at the time. Template imports, drill-downs, and alerts each require their own test records.

The review agent reports findings and evidence. Repository maintainers handle approval and merging.
