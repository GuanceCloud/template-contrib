# Kubernetes 集群总览

官方 **Kubernetes** 仪表板包含 53 张图表，分为概览、资源利用率、集群、Pod、Deployment、DaemonSet、StatefulSet、Service 和事件 9 组。排查时可先确认受影响的集群和节点，再按命名空间查看 Pod 就绪数、重启、工作负载副本和事件。

## 仪表板预览

![Kubernetes 集群总览及资源利用率的脱敏界面截图](preview.png)

预览来自用户提供的实际界面截图，截取概览和资源利用率区段，遮盖集群与命名空间标签，保留原有计数、图例和时间序列。截图记录了当时界面中部分图表的出数。

## 仪表板采集依赖

在目标空间接入以 DaemonSet 部署的 DataKit。多个集群共用一个空间时，用 `ENV_CLUSTER_NAME_K8S` 区分集群。核对下表的数据和字段。[DataKit Kubernetes 采集说明](https://docs.guance.com/integrations/container/) · [DataKit Kubernetes 部署说明](https://docs.guance.com/getting-started/datakit-via-k8s/)

| 图表 | 数据与配置 |
| --- | --- |
| 集群计数、Pod 状态和工作负载副本 | 启用 Container 采集器及 `enable_k8s_metric`。计数和变量来自 `kubernetes` 测量，容量、副本和就绪情况使用 `kube_node`、`kube_pod`、`kube_deployment`、`kube_daemonset`，例如 `kube_pod.ready` 和 `kube_deployment.replicas_ready`。 |
| 节点、Pod 和工作负载明细 | 确认收到 `kubernetes_nodes`、`kubelet_pod`、`kubernetes_deployments`、`kubernetes_daemonset`、`kubernetes_statefulsets`、`kubernetes_services` 对象，例如 `kubelet_pod.status`、`kubelet_pod.restarts` 和 `kubernetes_services.cluster_ip`。 |
| CPU、内存、磁盘和网络利用率 | 确认节点指标 `cpu.usage_total`、`mem.used_percent`、`disk.used_percent`、`diskio` 的读写速率及 `net` 的收发速率。按节点过滤的主机指标使用 `host` 标签，需核对其值与 Kubernetes 的 `node_name` 是否一致。 |
| Pod 用量与资源配额 | 启用 `enable_pod_metric`，确认工作空间有 `kube_pod.cpu_usage_millicores` 和 `kube_pod.memory_usage_bytes`。CPU 用量以毫核除以 1000 转为核。配额图使用 PromQL 读取 `kube_pod.cpu_limit_millicores`、`kube_pod.mem_limit` 与 `kube_node` 的 `cpu_capacity`、`memory_capacity`。 |
| 事件 | 启用 `enable_k8s_event`，确认 `kubernetes_events` 日志在 `default` 索引中，包含 `cluster_name_k8s`、`involved_namespace`、`from_node` 和 `reason`。若使用其他索引，导入后调整事件图的两项日志查询。 |
