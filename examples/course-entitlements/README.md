# 课程权益：离线状态模型与本地 HTTP 演示

此目录包含两层教学样例：

1. `mock_checkout.py`：用 SQLite 演示订单状态和课程权益判断。
2. `server.py`：仅绑定 `127.0.0.1` 的 HTTP 演示，展示服务端创建订单、校验**模拟**支付事件、幂等更新权益，以及由服务端返回私有课程文件。

**它不接真实支付，也不是可部署的课程售卖后端。** 示例用 `X-Demo-User` 模拟用户身份，任何本机调用者都能伪造；事件签名使用 HMAC，只用于练习验证顺序，不等同微信支付 API v3 的平台证书与签名流程。不要把这个服务暴露到公网，也不要使用真实用户、订单或密钥。

## 跑测试

在仓库根目录执行：

```bash
cd examples/course-entitlements
python3 -m unittest -v
```

测试覆盖订单金额由服务端决定、身份头格式校验、未购买时拒绝取课、签名错误、金额不匹配、重复通知、退款撤销权益和事件 ID 冲突。

## 运行本地服务

在终端 A 设置一个**仅供本地教学**的示例密钥并启动服务；如需重复练习，请替换为随机值：

```bash
cd examples/course-entitlements
export COURSE_DEMO_WEBHOOK_SECRET='local-demo-secret-change-this-to-32-bytes-minimum'
export COURSE_DEMO_DB='/tmp/course-demo.sqlite3'
python3 server.py
```

它只监听 `127.0.0.1:8765`。公开预览不要求身份：

```bash
curl http://127.0.0.1:8765/api/courses/preview
```

终端 B 创建一个模拟订单。金额不由浏览器传入，示例服务固定为 100 分（1 元），只用于展示“价格由服务端目录决定”：

```bash
curl -sS -X POST http://127.0.0.1:8765/api/orders \
  -H 'Content-Type: application/json' \
  -H 'X-Demo-User: alice' \
  -d '{"course_id":"enterprise-agent-project"}'
```

将返回 JSON 中的 `order_id` 传给事件脚本，模拟支付服务通知：

```bash
COURSE_DEMO_WEBHOOK_SECRET='local-demo-secret-change-this-to-32-bytes-minimum' \
  python3 send_demo_event.py '替换成上一步返回的订单号' --state paid --version 1
```

查看受保护内容：

```bash
curl -i -H 'X-Demo-User: alice' \
  http://127.0.0.1:8765/api/courses/enterprise-agent-project
```

未支付时返回 `403`；事件核验并更新订单后才返回 `private/enterprise-agent-project.md`。随后用 `--state refunded --version 2` 再发事件，访问会恢复为 `403`。对同一个事件 ID 和相同内容重放只会返回已接收，不会重复改变订单；使用相同事件 ID 发送不同内容会被拒绝。

## 这段代码展示了什么

- **内容访问必须在服务端判断。** 课程文件放在 `docs/` 之外，不进入 VitePress 公共构建目录；前端隐藏按钮或用 CSS 藏正文不能构成付费权限。
- **价格来自服务端。** 创建订单 API 不接受客户端传入金额；服务端绑定用户、课程、金额和币种。
- **先认证事件，再做业务写入。** HTTP 层对原始请求体验 HMAC；状态层在一个 SQLite `BEGIN IMMEDIATE` 事务中记录事件、去重并改变订单状态。
- **把订单与交付权益分开。** 退款后按订单重算是否仍有其他有效购买；私有课程接口加 `Cache-Control: no-store, private`。

## 迁移到真实支付前还缺什么

这份示例没有真实登录、用户会话、支付下单、TLS、跨站请求保护、商户配置、订单查询对账、部分退款、投诉/争议、发票、支付风控、管理员操作审计、数据库备份、密钥轮换或生产监控。`X-Demo-User` 不可信，服务只能在本机使用。

真实接入需用服务端认证建立身份，用支付平台当前文档校验平台签名与商户/应用/订单关联。以[微信支付商户支付通知文档](https://pay.wechatpay.cn/doc/v3/merchant/4012791861)为例，商户需在 5 秒内完成验签并应答；建议先把已验签通知持久化到可靠收件箱，再快速返回 200/204，由异步工作者解密、核对金额和币种，并在事务中按唯一事件 ID 更新订单与权益。通知可能重复，平台回调也不保证最终送达，因此还要做主动查单、对账和退款状态处理。不同支付产品的通知字段和退款状态并不相同，不能把本例 HMAC 或递增 `version` 假设直接移植到生产。
