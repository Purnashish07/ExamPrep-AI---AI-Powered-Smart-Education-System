
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


# ==========================================
# USER MODEL
# ==========================================

class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    profile = db.relationship(
        "StudentProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"User('{self.email}')"


# ==========================================
# STUDENT PROFILE MODEL
# ==========================================

class StudentProfile(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        unique=True,
        nullable=False
    )

    education_level = db.Column(db.String(100))
    institution = db.Column(db.String(150))
    year_of_study = db.Column(db.String(50))
    stream = db.Column(db.String(100))
    target_exam = db.Column(db.String(150))
    preferred_language = db.Column(db.String(50))
    bio = db.Column(db.Text)

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    user = db.relationship(
        "User",
        back_populates="profile"
    )

    subjects = db.relationship(
        "Subject",
        back_populates="profile",
        cascade="all, delete-orphan"
    )


# ==========================================
# SUBJECT MODEL
# ==========================================

class Subject(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    subject_name = db.Column(db.String(100), nullable=False)

    profile_id = db.Column(
        db.Integer,
        db.ForeignKey("student_profile.id"),
        nullable=False
    )

    profile = db.relationship(
        "StudentProfile",
        back_populates="subjects"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    __table_args__ = (
        db.UniqueConstraint(
            "profile_id",
            "subject_name",
            name="unique_subject_per_profile"
        ),
    )


# ==========================================
# PHASE 4 - AI TUTOR CHAT MODELS
# ==========================================

class ChatSession(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    title = db.Column(
        db.String(150),
        default="New Conversation"
    )

    language = db.Column(
        db.String(20),
        default="English"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    messages = db.relationship(
        "ChatMessage",
        back_populates="chat_session",
        cascade="all, delete-orphan",
        order_by="ChatMessage.created_at"
    )


class ChatMessage(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    chat_session_id = db.Column(
        db.Integer,
        db.ForeignKey("chat_session.id"),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False
    )

    content = db.Column(
        db.Text,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    chat_session = db.relationship(
        "ChatSession",
        back_populates="messages"
    )


# ==========================================
# PHASE 5 - AI QUIZ & MOCK TEST MODELS
# ==========================================

class Quiz(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    title = db.Column(
        db.String(200),
        nullable=False
    )

    subject = db.Column(
        db.String(100),
        nullable=False
    )

    topic = db.Column(
        db.String(200),
        nullable=False
    )

    difficulty = db.Column(
        db.String(30),
        default="Medium"
    )

    language = db.Column(
        db.String(30),
        default="English"
    )

    total_questions = db.Column(
        db.Integer,
        nullable=False
    )

    duration_minutes = db.Column(
        db.Integer,
        nullable=False
    )

    total_marks = db.Column(
        db.Integer,
        default=0
    )

    score = db.Column(
        db.Integer,
        default=0
    )

    status = db.Column(
        db.String(30),
        default="in_progress"
    )

    started_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    completed_at = db.Column(
        db.DateTime
    )

    time_taken_seconds = db.Column(
        db.Integer,
        default=0
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    questions = db.relationship(
        "QuizQuestion",
        back_populates="quiz",
        cascade="all, delete-orphan",
        order_by="QuizQuestion.id"
    )

    answers = db.relationship(
        "QuizAnswer",
        back_populates="quiz",
        cascade="all, delete-orphan"
    )


class QuizQuestion(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    quiz_id = db.Column(
        db.Integer,
        db.ForeignKey("quiz.id"),
        nullable=False
    )

    question_text = db.Column(
        db.Text,
        nullable=False
    )

    # Stores the four options as a JSON list.
    options = db.Column(
        db.JSON,
        nullable=False
    )

    # Stores the correct option text.
    correct_answer = db.Column(
        db.String(500),
        nullable=False
    )

    explanation = db.Column(
        db.Text,
        nullable=False
    )

    marks = db.Column(
        db.Integer,
        default=1
    )

    quiz = db.relationship(
        "Quiz",
        back_populates="questions"
    )


class QuizAnswer(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    quiz_id = db.Column(
        db.Integer,
        db.ForeignKey("quiz.id"),
        nullable=False
    )

    question_id = db.Column(
        db.Integer,
        db.ForeignKey("quiz_question.id"),
        nullable=False
    )

    selected_answer = db.Column(
        db.String(500)
    )

    is_correct = db.Column(
        db.Boolean,
        default=False
    )

    marks_obtained = db.Column(
        db.Integer,
        default=0
    )

    answered_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    quiz = db.relationship(
        "Quiz",
        back_populates="answers"
    )

    question = db.relationship(
        "QuizQuestion"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "quiz_id",
            "question_id",
            name="unique_answer_per_quiz_question"
        ),
    )

# ==========================================
# PHASE 5 - QUIZ ATTEMPT MODEL
# ==========================================

class QuizAttempt(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    quiz_id = db.Column(
        db.Integer,
        db.ForeignKey("quiz.id"),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    score = db.Column(
        db.Integer,
        default=0
    )

    total_questions = db.Column(
        db.Integer,
        nullable=False
    )

    percentage = db.Column(
        db.Float,
        default=0
    )

    time_taken = db.Column(
        db.Integer,
        default=0
    )

    completed_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

from datetime import datetime
from extensions import db


class StudyPlan(db.Model):

    __tablename__ = "study_plans"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    title = db.Column(db.String(200), nullable=False)

    start_date = db.Column(db.Date, nullable=False)

    end_date = db.Column(db.Date, nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    tasks = db.relationship(
        "StudyTask",
        backref="study_plan",
        cascade="all, delete-orphan",
        lazy=True
    )


class StudyTask(db.Model):

    __tablename__ = "study_tasks"

    id = db.Column(db.Integer, primary_key=True)

    plan_id = db.Column(
        db.Integer,
        db.ForeignKey("study_plans.id"),
        nullable=False
    )

    subject = db.Column(
        db.String(150),
        nullable=False
    )

    topic = db.Column(
        db.String(200),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    task_date = db.Column(
        db.Date,
        nullable=False
    )

    start_time = db.Column(
        db.String(20),
        nullable=True
    )

    duration_minutes = db.Column(
        db.Integer,
        default=60
    )

    priority = db.Column(
        db.String(20),
        default="Medium"
    )

    status = db.Column(
        db.String(20),
        default="pending"
    )

    completed_at = db.Column(
        db.DateTime,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
