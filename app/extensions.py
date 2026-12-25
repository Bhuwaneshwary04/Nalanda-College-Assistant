
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect

# Database extension
db = SQLAlchemy()

# Admin authentication
login_manager = LoginManager()

# Database migration management
migrate = Migrate()

# Form security
csrf = CSRFProtect()
