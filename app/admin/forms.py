
from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    PasswordField,
    SubmitField,
    TextAreaField,
    SelectField
)

from wtforms.validators import DataRequired, Length, Optional


# Admin Login Form
class AdminLoginForm(FlaskForm):

    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Username is required."),
            Length(max=80)
        ]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Password is required."),
            Length(max=128)
        ]
    )

    submit = SubmitField("Login")


# Stay Signed In Form
class StaySignedInForm(FlaskForm):

    stay_signed_in = SubmitField("Stay signed in")

    not_now = SubmitField("Not now")


# FAQ Management Form
class FAQForm(FlaskForm):

    # FAQ Question
    question = TextAreaField(
        "Question",
        validators=[
            DataRequired(message="Question is required."),
            Length(max=2000)
        ]
    )
        # Alternative ways of asking the same question
    question_variants = TextAreaField(
        "Alternative Questions",
        validators=[
            Optional(),
            Length(max=5000)
        ]
    )

    # FAQ Answer
    answer = TextAreaField(
        "Answer",
        validators=[
            DataRequired(message="Answer is required."),
            Length(max=5000)
        ]
    )

    # FAQ Category
    category = SelectField(
        "Category",
        choices=[
            ("", "Select Category"),
            ("Admissions", "Admissions"),
            ("Fees", "Fees"),
            ("Courses", "Courses"),
            ("Placements", "Placements"),
            ("Examinations", "Examinations"),
            ("Hostel", "Hostel"),
            ("General", "General")
        ],
        validators=[
            DataRequired(message="Please select a category.")
        ]
    )

    submit = SubmitField("Save FAQ")
