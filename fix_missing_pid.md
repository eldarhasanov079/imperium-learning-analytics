# Fix Missing p_id for Users

If a user registered but doesn't have a p_id assigned, you can fix it:

## Option 1: Manual Fix via Backend Script

Run this in the backend directory:

```bash
cd backend
source .venv/bin/activate
python3 << 'PYEOF'
from app.db import SessionLocal
from app.models.user_db import User
from sqlalchemy import text

db = SessionLocal()
try:
    # Find user by email
    email = "YOUR_EMAIL_HERE"  # Replace with actual email
    user = db.query(User).filter(User.email == email).first()
    
    if user:
        if not user.student_id:
            # Get random p_id
            result = db.execute(
                text("SELECT p_id FROM la_dataset_person_dim ORDER BY RANDOM() LIMIT 1")
            ).fetchone()
            
            if result and result[0]:
                user.student_id = str(result[0]).strip()
                db.commit()
                print(f"✅ Assigned p_id {user.student_id} to {user.email}")
            else:
                print("❌ Could not get p_id from database")
        else:
            print(f"✅ User already has p_id: {user.student_id}")
    else:
        print(f"❌ User not found: {email}")
finally:
    db.close()
PYEOF
```

## Option 2: Just Log In Again

The improved AuthContext will now automatically sync and assign p_id on login.
Just log out and log back in - it should fix itself!

## Option 3: Check Browser Console

Open browser DevTools (F12) and check the Console tab.
Look for sync errors - they will show what's failing.
