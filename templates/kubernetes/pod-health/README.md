# Kubernetes Pod 健康排查

面向 Kubernetes 工作负载值班人员。先查看 Pod 就绪状态和重启计数，定位发生变化的 Pod 和时间，再查看其 Kubernetes 事件、容器退出原因和就绪探针。示例聚焦持续运行的工作负载，启用监控前应将范围缩小到需要值班处理的 Pod。

## 采集依赖

部署 DataKit 并启用 Container 采集器及 Kubernetes 指标采集（`enable_k8s_metric`）。在目标空间确认存在 `kube_pod` 测量及以下数据。多个集群共用一个空间时，请为它们配置可区分的集群标签值。[DataKit Kubernetes 采集说明](https://docs.guance.com/integrations/container/#kube_pod)。

| 类型 | 名称 | 用途 |
| --- | --- | --- |
| 字段 | `ready` | 最近一次就绪状态，0 表示未就绪，1 表示已就绪 |
| 字段 | `restarts` | 重启累计计数，关注同一 Pod UID 下的变化 |
| 标签 | `cluster_name_k8s`、`namespace`、`pod`、`uid` | 区分集群、命名空间、Pod 名称和替换前后的 Pod |

## 导入及验证步骤

1. 在获准使用的非生产空间，从「场景」导入[仪表板](dashboard.json)。选择包含测试 Pod 的短时间范围，检查就绪值与 Kubernetes Ready 状态相符，并与容器重启计数交叉核对。该示例无预设变量，按集群、命名空间、Pod 名和 UID 分组。数据量大时，先在图表查询中限定集群或命名空间。
2. 从监控器列表导入 [Pod 持续未就绪](monitors/pod-not-ready.json)。确认它处于禁用状态。按目标空间的数据限定集群和命名空间，排除 Job 或其他允许正常结束的工作负载。如需通知，启用前绑定测试告警策略和接收人。
3. 在测试命名空间让同一个测试 Pod 的就绪探针持续失败，观察告警；恢复探针并确认同一 UID 的恢复事件。另行核对短暂抖动、Pod 正常退出及数据中断时的表现，再决定是否推广。

监控设计为每分钟检测一次，取近 3 分钟最近采样值。连续 3 次命中 `ready == 0` 时触发警告，连续 2 次正常后恢复。无数据配置为不发事件，查询缺失不填 0。相邻窗口会重叠，数据中断时可能短暂沿用上一采样值。持续时间、恢复、窗口重叠和无数据行为都需在目标版本实测。

## 来源与验证记录

这两份配置为自编示例，按观测云导出结构编写，尚未上线。格式依据为公开的仪表板参考和监控器导出文档。[仪表板结构参考](https://github.com/GuanceCloud/guance-front-tools/blob/main/guance-dashboard.json)，[监控器结构参考](https://docs.guance.com/open-api/checker__export/)。

| 验证项 | 状态 |
| --- | --- |
| 仓库静态校验、DQL 语法检查 | 通过 |
| 测试空间导入 | 待验证，本次没有获准使用的非生产空间 |
| 仪表板代表性图表出数 | 待验证 |
| 监控器触发、恢复、无数据及误报验证 | 待验证 |
