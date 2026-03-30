from flask_wtf import FlaskForm
from wtforms import (StringField, PasswordField, TextAreaField, BooleanField,
                     SelectField, SubmitField, RadioField, URLField, SelectMultipleField)
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional, URL, ValidationError
from models import User


class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(3, 20)])
    email    = StringField('Email',    validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(8)])
    confirm  = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit   = SubmitField('Sign Up')

    def validate_username(self, f):
        if User.query.filter_by(username=f.data).first():
            raise ValidationError('That username is taken.')
    def validate_email(self, f):
        if User.query.filter_by(email=f.data).first():
            raise ValidationError('Email already registered.')


class LoginForm(FlaskForm):
    identifier = StringField('Email or Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit   = SubmitField('Log In')


class PostForm(FlaskForm):
    title      = StringField('Title', validators=[DataRequired(), Length(1, 300)])
    post_type  = RadioField('Post Type', choices=[('text','Text'),('link','Link')], default='text')
    content    = TextAreaField('Text (optional)')
    link_url   = StringField('URL', validators=[Optional()])
    community  = SelectField('Community', coerce=int, choices=[])
    tags       = StringField('Flair / Tags (comma-separated)', validators=[Optional()])
    is_nsfw    = BooleanField('NSFW')
    visibility = RadioField('Privacy', choices=[('public','Public (Everyone can view)'),('private','Private (Select users only)')], default='public')
    allowed_users = SelectMultipleField('Who can view? (Hold Ctrl/Cmd to select multiple)', coerce=int, choices=[])
    published  = BooleanField('Post now', default=True)
    submit     = SubmitField('Post')


class CommentForm(FlaskForm):
    content = TextAreaField('What are your thoughts?', validators=[DataRequired(), Length(1, 10000)])
    submit  = SubmitField('Comment')


class CommunityForm(FlaskForm):
    name         = StringField('Community Name (no spaces)', validators=[DataRequired(), Length(3, 21)])
    display_name = StringField('Display Name', validators=[DataRequired(), Length(3, 80)])
    description  = TextAreaField('Description', validators=[Optional(), Length(0, 500)])
    banner_color = StringField('Banner Color', default='#FF4500')
    submit       = SubmitField('Create Community')


class ProfileForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(3, 20)])
    bio      = TextAreaField('Bio', validators=[Optional(), Length(0, 200)])
    submit   = SubmitField('Save')


class SearchForm(FlaskForm):
    q      = StringField('Search', validators=[DataRequired()])
    submit = SubmitField('Search')


class PasswordResetRequestForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Request Password Reset')

    def validate(self, extra_validators=None):
        if not super().validate(extra_validators):
            return False
        user = User.query.filter_by(username=self.username.data, email=self.email.data).first()
        if not user:
            self.username.errors.append('No account found with this username and email combination.')
            return False
        return True


class PasswordResetForm(FlaskForm):
    password = PasswordField('New Password', validators=[DataRequired(), Length(8)])
    confirm  = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit   = SubmitField('Reset Password')