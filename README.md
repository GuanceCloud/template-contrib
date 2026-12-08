# 观测云社区模板

在这里按场景查找观测云仪表板和监控器。场景说明列出采集依赖、导入步骤、环境绑定和验证记录。导入前请核对目标空间的指标、字段和标签。

## 场景索引

| 分类 | 场景 | 组件 | 验证状态 |
| --- | --- | --- | --- |
| Kubernetes | [Kubernetes 集群总览](templates/kubernetes/cluster-overview/README.md) | 官方 Kubernetes 仪表板、脱敏预览图 | 静态检查通过，模板导入及目标空间出数待验证 |
| Kubernetes | [Pod 健康监控](templates/kubernetes/pod-health/README.md) | Pod 持续未就绪监控器 | 静态检查通过，导入及告警待验证 |

「静态检查通过」表示仓库校验已通过。空间实测状态以场景说明中的导入、图表出数和监控器事件记录为准。

## 参与贡献

阅读[贡献指南](CONTRIBUTING.md)，按场景提交一个仪表板、一个或多个监控器，或同时提交两类组件。[评审约定](AGENTS.md)列出了组件评审和证据要求。

包含 `dashboard.json` 的场景须提供同级、清晰且可公开的 `preview.png`，并在场景的 `README.md` 中通过相对路径嵌入。纯监控器场景可选预览。
