# Kubernetes Pod 健康监控

监控持续运行的 Kubernetes 工作负载。Pod 持续未就绪时按集群、命名空间、Pod 名称和 UID 发出告警，便于定位需要检查就绪探针和 Kubernetes 事件的 Pod。

## 采集依赖

部署 DataKit 并启用 Container 采集器的 `enable_k8s_metric`。确认目标空间的 `kube_pod` 测量包含 `ready` 字段和 `cluster_name_k8s`、`namespace`、`pod`、`uid` 标签。监控器按这四个标签分组，`ready` 最近值 `0` 表示未就绪，`1` 表示已就绪。多个集群共用一个空间时，通过 `ENV_CLUSTER_NAME_K8S` 区分集群。[DataKit Kubernetes 采集说明](https://docs.guance.com/integrations/container/#kube_pod)

## 导入和验证监控器

1. 在获准使用的非生产空间，从监控器列表导入 [Pod 持续未就绪](monitors/pod-not-ready.json)，确认规则处于禁用状态。限定测试集群和命名空间，排除允许正常结束的工作负载。需要通知时，在启用前绑定测试告警策略和接收人。
2. 在测试命名空间让同一测试 Pod 的就绪探针持续失败，再恢复探针，观察同一 UID 的告警和恢复事件。另行验证短暂抖动、Pod 正常退出和数据中断。

规则每分钟读取最近 3 分钟内的最新采样值，连续 3 次命中 `ready == 0` 时触发警告，连续 2 次正常后恢复。无数据时不发送事件，查询缺失也不填 0。相邻窗口会重叠，短时中断可能沿用上一采样值。

## 来源与验证记录

Pod 持续未就绪规则是本仓库的社区示例。[观测云监控器导出格式](https://docs.guance.com/open-api/checker__export/)

| 验证项 | 状态 |
| --- | --- |
| 仓库静态校验 | 通过 |
| 非生产空间导入 | 待验证，未获得测试空间授权 |
| 监控器触发、恢复、无数据及误报 | 待验证 |
