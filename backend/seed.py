import models
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)
db = SessionLocal()

print("--- DEBUT DU SCRIPT ---")

# 1. Remplissage des produits
if db.query(models.Product).count() == 0:
    print("La base est vide. Ajout des produits en cours...")
    
    produits = [
        models.Product(
            name="Thon braisé", 
            price=8000, 
            category="Poissons", 
            emoji="🐟", 
            desc="Thon frais de Bassam, braisé au feu de bois.", 
            image_url="https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?auto=format&fit=crop&w=500&q=80"
        ),
        models.Product(
            name="Blanquette de thon", 
            price=7500, 
            category="Poissons", 
            emoji="🐟", 
            desc="Thon frais mijoté dans une sauce blanche onctueuse.", 
            image_url="https://images.unsplash.com/photo-1534080564583-6be75777b70a?auto=format&fit=crop&w=500&q=80"
        ),
        models.Product(
            name="Poisson frit", 
            price=7000, 
            category="Poissons", 
            emoji="🐠", 
            desc="Poisson frais frit, servi avec attiéké.", 
            image_url="https://images.unsplash.com/photo-1580476262798-bddd9f4b7369?auto=format&fit=crop&w=500&q=80"
        ),
        models.Product(
            name="Pizza Mare", 
            price=9000, 
            category="Pizzas", 
            emoji="🍕", 
            desc="Base tomate, mozzarella, crevettes, calamars.", 
            image_url="https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=500&q=80"
        ),
        models.Product(
            name="Pizza Margherita", 
            price=7000, 
            category="Pizzas", 
            emoji="🍕", 
            desc="Tomate, mozzarella, basilic frais.", 
            image_url="https://images.unsplash.com/photo-1574071318508-1cdbab80d002?auto=format&fit=crop&w=500&q=80"
        ),
        models.Product(
            name="Pâtes aux fruits de mer", 
            price=8500, 
            category="Pâtes", 
            emoji="🍝", 
            desc="Linguine fraîches, crevettes, calamars, moules.", 
            image_url="https://images.unsplash.com/photo-1563379926898-05f4575a45d8?auto=format&fit=crop&w=500&q=80"
        ),
        models.Product(
            name="Steak grillé", 
            price=9500, 
            category="Viandes", 
            emoji="🥩", 
            desc="Steak de bœuf grillé, servi avec frites maison.", 
            image_url="https://images.unsplash.com/photo-1600891964092-4316c288032e?auto=format&fit=crop&w=500&q=80"
        ),
        models.Product(
            name="Cocktail maison", 
            price=5000, 
            category="Cocktails", 
            emoji="🍹", 
            desc="Cocktail signature au rhum, fruits frais.", 
            image_url="https://images.unsplash.com/photo-1514362545857-3bc16c4c7d1b?auto=format&fit=crop&w=500&q=80"
        )
    ]
    db.add_all(produits)
    print(f"{len(produits)} produits ajoutés !")
else:
    print("Les produits existent déjà en base.")

# 2. Remplissage des tables
if db.query(models.Table).count() == 0:
    tables = [
        models.Table(num="Table 1", zone="Terrasse", couverts=4, status="libre", info="Libre"),
        models.Table(num="Table 2", zone="Terrasse", couverts=2, status="occ", info="1 h 12"),
        models.Table(num="Table 3", zone="Salle", couverts=6, status="res", info="20:30"),
        models.Table(num="Table 4", zone="Salle", couverts=4, status="libre", info="Libre"),
        models.Table(num="Bar 1", zone="Bar", couverts=2, status="occ", info="0 h 25")
    ]
    db.add_all(tables)
    print("Tables ajoutées !")

# 3. Création de l'Admin
admin_email = "admin@copadelmare.ci"
if not db.query(models.User).filter(models.User.email == admin_email).first():
    admin = models.User(nom="Gérant", prenom="Admin", email=admin_email, password="admin123", role="admin")
    db.add(admin)
    print("Compte Admin créé ! (admin@copadelmare.ci / admin123)")
else:
    print("Le compte Admin existe déjà.")

db.commit()
db.close()
print("--- FIN DU SCRIPT : TOUT EST PRET ! ---")