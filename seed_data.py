"""
Seed the database with example users, predictions, and bets
Run this after starting the server at least once (to create the DB)
"""

import sys
sys.path.insert(0, '.')

from datetime import datetime, timedelta
from app.database import SessionLocal, engine, Base
from app.models import User, Prediction, Position, PriceHistory, GPTransaction
from app.auth import get_password_hash
import random

# Create tables
Base.metadata.create_all(bind=engine)

def create_slug(title, pred_id):
    import re
    slug = re.sub(r'[^a-zA-Z0-9\s-]', '', title.lower())
    slug = re.sub(r'[\s-]+', '-', slug).strip('-')
    return f"{slug[:50]}-{pred_id}"

def seed():
    db = SessionLocal()
    
    try:
        # Check if already seeded
        if db.query(User).first():
            print("Database already has data. Clearing and re-seeding...")
            db.query(PriceHistory).delete()
            db.query(Position).delete()
            db.query(GPTransaction).delete()
            db.query(Prediction).delete()
            db.query(User).delete()
            db.commit()
        
        print("Creating users...")
        
        # Create demo users
        users = [
            User(
                username="zezima",
                email="zezima@rsmarket.com",
                hashed_password=get_password_hash("password123"),
                rsn="Zezima",
                gp_balance=5000  # 5B GP
            ),
            User(
                username="woox",
                email="woox@rsmarket.com",
                hashed_password=get_password_hash("password123"),
                rsn="Woox",
                gp_balance=2500
            ),
            User(
                username="settled",
                email="settled@rsmarket.com",
                hashed_password=get_password_hash("password123"),
                rsn="Settled",
                gp_balance=1000
            ),
            User(
                username="demo",
                email="demo@rsmarket.com",
                hashed_password=get_password_hash("demo"),
                rsn="DemoPlayer",
                gp_balance=500  # 500M GP to start
            ),
        ]
        
        for user in users:
            db.add(user)
        db.commit()
        
        # Refresh to get IDs
        for user in users:
            db.refresh(user)
        
        print(f"Created {len(users)} users")
        print("Creating predictions...")
        
        # Create predictions
        predictions_data = [
            {
                "title": "Will Twisted Bow price exceed 1.5B GP by March 2025?",
                "description": "The Twisted Bow is currently trading around 1.2B GP. This market resolves YES if the GE price exceeds 1,500,000,000 GP at any point before the end date.",
                "category": "items",
                "yes_price": 0.35,
                "total_volume": 2500,
                "yes_volume": 875,
                "no_volume": 1625,
                "item_id": 20997,
                "item_name": "Twisted bow",
                "target_price": 1500000000,
                "price_direction": "above",
                "end_date": datetime(2025, 3, 31),
                "creator_id": users[0].id
            },
            {
                "title": "Will Jagex release Sailing skill in 2025?",
                "description": "Sailing won the Player Power Poll. This market resolves YES if the Sailing skill is officially released (not beta) by December 31, 2025.",
                "category": "updates",
                "yes_price": 0.72,
                "total_volume": 5200,
                "yes_volume": 3744,
                "no_volume": 1456,
                "end_date": datetime(2025, 12, 31),
                "creator_id": users[1].id
            },
            {
                "title": "Will there be a new Raids 4 announcement in 2025?",
                "description": "Resolves YES if Jagex officially announces a fourth raid (not including Raids 3 variants or hard modes).",
                "category": "updates",
                "yes_price": 0.45,
                "total_volume": 1800,
                "yes_volume": 810,
                "no_volume": 990,
                "end_date": datetime(2025, 12, 31),
                "creator_id": users[0].id
            },
            {
                "title": "Will Scythe of Vitur drop below 400M GP?",
                "description": "The Scythe has been declining. Resolves YES if GE price goes below 400,000,000 GP.",
                "category": "items",
                "yes_price": 0.58,
                "total_volume": 3100,
                "yes_volume": 1798,
                "no_volume": 1302,
                "item_id": 22325,
                "item_name": "Scythe of vitur",
                "target_price": 400000000,
                "price_direction": "below",
                "end_date": datetime(2025, 6, 30),
                "creator_id": users[2].id
            },
            {
                "title": "Will a PvP world tournament have over 1000 participants?",
                "description": "Resolves YES if any official Jagex PvP tournament in 2025 has more than 1000 registered participants.",
                "category": "pvp",
                "yes_price": 0.28,
                "total_volume": 890,
                "yes_volume": 249,
                "no_volume": 641,
                "end_date": datetime(2025, 12, 31),
                "creator_id": users[1].id
            },
            {
                "title": "Will someone achieve a sub-50 minute Theatre of Blood completion?",
                "description": "Current record is around 51 minutes. Resolves YES if a verified sub-50 minute ToB completion is achieved.",
                "category": "pvm",
                "yes_price": 0.42,
                "total_volume": 1500,
                "yes_volume": 630,
                "no_volume": 870,
                "end_date": datetime(2025, 12, 31),
                "creator_id": users[0].id
            },
            {
                "title": "Will Dragon Claws exceed 100M GP?",
                "description": "Dragon Claws have been rising with PKing popularity. Resolves YES if price exceeds 100M.",
                "category": "items",
                "yes_price": 0.65,
                "total_volume": 2200,
                "yes_volume": 1430,
                "no_volume": 770,
                "item_id": 13652,
                "item_name": "Dragon claws",
                "target_price": 100000000,
                "price_direction": "above",
                "end_date": datetime(2025, 6, 30),
                "creator_id": users[2].id
            },
            {
                "title": "Will OSRS player count exceed 200k concurrent?",
                "description": "Resolves YES if OSRS hits 200,000+ concurrent players at any point (tracked via official sources).",
                "category": "community",
                "yes_price": 0.22,
                "total_volume": 4500,
                "yes_volume": 990,
                "no_volume": 3510,
                "end_date": datetime(2025, 12, 31),
                "creator_id": users[1].id
            },
            {
                "title": "Will Nex drop rates be buffed in 2025?",
                "description": "Resolves YES if Jagex announces or implements any buff to Nex unique drop rates.",
                "category": "pvm",
                "yes_price": 0.38,
                "total_volume": 1200,
                "yes_volume": 456,
                "no_volume": 744,
                "end_date": datetime(2025, 12, 31),
                "creator_id": users[0].id
            },
            {
                "title": "Will Bandos Chestplate exceed 25M GP?",
                "description": "BCP has been stable around 18-20M. Resolves YES if it exceeds 25M on the GE.",
                "category": "items",
                "yes_price": 0.31,
                "total_volume": 1800,
                "yes_volume": 558,
                "no_volume": 1242,
                "item_id": 11832,
                "item_name": "Bandos chestplate",
                "target_price": 25000000,
                "price_direction": "above",
                "end_date": datetime(2025, 6, 30),
                "creator_id": users[2].id
            },
            {
                "title": "Will there be a new F2P boss in 2025?",
                "description": "Resolves YES if Jagex releases a new boss accessible to free-to-play players.",
                "category": "updates",
                "yes_price": 0.15,
                "total_volume": 650,
                "yes_volume": 98,
                "no_volume": 552,
                "end_date": datetime(2025, 12, 31),
                "creator_id": users[1].id
            },
            {
                "title": "Will Settled complete a new restricted account series?",
                "description": "Resolves YES if Settled (Swampletics creator) announces AND completes a new restricted account challenge series.",
                "category": "community",
                "yes_price": 0.55,
                "total_volume": 3200,
                "yes_volume": 1760,
                "no_volume": 1440,
                "end_date": datetime(2025, 12, 31),
                "creator_id": users[0].id
            },
        ]
        
        predictions = []
        for i, pred_data in enumerate(predictions_data):
            pred = Prediction(
                title=pred_data["title"],
                description=pred_data["description"],
                category=pred_data["category"],
                yes_price=pred_data["yes_price"],
                total_volume=pred_data["total_volume"],
                yes_volume=pred_data["yes_volume"],
                no_volume=pred_data["no_volume"],
                item_id=pred_data.get("item_id"),
                item_name=pred_data.get("item_name"),
                target_price=pred_data.get("target_price"),
                price_direction=pred_data.get("price_direction"),
                end_date=pred_data["end_date"],
                creator_id=pred_data["creator_id"],
                slug="",
                status="active"
            )
            db.add(pred)
            db.commit()
            db.refresh(pred)
            
            # Update slug
            pred.slug = create_slug(pred.title, pred.id)
            db.commit()
            
            predictions.append(pred)
            
            # Add price history (simulate some movement)
            base_price = pred_data["yes_price"]
            for days_ago in range(30, 0, -1):
                # Random walk around base price
                variation = random.uniform(-0.08, 0.08)
                price = max(0.05, min(0.95, base_price + variation))
                
                history = PriceHistory(
                    prediction_id=pred.id,
                    yes_price=round(price, 4),
                    timestamp=datetime.utcnow() - timedelta(days=days_ago, hours=random.randint(0, 23))
                )
                db.add(history)
            
            # Add current price
            history = PriceHistory(
                prediction_id=pred.id,
                yes_price=pred_data["yes_price"],
                timestamp=datetime.utcnow()
            )
            db.add(history)
        
        db.commit()
        print(f"Created {len(predictions)} predictions with price history")
        
        print("Creating sample positions...")
        
        # Create some positions for users
        positions_data = [
            (users[0], predictions[0], "yes", 50, 0.35),
            (users[0], predictions[1], "yes", 100, 0.70),
            (users[1], predictions[0], "no", 75, 0.65),
            (users[1], predictions[3], "yes", 40, 0.55),
            (users[2], predictions[1], "no", 30, 0.30),
            (users[2], predictions[7], "yes", 60, 0.20),
        ]
        
        for user, pred, side, cost, price in positions_data:
            shares = cost / price
            position = Position(
                user_id=user.id,
                prediction_id=pred.id,
                side=side,
                shares=round(shares, 2),
                avg_price=price,
                total_cost=cost
            )
            db.add(position)
            
            # Add transaction
            tx = GPTransaction(
                user_id=user.id,
                transaction_type="bet",
                amount=-cost,
                description=f"Bet {side.upper()} on: {pred.title[:40]}...",
                verified=True
            )
            db.add(tx)
        
        db.commit()
        print(f"Created {len(positions_data)} positions")
        
        # Add some deposit transactions for demo user
        demo_user = users[3]
        deposit_tx = GPTransaction(
            user_id=demo_user.id,
            transaction_type="deposit",
            amount=500,
            description="Initial deposit - 500M GP",
            verification_code="RS-DEMO1234",
            verified=True
        )
        db.add(deposit_tx)
        db.commit()
        
        print("\n" + "="*50)
        print("DATABASE SEEDED SUCCESSFULLY!")
        print("="*50)
        print("\nDemo Account:")
        print("  Username: demo")
        print("  Password: demo")
        print("  Balance: 500M GP")
        print("\nOther test accounts (password: password123):")
        print("  - zezima (5B GP)")
        print("  - woox (2.5B GP)")
        print("  - settled (1B GP)")
        print("\nCreated:")
        print(f"  - {len(users)} users")
        print(f"  - {len(predictions)} predictions")
        print(f"  - {len(positions_data)} positions")
        print("\nRefresh http://localhost:8000 to see the predictions!")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed()

