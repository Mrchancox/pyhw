import click
import random
from decimal import Decimal
from flask import Flask
from config import Config
from extensions import db, login_manager, csrf


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from routes.auth import bp as auth_bp
    from routes.products import bp as products_bp
    from routes.feedback import bp as feedback_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(feedback_bp)

    register_commands(app)

    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000, debug=True)


def register_commands(app: Flask) -> None:
    @app.cli.command("seed")
    def seed():
        from models import User, Product, Coupon, Comment, ProductLike, ProductRating, Order, OrderItem, CartItem, Feedback

        if not User.query.filter_by(email="admin@example.com").first():
            admin = User(name="管理员", email="admin@example.com", is_admin=True)
            admin.set_password("123456")
            db.session.add(admin)
            click.echo("已创建管理员 admin@example.com / 123456")

        if Product.query.count() == 0:
            base_images = [
                "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1200&q=80",
                "https://images.unsplash.com/photo-1523475472560-d2df97ec485c?auto=format&fit=crop&w=1200&q=80",
                "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=1200&q=80",
                "https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?auto=format&fit=crop&w=1200&q=80",
                "https://images.unsplash.com/photo-1509395176047-4a66953fd231?auto=format&fit=crop&w=1200&q=80",
                "https://images.unsplash.com/photo-1453928582365-b6ad33cbcf64?auto=format&fit=crop&w=1200&q=80",
                "https://images.unsplash.com/photo-1472437774355-71ab6752b434?auto=format&fit=crop&w=1200&q=80",
                "https://images.unsplash.com/photo-1508615039623-a25605d2b022?auto=format&fit=crop&w=1200&q=80",
                "https://images.unsplash.com/photo-1505678261036-a3fcc5e884ee?auto=format&fit=crop&w=1200&q=80",
                "https://images.unsplash.com/photo-1510511459019-5dda7724fd87?auto=format&fit=crop&w=1200&q=80",
            ]
            categories = ["compute", "storage", "network", "database", "ops", "security", "media", "bigdata", "ai", "communication", "middleware"]
            titles = [
                "云服务器基础版",
                "云服务器增强型",
                "对象存储标准型",
                "对象存储归档",
                "全站 CDN 加速",
                "全球流量调度",
                "托管数据库 MySQL",
                "托管数据库 Postgres",
                "云数据库备份服务",
                "日志采集与检索",
                "消息队列标准版",
                "消息队列顺序版",
                "边缘节点加速",
                "Web 应用防火墙",
                "域名解析 DNS Pro",
                "监控与告警中心",
                "自动化运维编排",
                "容器服务 Kubernetes",
                "无服务器函数",
                "视频点播转码",
                "大数据计算 Spark",
                "Hadoop 数据湖",
                "AI 推理 GPU",
                "AI 训练 GPU",
                "短信通知",
                "邮件推送",
                "私有网络 VPC",
                "零信任访问",
                "对象存储图片处理",
                "数据可视化看板",
            ]
            sample = []
            for i in range(30):
                img = random.choice(base_images)
                cat = random.choice(categories)
                price = round(random.uniform(9, 299), 2)
                stock = random.randint(10, 300)
                title = titles[i % len(titles)]
                sample.append(
                    Product(
                        title=title,
                        description=f"预置的演示商品：{title}，覆盖计算、存储、网络等场景。",
                        price=price,
                        stock=stock,
                        image_url=img,
                        category=cat,
                    )
                )
            db.session.add_all(sample)
            click.echo("已创建 30 个示例商品")

        if not Coupon.query.filter_by(code="OFF20").first():
            coupon = Coupon(
                code="OFF20",
                description="满 100 元享 20% 折扣",
                discount_type="percent",
                value=20,
                min_amount=100,
                is_active=True,
            )
            db.session.add(coupon)
            click.echo("已创建优惠码 OFF20")

        # Demo users (增加数量，便于随机点赞/评论/评分)
        demo_users = [
            {"name": "Alice", "email": "alice@example.com"},
            {"name": "Bob", "email": "bob@example.com"},
        ] + [
            {"name": f"User{i}", "email": f"user{i}@example.com"}
            for i in range(1, 21)
        ]
        for u in demo_users:
            if not User.query.filter_by(email=u["email"]).first():
                user = User(name=u["name"], email=u["email"])
                user.set_password("password123")
                db.session.add(user)

        db.session.flush()

        all_users = User.query.all()
        all_products = Product.query.all()

        # Likes 3-20 per product
        for prod in all_products:
            k = random.randint(3, min(20, len(all_users)))
            for user in random.sample(all_users, k):
                if not ProductLike.query.filter_by(user_id=user.id, product_id=prod.id).first():
                    db.session.add(ProductLike(user_id=user.id, product_id=prod.id))

        # Ratings 3-20 per product
        for prod in all_products:
            k = random.randint(3, min(20, len(all_users)))
            for user in random.sample(all_users, k):
                if not ProductRating.query.filter_by(user_id=user.id, product_id=prod.id).first():
                    stars = random.randint(3, 5)
                    db.session.add(
                        ProductRating(
                            user_id=user.id,
                            product_id=prod.id,
                            stars=stars,
                            comment="演示评分",
                        )
                    )

        # Comments 3-20 per product
        for prod in all_products:
            k = random.randint(3, min(20, len(all_users)))
            for user in random.sample(all_users, k):
                db.session.add(
                    Comment(
                        body="演示评论，体验不错。",
                        user_id=user.id,
                        product_id=prod.id,
                    )
                )

        # Orders: create 3 orders per demo user
        for user in all_users:
            for _ in range(3):
                chosen = random.sample(all_products, k=min(3, len(all_products)))
                subtotal = 0
                order = Order(user_id=user.id, total_amount=0, discount_amount=0, final_amount=0, status="created")
                db.session.add(order)
                db.session.flush()
                for p in chosen:
                    qty = random.randint(1, 3)
                    price = Decimal(str(p.price))
                    subtotal += float(price) * qty
                    db.session.add(
                        OrderItem(order_id=order.id, product_id=p.id, quantity=qty, unit_price=price)
                    )
                    if p.stock is not None:
                        p.stock = max(0, p.stock - qty)
                discount = 0
                if subtotal >= 100:
                    discount = subtotal * 0.2
                order.total_amount = subtotal
                order.discount_amount = discount
                order.final_amount = subtotal - discount
                order.status = "created"

        # Feedback
        feedback_samples = [
            {"name": "游客", "email": "guest@example.com", "category": "suggestion", "content": "增加 GPU 规格选择"},
            {"name": "运营", "email": "ops@example.com", "category": "complaint", "content": "日志检索有时延迟"},
            {"name": "开发", "email": "dev@example.com", "category": "suggestion", "content": "希望支持 Webhook 回调"},
        ]
        for fb in feedback_samples:
            db.session.add(Feedback(**fb))

        db.session.commit()
        click.echo("seed 完成")
