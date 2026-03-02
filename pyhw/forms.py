from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    SubmitField,
    TextAreaField,
    DecimalField,
    IntegerField,
    SelectField,
    BooleanField,
)
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange


class RegisterForm(FlaskForm):
    name = StringField("昵称", validators=[DataRequired(), Length(max=64)])
    email = StringField("邮箱", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("密码", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("确认密码", validators=[DataRequired(), EqualTo("password", message="两次密码需一致")])
    submit = SubmitField("注册")


class LoginForm(FlaskForm):
    email = StringField("邮箱", validators=[DataRequired(), Email()])
    password = PasswordField("密码", validators=[DataRequired()])
    submit = SubmitField("登录")


class CommentForm(FlaskForm):
    body = TextAreaField("评论", validators=[DataRequired(), Length(max=500)])
    submit = SubmitField("提交")


class ProductForm(FlaskForm):
    title = StringField("标题", validators=[DataRequired(), Length(max=120)])
    description = TextAreaField("描述", validators=[DataRequired()])
    price = DecimalField("价格", validators=[DataRequired(), NumberRange(min=0)], places=2)
    stock = IntegerField("库存", validators=[DataRequired(), NumberRange(min=0)])
    image_url = StringField("图片链接", validators=[Length(max=255)])
    submit = SubmitField("保存")


class FeedbackForm(FlaskForm):
    name = StringField("称呼", validators=[DataRequired(), Length(max=64)])
    email = StringField("邮箱", validators=[DataRequired(), Email(), Length(max=120)])
    category = SelectField(
        "类型",
        choices=[("suggestion", "建议"), ("complaint", "投诉")],
        validators=[DataRequired()],
    )
    content = TextAreaField("内容", validators=[DataRequired(), Length(max=1000)])
    submit = SubmitField("提交")


class AddToCartForm(FlaskForm):
    quantity = IntegerField("数量", validators=[DataRequired(), NumberRange(min=1, max=99)])
    submit = SubmitField("加入购物车")


class CouponForm(FlaskForm):
    code = StringField("优惠码", validators=[DataRequired(), Length(max=50)])
    submit = SubmitField("应用")


class RatingForm(FlaskForm):
    stars = SelectField(
        "评分",
        choices=[(str(i), f"{i} 星") for i in range(1, 6)],
        validators=[DataRequired()],
    )
    comment = TextAreaField("评价", validators=[Length(max=500)])
    submit = SubmitField("提交评分")


class ManageCouponForm(FlaskForm):
    code = StringField("优惠码", validators=[DataRequired(), Length(max=50)])
    description = StringField("描述", validators=[Length(max=200)])
    discount_type = SelectField(
        "类型",
        choices=[("percent", "折扣百分比"), ("amount", "固定减免")],
        validators=[DataRequired()],
    )
    value = DecimalField("折扣值", validators=[DataRequired(), NumberRange(min=0)], places=2)
    min_amount = DecimalField("最低消费", validators=[NumberRange(min=0)], places=2, default=0)
    is_active = BooleanField("启用", default=True)
    submit = SubmitField("保存")
