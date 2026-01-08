
import sys
import os

# Add backend directory to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.core.local_database import init_local_db

if __name__ == "__main__":
    init_local_db()
