# Guance Community Templates

Find Guance dashboards and monitors by scenario. Each scenario guide covers data collection requirements, workspace-specific settings, and validation results. Before importing a template, check that the target workspace has the required metrics, fields, and tags. See the [import instructions](CONTRIBUTING.md#import-instructions).

## Scenario Index

| Category | Scenario | Components | Validation Status |
| --- | --- | --- | --- |
| Kubernetes | [Kubernetes Cluster Overview](templates/kubernetes/cluster-overview/README.md) | Official Kubernetes dashboard and redacted preview | Static checks passed. Template import and chart data in the target workspace are pending verification. |

“Static checks passed” refers to the repository checks. See each scenario guide for workspace test results, including imports, chart data, and monitor events.

## Contributing

Read the [contribution guide](CONTRIBUTING.md) to submit a dashboard, one or more monitors, or both for a scenario. The [review guidelines](AGENTS.md) describe what reviewers check and what evidence to provide.

If a scenario includes a `dashboard.json` file, put a clear, publicly shareable `preview.png` in the same directory and embed it in the scenario's `README.md` using a relative path. Previews are optional for monitor-only scenarios.
