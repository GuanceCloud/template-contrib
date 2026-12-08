# Kubernetes 集群监控与 Pod 健康排查

官方 **Kubernetes** 仪表板包含 53 张图表，分为概览、资源利用率、集群、Pod、Deployment、DaemonSet、StatefulSet、Service 和事件 9 组。排查时可先确认受影响的集群和节点，再按命名空间查看 Pod 就绪数、重启、工作负载副本和事件。场景另附一条可独立导入的 Pod 持续未就绪监控器。

## 仪表板采集依赖

在目标空间接入以 DaemonSet 部署的 DataKit。多个集群共用一个空间时，用 `ENV_CLUSTER_NAME_K8S` 区分集群。核对下表的数据和字段。[DataKit Kubernetes 采集说明](https://docs.guance.com/integrations/container/) · [DataKit Kubernetes 部署说明](https://docs.guance.com/getting-started/datakit-via-k8s/)

| 图表 | 数据与配置 |
| --- | --- |
| 集群计数、Pod 状态和工作负载副本 | 启用 Container 采集器及 `enable_k8s_metric`。计数和变量来自 `kubernetes` 测量，容量、副本和就绪情况使用 `kube_node`、`kube_pod`、`kube_deployment`、`kube_daemonset`，例如 `kube_pod.ready` 和 `kube_deployment.replicas_ready`。 |
| 节点、Pod 和工作负载明细 | 确认收到 `kubernetes_nodes`、`kubelet_pod`、`kubernetes_deployments`、`kubernetes_daemonset`、`kubernetes_statefulsets`、`kubernetes_services` 对象，例如 `kubelet_pod.status`、`kubelet_pod.restarts` 和 `kubernetes_services.cluster_ip`。 |
| CPU、内存、磁盘和网络利用率 | 确认节点指标 `cpu.usage_total`、`mem.used_percent`、`disk.used_percent`、`diskio` 的读写速率及 `net` 的收发速率。按节点过滤的主机指标使用 `host` 标签，需核对其值与 Kubernetes 的 `node_name` 是否一致。 |
| Pod 用量与资源配额 | 启用 `enable_pod_metric`，确认工作空间有 `kube_pod.cpu_usage_millicores` 和 `kube_pod.memory_usage_bytes`。CPU 用量以毫核除以 1000 转为核。配额图使用 PromQL 读取 `kube_pod.cpu_limit_millicores`、`kube_pod.mem_limit` 与 `kube_node` 的 `cpu_capacity`、`memory_capacity`。 |
| 事件 | 启用 `enable_k8s_event`，确认 `kubernetes_events` 日志在 `default` 索引中，包含 `cluster_name_k8s`、`involved_namespace`、`from_node` 和 `reason`。若使用其他索引，导入后调整事件图的两项日志查询。 |

## 导入仪表板

1. 在获准使用的非生产空间，选择「场景 → 仪表板 → 新建仪表板 → 导入仪表板 → 官方仪表板」，上传完整的 [dashboard.json](dashboard.json)。核对标识 ID `guance-k8s-cluster` 和可见范围，若标识已存在，先确认对应的仪表板再继续。[观测云仪表板导入指南](https://docs.guance.com/getting-started/get-started-with-dashboards/)
2. 选择有采集数据的时间范围，先选择 **Cluster**，再查看 **Node** 和 **Namespace** 的候选项。三个变量支持多选，默认全部。候选值查询使用 `kubernetes` 最近 5 分钟的标签，后两个变量按选定集群筛选。筛选是否作用于某张图取决于该图引用的变量。
3. 用目标集群的节点数、Pod 状态、工作负载副本和事件交叉核对图表。检查节点资源图的 `host` 标签、配额和容量图的单位，以及事件图的索引。下钻并核对链接带入的集群、节点、命名空间或工作负载。

图表保留 20 条下钻配置，目标空间需具备节点、Pod 概览与详情、Service、Deployment、DaemonSet 和 StatefulSet 对应的仪表板，并使用链接中的标识 ID。尤其要核对 `guance-k8s-deployment`，因为源版本中的 Deployment 模板标识为空。仪表板 JSON 引用观测云 CDN 上的 SVG 和 PNG 图标。

`Pods Failed` 按官方查询统计除 `Running` 和 `Succeeded` 外的状态，因此也包含 `Pending`。排查时结合 `Pods Pending` 和 Pod 明细判断。

## 导入 Pod 持续未就绪监控器

1. 启用 Container 采集器的 `enable_k8s_metric`，确认 `kube_pod` 测量有 `ready` 字段，以及 `cluster_name_k8s`、`namespace`、`pod`、`uid` 标签。监控规则按这四个标签分组，最近值 `0` 表示未就绪，`1` 表示已就绪。
2. 从监控器列表导入 [Pod 持续未就绪](monitors/pod-not-ready.json)，确认规则处于禁用状态。限定测试集群和命名空间，排除允许正常结束的工作负载。需要通知时，在启用前绑定测试告警策略和接收人。
3. 在测试命名空间让同一测试 Pod 的就绪探针持续失败，再恢复探针，观察同一 UID 的告警和恢复事件。另行验证短暂抖动、Pod 正常退出和数据中断。

规则每分钟读取最近 3 分钟内的最新采样值，连续 3 次命中 `ready == 0` 时触发警告，连续 2 次正常后恢复。无数据时不发送事件，查询缺失也不填 0。相邻窗口会重叠，短时中断可能沿用上一采样值。

## 来源与验证记录

仪表板来自观测云 `guance-public/dataflux-template` 的 `3bae906826d578894e694f249a9b5548a6bb1566` 版本，源路径为 `dashboard/zh/kubernetes/meta.json`。该文件包含完整的仪表板配置，在本仓库以 `dashboard.json` 分发，内容与源文件一致。源码许可与免责声明见 [GPL-2.0](../../../licenses/dataflux-template-GPL-2.0.txt)。[观测云发布的 Kubernetes 模板](https://static-res.guance.com/dataflux-template/dashboard/zh/kubernetes/meta.json)

Pod 持续未就绪规则是本仓库的社区示例。[观测云监控器导出格式](https://docs.guance.com/open-api/checker__export/)

| 验证项 | 状态 |
| --- | --- |
| 仓库静态校验 | 通过 |
| 源配置比对 | 通过，保留 53 张图表、3 个变量和 77 项图表查询（75 项 DQL，含 1 项原本禁用的查询，另有 2 项 PromQL）。变量引用、布局、单位、下钻和两处 CDN 图标引用均与源文件一致。 |
| DQL 静态检查 | 75 项图表 DQL 和 3 项变量查询逐条通过 `dqlcheck`。 |
| 非生产空间导入 | 待验证，未获得测试空间授权 |
| 仪表板出数、变量联动、单位显示和下钻 | 待验证，包括 `Network Out` 的源配置单位键 `avg(bytes_recv/sec)` 与发送速率字段的匹配，以及容量相关的 4 项查询中的源模板 `dashboardUUID` 经导入后的处理 |
| 监控器触发、恢复、无数据及误报 | 待验证 |
