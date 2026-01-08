
import sys
import os
from datetime import datetime

# Add backend directory to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.core.local_database import SessionLocal
from app.models.user import User

def init_anon_user():
    db = SessionLocal()
    try:
        print("Checking for 'anonymous' user in local database...")
        user = db.query(User).filter(User.id == "anonymous").first()
        if user:
            print("✅ 'anonymous' user FOUND in local database.")
        else:
            print("❌ 'anonymous' user NOT FOUND in local database.")
            print("Creating 'anonymous' user...")
            
            new_user = User(
                id="anonymous",
                email="anonymous@example.com",
                username="anonymous",
                full_name="Anonymous User",
                is_active=True,
                is_premium=False,
                role="user",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                last_login=datetime.utcnow()
            )
            
            db.add(new_user)
            db.commit()
            print("✅ 'anonymous' user CREATED successfully in local database.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_anon_user()
