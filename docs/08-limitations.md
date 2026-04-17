# 已知限制与改进建议

## 已知限制

1. **并发锁粒度**
   - 当前使用数据库事务保证一致性
   - 高并发场景可能出现性能瓶颈
   - 建议：引入行级锁或分布式锁

2. **Markdown 渲染**
   - 当前仅支持基础字段（title、description）
   - 不支持复杂模板或自定义渲染
   - 建议：扩展模板系统，支持 Jinja2 模板

3. **权限模型**
   - 当前仅支持 owner_role 和 admin 两种角色
   - 不支持细粒度权限控制
   - 建议：引入 RBAC（基于角色的访问控制）

4. **前端状态管理**
   - 当前使用 React useState 管理状态
   - 复杂场景下状态管理分散
   - 建议：引入 Zustand 或 Redux

5. **API 分页**
   - 列表接口未实现分页
   - 大数据量时可能影响性能
   - 建议：增加 limit/offset 分页参数

6. **实时更新**
   - 前端需手动刷新获取最新数据
   - 不支持实时推送
   - 建议：引入 WebSocket 或 Server-Sent Events

7. **测试覆盖**
   - E2E 测试覆盖场景有限
   - 未覆盖所有边界条件
   - 建议：增加更多 E2E 测试用例

8. **国际化**
   - 前端界面仅支持中文
   - 不支持多语言切换
   - 建议：引入 i18n 国际化方案

9. **配置外部化**
   - 数据库配置硬编码在代码中
   - 部署时需修改代码
   - 建议：支持环境变量覆盖配置

10. **Docker 化**
    - 未提供容器化部署方案
    - 需手动配置运行环境
    - 建议：提供 Docker Compose 一键部署

---

## 改进建议

### 短期改进（1-2 周）

1. **增加 API 分页**
   ```python
   def list_tasks(skip: int = 0, limit: int = 100):
       return db.query(Task).offset(skip).limit(limit).all()
   ```

2. **配置外部化**
   ```python
   class Settings(BaseSettings):
       DB_HOST: str = os.getenv("DB_HOST", "localhost")
       DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
   ```

3. **增加更多 E2E 测试**
   - 覆盖权限校验场景
   - 覆盖状态转换场景

### 中期改进（1-2 月）

4. **引入 WebSocket 实时推送**
   ```python
   from fastapi import WebSocket
   
   @app.websocket("/ws")
   async def websocket_endpoint(websocket: WebSocket):
       await websocket.accept()
       # 推送任务更新
   ```

5. **RBAC 权限系统**
   - 定义角色和权限
   - 支持细粒度操作控制

6. **模板系统扩展**
   - 支持 Jinja2 模板
   - 支持自定义渲染函数

### 长期改进（3+ 月）

7. **Docker 化部署**
   ```yaml
   version: '3'
   services:
     api:
       build: ./backend
       ports:
         - "8000:8000"
     web:
       build: ./frontend
       ports:
         - "3000:3000"
   ```

8. **微服务拆分**
   - 任务服务
   - 审计服务
   - 通知服务

9. **性能优化**
   - 引入 Redis 缓存
   - 数据库读写分离

10. **监控告警**
    - Prometheus + Grafana
    - 日志聚合（ELK）
