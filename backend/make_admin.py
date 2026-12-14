"""Usage : python make_admin.py email@exemple.com
   Promeut l'utilisateur correspondant au rôle 'admin'."""
import sys
from database import SessionLocal
import models

if len(sys.argv) < 2:
    print("Usage : python make_admin.py <email>")
    sys.exit(1)

email = sys.argv[1].strip().lower()
db = SessionLocal()
try:
    u = db.query(models.User).filter(models.User.email == email).first()
    if not u:
        print(f"❌ Aucun utilisateur avec l'e-mail {email}")
        sys.exit(2)
    u.role = "admin"
    db.commit()
    print(f"✅ {u.name} <{u.email}> est maintenant administrateur.")
finally:
    db.close()