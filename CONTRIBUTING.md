# Contribution Guide

## Organize a Scenario

Write repository documentation in English, including scenario guides. Use lowercase English letters, numbers, and hyphens for directory names and monitor filenames, such as `kubernetes/cluster-overview` and `high-cpu-usage.json`.

```text
templates/<category>/<scenario>/
├── README.md
├── dashboard.json         # Optional dashboard
├── monitors/              # Optional directory with at least one monitor JSON file
│   └── <id>.json
└── preview.png            # Required for dashboards, optional for monitor-only scenarios
```

Each scenario must include a non-empty `README.md` and at least one dashboard or monitor. Use Guance's dashboard export format for dashboards and its monitor export format for monitors. We recommend one rule per monitor file so users can import individual rules. When adding a scenario, update the [scenario index](README.md#scenario-index).

In the scenario guide, describe the use case, collectors and required settings, data sources, metric fields and tags, parameters to replace, bindings to reconfigure in the target workspace, expected behavior, and test results. See the [import instructions](#import-instructions) for the shared workflow. If you reuse a template, credit the source, identify its license, and follow its redistribution terms.

If the scenario includes `dashboard.json`, place `preview.png` in the same directory and embed it in the scenario's `README.md` using a relative path, for example `![Dashboard preview](preview.png)`. Make sure the preview clearly shows representative charts, document where it came from, and redact sensitive details before publishing. Previews are optional for monitor-only scenarios.

## Prepare and Validate the Configuration

1. Export JSON from a workspace you have permission to use. Remove credentials, customer data, and internal addresses. Check workspace IDs, data sources or indexes, fixed filter values, dashboard drill-down links, alert notifications, and bindings to members and tickets. Document any settings that users must reconfigure in the target workspace.
2. Test the import in an authorized non-production workspace. For dashboards, record the time range, variable selections, and data shown in representative charts. For monitors, record trigger and recovery conditions, the observation period, and observed events. Check how monitors behave when there is no data and look for common false positives. Redact sensitive details from test evidence. Mark any missing results as “Pending verification” and explain why they are missing.
3. Run the following command from the repository root using Python 3.10 or later. The script uses the standard library.

   ```bash
   python3 scripts/validate_templates.py
   ```

4. Open a PR, complete the applicable sections of the template in English, and include validation results. For scenarios with a dashboard, link to the scenario guide that contains the embedded preview.

The **Validate templates** GitHub Actions check runs the same command on pushes to `main` and on PRs targeting `main`. It checks scenario paths, required files, the top-level structure of component JSON files, preview PNG signatures and chunk structure, and relative-path image embeds in dashboard scenario READMEs. It also checks common inline Markdown links with relative paths in the root README, this guide, and scenario guides. Reviewers verify workspace imports, observed data, query semantics, alert behavior, preview clarity and redaction, and reference-style links manually.

## Import Instructions

In **Scenarios**, create a dashboard and select the import option. To import a monitor, open the settings menu in the monitor list. Check the configuration against the scenario guide before enabling the monitor. See the [Guance dashboard import guide](https://docs.guance.com/en/getting-started/get-started-with-dashboards/) and [monitor list documentation](https://docs.guance.com/en/monitoring/monitor/monitor-list/).
