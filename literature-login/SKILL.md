---
name: literature-login
description: Check authorized access to academic databases and use supported sign-in flows without collecting secrets. Covers Web of Science, Scopus and institutional access.
license: CC BY-NC-SA 4.0
---

# 学术数据库访问

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

1. 明确所需权限，区分开放题录、订阅检索、全文和批量导出。先查已授权的馆藏、官方连接器和公开版本。只有明确获准时才发起登录。
2. 通过宿主支持的浏览器或连接器使用官方登录界面。凭据和会话始终由浏览器或连接器保管。需要人工验证时暂停相应动作，保留原页面。
3. 用本次指定的一项检索或题录核对实际权限。记录成功、权限不足、待验证或服务不可用，区分题录可读和全文可读。无权限时可处理已授权导出的题录。
4. 仅将数据库名、检查时间、访问范围与结果交还文献流程。续做时重新核对所需权限，保留用户原有会话。

示例记录

```json
{"database":"Scopus","checked_at":"2026-01-01T10:00:00Z","scope":"metadata","status":"verified"}
```
