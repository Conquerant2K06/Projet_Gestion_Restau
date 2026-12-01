from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from fastapi.middleware.cors import CORSMiddleware

import models, schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Copa del Mare API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Bienvenue sur l'API Copa del Mare"}

@app.get("/api/products", response_model=List[schemas.ProductResponse])
def get_products(db: Session = Depends(get_db)):
    return db.query(models.Product).all()

@app.get("/api/tables", response_model=List[schemas.TableResponse])
def get_tables(db: Session = Depends(get_db)):
    return db.query(models.Table).all()

@app.post("/api/orders", response_model=schemas.OrderResponse)
def create_order(order: schemas.OrderCreate, db: Session = Depends(get_db)):
    total_calcule = 0.0
    db_order = models.Order(total=0.0, status="OUVERTE")
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    
    for item in order.items:
        produit = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        if not produit:
            raise HTTPException(status_code=404, detail=f"Produit {item.product_id} non trouvé")
        total_calcule += produit.price * item.quantity
        db_item = models.OrderItem(
            order_id=db_order.id, product_id=item.product_id,
            quantity=item.quantity, note=item.note
        )
        db.add(db_item)
    
    db_order.total = total_calcule
    db.commit()
    db.refresh(db_order)
    return db_order

# ================= ROUTES ADMIN (COMMANDES) =================

@app.get("/api/orders")
def get_orders(db: Session = Depends(get_db)):
    orders = db.query(models.Order).order_by(models.Order.id.desc()).all()
    result = []
    for order in orders:
        items_details = []
        for item in order.items:
            product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
            items_details.append({
                "id": item.id,
                "product_name": product.name if product else "Inconnu",
                "quantity": item.quantity,
                "note": item.note
            })
        result.append({
            "id": order.id,
            "total": order.total,
            "status": order.status,
            "items": items_details
        })
    return result

@app.patch("/api/orders/{order_id}/status")
def update_order_status(order_id: int, status: str, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Commande non trouvée")
    order.status = status
    db.commit()
    return {"message": "Statut mis à jour", "new_status": status}

# ================= ROUTES AUTH =================

@app.post("/api/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Cet email est déjà utilisé")
    
    # 🛡️ SÉCURITÉ : On force le rôle à "client" quoi qu'il arrive
    new_user = models.User(
        nom=user.nom, prenom=user.prenom, 
        email=user.email, password=user.password, 
        role="client"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/api/login", response_model=schemas.UserResponse)
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(
        models.User.email == user.email, 
        models.User.password == user.password
    ).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect")
    return db_user

# ================= ROUTE POUR LE TABLEAU DE BORD =================

@app.get("/api/stats")
def get_stats(db: Session = Depends(get_db)):
    # On récupère toutes les commandes qui ne sont pas annulées
    orders = db.query(models.Order).filter(models.Order.status != 'ANNULEE').all()
    
    total_revenue = sum(o.total for o in orders)
    total_orders = len(orders)
    
    # On calcule la moyenne (en évitant la division par zéro)
    avg_ticket = (total_revenue / total_orders) if total_orders > 0 else 0
    
    return {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "avg_ticket": avg_ticket
    }

@app.get("/api/orders/{order_id}")
def get_order_by_id(order_id: int, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Commande non trouvée")
    
    items_details = []
    for item in order.items:
        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        items_details.append({
            "product_name": product.name if product else "Inconnu",
            "quantity": item.quantity,
            "note": item.note
        })
        
    return {
        "id": order.id,
        "total": order.total,
        "status": order.status,
        "items": items_details
    }