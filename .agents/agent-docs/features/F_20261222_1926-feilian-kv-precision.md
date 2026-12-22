---
id: F_20261222_1926-feilian-kv-precision
title: Feilian 任务级 KV 精度占位
type: F
author: Buyu Zhang
author_email: 35773174+wei0py@users.noreply.github.com
modules: [jiuwenswarm/channels/process_cli]
files:
  - jiuwenswarm/channels/process_cli/kv_precision.py
  - jiuwenswarm/channels/process_cli/main.py
  - jiuwenswarm/channels/process_cli/model_options.py
  - scripts/build_mixprecision_wheel.py
designs: []
design_note: 按 MixPrecision 的接线任务实现单个可选的精度占位入口。
---

# Feilian 任务级 KV 精度占位

`jiuwenswarm-process --kv-precision-policy placeholder` 在显式选择 OpenAI API 基础地址时启用。
每次非交互任务只做一次分类。算法输入是原始任务文本，按字符长度输出难度并统一请求 BF16。
临时模型配置把结果和任务标识放入 `extra_body.agent_hint`，Agent Core 发送到 Feilian
Chat Completions。同一次 CLI 调用中的工具续轮使用同一组标识。
[用户说明](../../../docs/zh/Process_CLI_Model.md#feilian-kv-精度提示)

使用 `scripts/build_mixprecision_wheel.py` 将 CLI 变更叠加到发布版 WorkSwarm 0.2.10 wheel。
脚本核验上游 wheel 的 SHA-256 并生成新的发行版本和 RECORD，复用官方发布包的离线依赖和资源。

## 验证

Python 3.12 下，`tests/unit_tests/process_cli/test_model_options.py` 的 50 个测试通过。
安装修改版 wheel 后，使用 MixPrecision 的 BF16 Agent 作业向回环地址的模拟服务发请求。
首轮和工具续轮的 Chat Completions 请求携带相同的任务标识、会话标识和 BF16 提示。
目标 Ascend 镜像构建和 Feilian 实机推理仍待验证。
