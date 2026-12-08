## Scenario and value

<!-- Explain who will use this scenario, what they can diagnose or detect, and what changed. Link the scenario README and any source or license details. -->

## Components and data

<!-- List the dashboard and/or monitors you changed. Include the collector and required settings, measurement names, fields, tags, and any workspace-specific bindings to reconfigure. -->

## Validation

<!-- Keep only the applicable items. Report "Pending verification" with a reason for any applicable test you could not run. Use sanitized evidence. -->

- Local validation (`python3 scripts/validate_templates.py`)
- Dashboard preview (required for scenarios with `dashboard.json`). Link the scene README with its inline relative-path image pointing to the sibling `preview.png`. Confirm that the image clearly shows representative charts, is safe to publish, and has a documented source.
- Import into an authorized non-production workspace (components, outcome, and test date)
- Dashboard (representative charts, time range, variable selections, and observed data)
- Monitor (trigger and recovery conditions, detection window, and observed events; include no-data behavior when applicable)
- Optional preview for monitor-only scenarios and any additional sanitized evidence
