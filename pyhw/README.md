## 概览
基于 Flask 的简易电商示例，涵盖商品浏览、搜索、购物车、下单、优惠码、评分/评论、留言反馈，以及基础的管理员后台（商品/优惠码/留言）。支持本地开发与生产部署（Gunicorn + Nginx）。

## 功能列表
- 账号：注册、登录、退出，管理员标记；会话基于 Flask-Login。
- 商品：列表分页（12/页）、搜索、价格过滤、排序，详情展示。
- 互动：商品评论（登录后）、评分（1-5 星）。
- 购物车与下单：加车、移除、结算；优惠码可选（默认 OFF20，满 100 打 8 折）。
- 订单：用户查看自己的订单；管理员可查看全部订单（但不显示详情按钮）。
- 留言：用户可提交反馈，管理员查看列表。
- 管理：管理员创建/编辑商品，管理优惠码（启用/停用）。

## 技术栈
- Flask + Flask-Login + Flask-WTF + SQLAlchemy
- 数据库：默认 SQLite，可改 MySQL/PostgreSQL（通过 DATABASE_URL）
- 前端：Jinja2 模板 + 轻量样式（static/）
- 部署：Gunicorn + Nginx（推荐），或开发模式内置服务器

## 目录结构（核心）
- app.py：应用工厂、蓝图注册、种子命令
- config.py：配置（SECRET_KEY、DATABASE_URL 等）
- extensions.py：db/login_manager/csrf 实例
- models.py：用户、商品、评论、评分、点赞、购物车、订单、优惠码、反馈等模型
- forms.py：注册、登录、评论、商品、购物车、评分、优惠码表单
- routes/
  - auth.py：注册/登录/退出
  - products.py：商品、购物车、订单、优惠码、评分
  - feedback.py：反馈提交与管理员视图
- templates/：页面模板
- static/：样式与资源

## 快速开始（本地/服务器）
1) 准备环境
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2) 环境变量（示例）
```bash
export FLASK_APP=app:create_app
export SECRET_KEY='please-change-me'
# 可选：export DATABASE_URL='sqlite:///app.db'  # 或 MySQL/PostgreSQL 连接串
```

3) 初始化数据库并写入演示数据
```bash
flask --app app:create_app seed
```
种子内容：管理员、30 个示例商品、优惠码 OFF20、大量评分/评论/订单、20+ 演示用户。

4) 运行
```bash
# 开发模式
flask --app app:create_app run --host 0.0.0.0 --port 5000

# 生产建议
gunicorn "app:create_app()" --bind 0.0.0.0:8000 --workers 3
```

## 账号与数据
- 管理员：admin@example.com / 123456（seed 自动创建）
- 演示用户：user1@example.com... 等（密码均为 password123）
- 优惠码：OFF20（满 100 打 8 折，激活状态）

## 关键配置
- SECRET_KEY：生产务必改为随机安全值
- DATABASE_URL：默认 sqlite:///app.db，可指向 RDS/MySQL/PostgreSQL
- WTF_CSRF_ENABLED：已开启

## 常用入口
- 首页/搜索/筛选：/
- 商品详情：/product/<id>
- 购物车：/cart
- 下单：/cart/checkout
- 我的订单：/orders
- 管理：/admin/product/new、/admin/product/<id>/edit、/admin/coupons
- 留言提交：/feedback/new（如有暴露），管理员查看：/feedback/admin

## 部署简述（Gunicorn + Nginx）
1. 服务器安装依赖并创建虚拟环境，按上文安装 requirements。
2. 设置环境变量：SECRET_KEY、DATABASE_URL（生产库）、FLASK_APP=app:create_app。
3. 初始化数据：flask --app app:create_app seed（或仅 create_all）。
4. 启动：gunicorn "app:create_app()" --bind 127.0.0.1:8000 --workers 3
5. Nginx 反代到 127.0.0.1:8000，并映射 /static 到项目 static/。
6. 使用 systemd/supervisor 持续守护 Gunicorn，certbot 配置 HTTPS。

## 手工验证要点
- 注册/登录/退出流程
- 评论与评分需登录，未登录应被拦截
- 购物车：加车、移除、结算，优惠码可为空
- 订单：普通用户仅看到自己的；管理员看到全部且无详情按钮
- 管理：仅管理员可创建/编辑商品、启停优惠码

## 常见命令
- 初始化+演示数据：flask --app app:create_app seed
- 开发启动：flask --app app:create_app run --host 0.0.0.0 --port 5000
- 生产启动（示例）：gunicorn "app:create_app()" --bind 0.0.0.0:8000 --workers 3
