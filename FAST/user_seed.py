from sqlalchemy.orm import sessionmaker
from app.models.user import User  # Ensure this points to your SQLAlchemy User model
from app.db.session import engine # Your database engine configuration

# Create a session
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

# 30 Records with CM/CF prefixes
users_to_add = [
    {"full_name": "Alice Nakato", "national_id": "CF10293847", "phone_number": "701123456", "email": "alice.n@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Brian Omondi", "national_id": "CM56473829", "phone_number": "772234567", "email": "brian.o@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Carol Adong", "national_id": "CF99887766", "phone_number": "755345678", "email": "carol.a@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "David Ssekala", "national_id": "CM44332211", "phone_number": "782456789", "email": "david.s@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Evelyn Kusiima", "national_id": "CF12345678", "phone_number": "704567890", "email": "evelyn.k@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Frank Musoke", "national_id": "CM87654321", "phone_number": "776678901", "email": "frank.m@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Grace Atim", "national_id": "CF22334455", "phone_number": "750789012", "email": "grace.a@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Henry Mugisha", "national_id": "CM66778899", "phone_number": "788890123", "email": "henry.m@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Irene Babirye", "national_id": "CF11992288", "phone_number": "702901234", "email": "irene.b@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "James Okello", "national_id": "CM55443322", "phone_number": "771012345", "email": "james.o@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Kevin Lubega", "national_id": "CM33669911", "phone_number": "759123456", "email": "kevin.l@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Linda Nambalirwa", "national_id": "CF77441100", "phone_number": "785234567", "email": "linda.n@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Moses Kato", "national_id": "CM99001122", "phone_number": "703345678", "email": "moses.k@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Nancy Acen", "national_id": "CF44556677", "phone_number": "777456789", "email": "nancy.a@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Oscar Turyasiima", "national_id": "CM88229933", "phone_number": "754567890", "email": "oscar.t@example.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Patricia Akello", "national_id": "CF11447700", "phone_number": "781678901", "email": "patricia.a@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Quinto Oola", "national_id": "CM33221100", "phone_number": "706789012", "email": "quinto.o@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Rachel Namanya", "national_id": "CF55992233", "phone_number": "773890123", "email": "rachel.n@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Samuel Ddungu", "national_id": "CM66114400", "phone_number": "752901234", "email": "samuel.d@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Tina Nabwire", "national_id": "CF22770055", "phone_number": "787012345", "email": "tina.n@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Umaru Juma", "national_id": "CM99336611", "phone_number": "708123456", "email": "umaru.j@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Vanesa Auma", "national_id": "CF44882266", "phone_number": "774234567", "email": "vanesa.a@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "William Kigozi", "national_id": "CM77553311", "phone_number": "751345678", "email": "william.k@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Xena Namuli", "national_id": "CF11559933", "phone_number": "786456789", "email": "xena.n@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Yasin Mutebi", "national_id": "CM66003399", "phone_number": "709567890", "email": "yasin.m@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Zaina Nakitende", "national_id": "CF22448800", "phone_number": "779678901", "email": "zaina.n@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Andrew Ssebyala", "national_id": "CM88440022", "phone_number": "758789012", "email": "andrew.s@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Betty Nanziri", "national_id": "CF33551177", "phone_number": "783890123", "email": "betty.n@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Charles Okot", "national_id": "CM99552288", "phone_number": "707901234", "email": "charles.o@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False},
    {"full_name": "Diana Kansiime", "national_id": "CF44663300", "phone_number": "770012345", "email": "diana.k@ex.com", "password": "Password123", "role": "member", "is_active": True, "is_approved": False}
]

try:
    # Bulk insertion
    db.bulk_insert_mappings(User, users_to_add)
    db.commit()
    print(f"Successfully registered {len(users_to_add)} users.")
except Exception as e:
    db.rollback()
    print(f"Error: {e}")
finally:
    db.close()