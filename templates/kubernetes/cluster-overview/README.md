# Kubernetes Cluster Overview

The official **Kubernetes** dashboard contains 53 charts in nine groups covering Overview, Resource Utilization, Cluster, Pod, Deployment, DaemonSet, StatefulSet, Service, and Events. During troubleshooting, identify the affected cluster and nodes first. Then check ready Pod counts, restarts, workload replicas, and events by namespace.

## Dashboard Preview

![Redacted screenshot showing the Kubernetes cluster overview and resource utilization](preview.png)

This preview comes from a user-provided screenshot of the running dashboard. It shows the Overview and Resource Utilization sections, with cluster and namespace labels masked and the original counts, legends, and time series visible. The screenshot shows data in some charts at the time of capture.

## Data Collection Requirements

Deploy DataKit as a DaemonSet and connect it to the target workspace. If several clusters share a workspace, use `ENV_CLUSTER_NAME_K8S` to distinguish them. Check the data sources and fields in the table below. See [Kubernetes data collection](https://docs.guance.com/en/integrations/container/) and [DataKit installation on Kubernetes](https://docs.guance.com/en/getting-started/datakit-via-k8s/).

| Charts | Data and Configuration |
| --- | --- |
| Cluster counts, Pod status, and workload replicas | Enable the Container collector and `enable_k8s_metric`. Counts and variables use the `kubernetes` measurement. Capacity, replica, and readiness charts use `kube_node`, `kube_pod`, `kube_deployment`, and `kube_daemonset`, including fields such as `kube_pod.ready` and `kube_deployment.replicas_ready`. |
| Node, Pod, and workload details | Verify that the workspace receives `kubernetes_nodes`, `kubelet_pod`, `kubernetes_deployments`, `kubernetes_daemonset`, `kubernetes_statefulsets`, and `kubernetes_services` objects. Check fields such as `kubelet_pod.status`, `kubelet_pod.restarts`, and `kubernetes_services.cluster_ip`. |
| CPU, memory, disk, and network utilization | Verify that the workspace receives `cpu.usage_total`, `mem.used_percent`, `disk.used_percent`, `diskio` read and write rates, and `net` receive and transmit rates. Host metrics filtered by node use the `host` tag. Verify that its values match the Kubernetes `node_name` values. |
| Pod usage and resource quotas | Enable `enable_pod_metric` and verify that the workspace receives `kube_pod.cpu_usage_millicores` and `kube_pod.memory_usage_bytes`. The CPU usage chart divides millicores by 1,000 to display cores. The quota charts use PromQL to read `kube_pod.cpu_limit_millicores`, `kube_pod.mem_limit`, and the `cpu_capacity` and `memory_capacity` fields from `kube_node`. |
| Events | Enable `enable_k8s_event` and verify that `kubernetes_events` logs in the `default` index contain the `cluster_name_k8s`, `involved_namespace`, `from_node`, and `reason` fields. If your workspace uses another index, update both log queries in the event charts after import. |
