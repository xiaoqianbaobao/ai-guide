# 企业知识与工单助手：本地教学实验

从虚构客服场景出发，运行知识查询、草稿、人工审批、幂等提交和重复请求；再用测试观察租户隔离、版本变化与失败恢复。完整步骤和解释见[本地闭环教程](../../docs/agent/cases/enterprise-agent-local-lab.md)，课程顺序见[企业级 Agent 实战路线](../../docs/agent/cases/enterprise-agent-roadmap.md)。

**这是一套本地教学示例，不是生产服务。** 默认用固定演示身份，不是真实登录；写入的是本机 SQLite 模拟工单，并非外部工单系统。仅使用虚构数据，不要开放到公网或投入业务。课程中的权限、审批与幂等演示不能证明真实系统具备生产级安全性。

## 启动并走一遍

需要 Python 3.10 或更新版本；默认离线模式只使用标准库。先取得本仓库，从仓库根目录进入实验目录：

```bash
cd examples/enterprise-agent-lab
python3 server.py
```

服务监听 `127.0.0.1:8765`。保持终端运行，在同一台机器的浏览器打开 <http://127.0.0.1:8765>，按页面提示查询、创建草稿、审核和提交。或者另开终端，进入同一目录运行：

```bash
python3 walkthrough.py
```

预期首次提交与重复提交返回同一个工单 ID；首次 `replayed` 为 `False`，重复请求为 `True`。ID 每次运行不同。若端口被占用，先确认占用者并停止自己启动的旧服务，不要把演示请求发送给不明服务。结束时按 `Ctrl+C` 关闭服务。

## 检查自己的环境

在实验目录执行以下命令；它使用临时数据库和本机回环服务，运行所列离线测试并输出 JSON 报告：

```bash
python3 course_check.py
```

`tests.failures`、`tests.errors` 和 `tests.skipped` 应均为 0，`expected_comparison_observed` 应为 `true`。对照实验中的一个挑战样本**预期失败**，用于说明改进检索后仍可能误答；不能只看开发集通过率。此检查不是生产就绪或安全认证，也不验证真实模型服务和外部工单系统。

## 代码从哪里读起

| 文件 | 作用 |
| --- | --- |
| `server.py`、`service.py` | 本地 HTTP 接口、演示身份、知识与草稿状态 |
| `walkthrough.py` | 请求驱动的离线演示 |
| `test_server.py` | 临时数据库与 HTTP 场景测试 |
| `compare_retrieval.py`、`evaluate_lab.py` | 检索与任务评估练习 |
| `agent_loop.py` | 可选的只读模型工具调用演示 |
| `authorized_delivery.py`、`external_delivery.py` | 各自独立的跨服务交付教学练习；看配套教程了解假设和限制 |

默认启动不调用模型、不需要 API 密钥。可选模型模式必须显式启用，可能产生费用，并可能把问题及命中的虚构文档发送给外部服务；请先阅读[模型与工具调用教程](../../docs/agent/cases/enterprise-agent-model-tool-loop.md)。不要把客户数据、密钥或生产记录放入示例。

默认数据库是此目录下的 `lab.sqlite3`；它会在本地持续存在，不属于源码。仅确认是自己生成的虚构教学数据后，可停止服务并删除该文件以重置演示。测试使用各自的临时数据库，不会清空已有演示数据。
