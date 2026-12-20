import os
import sys

project_home = "/home/yourusername/ScholarCheck"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.environ["SECRET_KEY"] = "REPLACE_WITH_A_LONG_RANDOM_SECRET_KEY"
os.environ["ADMIN_PASSWORD"] = "REPLACE_WITH_A_STRONG_UNIQUE_ADMIN_PASSWORD"
os.environ["FLASK_ENV"] = "production"

from app import create_app

application = create_app()
