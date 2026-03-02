from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from extensions import db
from models import (
    Product,
    Comment,
    CartItem,
    Order,
    OrderItem,
    Coupon,
    ProductRating,
    ProductLike,
)
from forms import CommentForm, ProductForm, AddToCartForm, CouponForm, RatingForm, ManageCouponForm


bp = Blueprint("products", __name__)


@bp.route("/")
def index():
    q = request.args.get("q", "").strip()
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    sort = request.args.get("sort", "new")
    page = request.args.get("page", 1, type=int)
    per_page = 12

    query = Product.query
    if q:
        like = f"%{q}%"
        query = query.filter((Product.title.ilike(like)) | (Product.description.ilike(like)))
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    if sort == "price_asc":
        query = query.order_by(Product.price.asc())
    elif sort == "price_desc":
        query = query.order_by(Product.price.desc())
    else:
        query = query.order_by(Product.id.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    products = pagination.items
    return render_template(
        "products/index.html",
        products=products,
        q=q,
        min_price=min_price,
        max_price=max_price,
        sort=sort,
        pagination=pagination,
    )


@bp.route("/product/<int:product_id>", methods=["GET", "POST"])
def detail(product_id):
    product = Product.query.get_or_404(product_id)
    form = CommentForm()
    rating_form = RatingForm()
    rating_form.stars.data = rating_form.stars.data or "5"
    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash("请先登录后再评论", "warning")
            return redirect(url_for("auth.login", next=request.url))
        comment = Comment(body=form.body.data, user_id=current_user.id, product_id=product.id)
        db.session.add(comment)
        db.session.commit()
        flash("评论已发布", "success")
        return redirect(url_for("products.detail", product_id=product.id))
    comments = Comment.query.filter_by(product_id=product.id).order_by(Comment.created_at.desc()).all()
    user_rating = None
    if current_user.is_authenticated:
        user_rating = ProductRating.query.filter_by(user_id=current_user.id, product_id=product.id).first()
    ratings = ProductRating.query.filter_by(product_id=product.id).order_by(ProductRating.created_at.desc()).all()
    avg_rating = None
    if ratings:
        avg_rating = round(sum(r.stars for r in ratings) / len(ratings), 1)
    liked = False
    if current_user.is_authenticated:
        liked = ProductLike.query.filter_by(user_id=current_user.id, product_id=product.id).first() is not None
    add_form = AddToCartForm()
    add_form.quantity.data = add_form.quantity.data or 1
    return render_template(
        "products/detail.html",
        product=product,
        form=form,
        comments=comments,
        rating_form=rating_form,
        ratings=ratings,
        avg_rating=avg_rating,
        user_rating=user_rating,
        liked=liked,
        add_form=add_form,
    )


@bp.route("/product/<int:product_id>/rate", methods=["POST"])
@login_required
def rate_product(product_id):
    product = Product.query.get_or_404(product_id)
    form = RatingForm()
    if form.validate_on_submit():
        stars = int(form.stars.data)
        if stars < 1 or stars > 5:
            flash("评分需在 1-5 星之间", "warning")
            return redirect(url_for("products.detail", product_id=product.id))
        existing = ProductRating.query.filter_by(user_id=current_user.id, product_id=product.id).first()
        if existing:
            existing.stars = stars
            existing.comment = form.comment.data
            existing.created_at = datetime.utcnow()
            flash("评分已更新", "success")
        else:
            rating = ProductRating(
                user_id=current_user.id,
                product_id=product.id,
                stars=stars,
                comment=form.comment.data,
            )
            db.session.add(rating)
            flash("评分已提交", "success")
        db.session.commit()
    else:
        flash("评分提交失败，请检查填写", "danger")
    return redirect(url_for("products.detail", product_id=product.id))


@bp.route("/product/<int:product_id>/like", methods=["POST"])
@login_required
def like_product(product_id):
    product = Product.query.get_or_404(product_id)
    existing = ProductLike.query.filter_by(user_id=current_user.id, product_id=product.id).first()
    if existing:
        db.session.delete(existing)
        flash("已取消点赞", "info")
    else:
        like = ProductLike(user_id=current_user.id, product_id=product.id)
        db.session.add(like)
        flash("已点赞", "success")
    db.session.commit()
    return redirect(url_for("products.detail", product_id=product.id))


@bp.route("/admin/product/new", methods=["GET", "POST"])
@login_required
def create_product():
    if not current_user.is_admin:
        flash("无权限", "danger")
        return redirect(url_for("products.index"))

    form = ProductForm()
    if form.validate_on_submit():
        product = Product(
            title=form.title.data,
            description=form.description.data,
            price=form.price.data,
            stock=form.stock.data,
            image_url=form.image_url.data,
        )
        db.session.add(product)
        db.session.commit()
        flash("商品创建成功", "success")
        return redirect(url_for("products.index"))
    return render_template("products/create.html", form=form)


@bp.route("/admin/product/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
def edit_product(product_id):
    if not current_user.is_admin:
        flash("无权限", "danger")
        return redirect(url_for("products.index"))

    product = Product.query.get_or_404(product_id)
    form = ProductForm(obj=product)
    if form.validate_on_submit():
        form.populate_obj(product)
        db.session.commit()
        flash("商品已更新", "success")
        return redirect(url_for("products.detail", product_id=product.id))
    return render_template("products/edit.html", form=form, product=product)


@bp.route("/cart")
@login_required
def view_cart():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    coupon_form = CouponForm()
    subtotal = sum(float(item.product.price) * item.quantity for item in items if item.product)
    return render_template("products/cart.html", items=items, subtotal=subtotal, coupon_form=coupon_form)


@bp.route("/cart/add/<int:product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    form = AddToCartForm()
    if not form.validate_on_submit():
        flash("数量不合法", "warning")
        return redirect(url_for("products.detail", product_id=product.id))

    qty = form.quantity.data
    if product.stock is not None and qty > product.stock:
        flash("库存不足", "danger")
        return redirect(url_for("products.detail", product_id=product.id))

    item = CartItem.query.filter_by(user_id=current_user.id, product_id=product.id).first()
    if item:
        new_qty = item.quantity + qty
        if product.stock is not None and new_qty > product.stock:
            flash("库存不足", "danger")
            return redirect(url_for("products.detail", product_id=product.id))
        item.quantity = new_qty
    else:
        item = CartItem(user_id=current_user.id, product_id=product.id, quantity=qty)
        db.session.add(item)
    db.session.commit()
    flash("已加入购物车", "success")
    return redirect(url_for("products.view_cart"))


@bp.route("/cart/remove/<int:item_id>", methods=["POST"])
@login_required
def remove_cart_item(item_id):
    item = CartItem.query.filter_by(id=item_id, user_id=current_user.id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    flash("已移除", "info")
    return redirect(url_for("products.view_cart"))


def _apply_coupon(code: str, amount: float):
    if not code:
        return 0, None
    coupon = Coupon.query.filter_by(code=code.strip(), is_active=True).first()
    if not coupon:
        return 0, None
    if coupon.expires_at and coupon.expires_at < datetime.utcnow():
        return 0, None
    if amount < float(coupon.min_amount or 0):
        return 0, None
    if coupon.discount_type == "percent":
        discount = amount * float(coupon.value) / 100
    else:
        discount = float(coupon.value)
    discount = min(discount, amount)
    return discount, coupon


@bp.route("/cart/checkout", methods=["POST"])
@login_required
def checkout():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not items:
        flash("购物车为空", "warning")
        return redirect(url_for("products.view_cart"))

    coupon_form = CouponForm()
    raw_code = request.form.get("code", "").strip()
    if raw_code:
        coupon_code = raw_code
    else:
        coupon_code = None

    subtotal = 0
    for item in items:
        if item.product is None:
            continue
        if item.product.stock is not None and item.quantity > item.product.stock:
            flash(f"{item.product.title} 库存不足", "danger")
            return redirect(url_for("products.view_cart"))
        subtotal += float(item.product.price) * item.quantity

    discount = 0
    coupon_used = None
    if coupon_code:
        discount, coupon_used = _apply_coupon(coupon_code, subtotal)
        if coupon_used is None:
            flash("优惠码无效或不满足条件", "warning")
            return redirect(url_for("products.view_cart"))

    final_amount = subtotal - discount
    order = Order(
        user_id=current_user.id,
        total_amount=subtotal,
        discount_amount=discount,
        final_amount=final_amount,
        status="created",
        coupon_code=coupon_used.code if coupon_used else None,
    )
    db.session.add(order)
    db.session.flush()

    for item in items:
        if item.product is None:
            continue
        order_item = OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.product.price,
        )
        db.session.add(order_item)
        if item.product.stock is not None:
            item.product.stock = max(0, item.product.stock - item.quantity)
        db.session.delete(item)

    db.session.commit()
    flash("下单成功，状态：created", "success")
    return redirect(url_for("products.order_detail", order_id=order.id))


@bp.route("/orders")
@login_required
def order_list():
    if current_user.is_admin:
        orders = (
            Order.query.order_by(Order.created_at.desc())
            .join(Order.user)
            .options()
            .all()
        )
    else:
        orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template("products/orders.html", orders=orders)


@bp.route("/orders/<int:order_id>")
@login_required
def order_detail(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template("products/order_detail.html", order=order)


@bp.route("/admin/coupons", methods=["GET", "POST"])
@login_required
def coupon_admin():
    if not current_user.is_admin:
        flash("无权限", "danger")
        return redirect(url_for("products.index"))
    form = ManageCouponForm()
    if form.validate_on_submit():
        exists = Coupon.query.filter_by(code=form.code.data.strip()).first()
        if exists:
            flash("优惠码已存在", "warning")
        else:
            coupon = Coupon(
                code=form.code.data.strip(),
                description=form.description.data,
                discount_type=form.discount_type.data,
                value=form.value.data,
                min_amount=form.min_amount.data or 0,
                is_active=form.is_active.data,
            )
            db.session.add(coupon)
            db.session.commit()
            flash("优惠码已创建", "success")
            return redirect(url_for("products.coupon_admin"))
    coupons = Coupon.query.order_by(Coupon.id.desc()).all()
    return render_template("products/coupons.html", form=form, coupons=coupons)


@bp.route("/admin/coupons/<int:coupon_id>/toggle", methods=["POST"])
@login_required
def coupon_toggle(coupon_id):
    if not current_user.is_admin:
        flash("无权限", "danger")
        return redirect(url_for("products.index"))
    coupon = Coupon.query.get_or_404(coupon_id)
    coupon.is_active = not coupon.is_active
    db.session.commit()
    flash("状态已更新", "success")
    return redirect(url_for("products.coupon_admin"))
