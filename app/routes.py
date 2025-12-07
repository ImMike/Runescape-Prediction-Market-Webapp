from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import Optional, List
from datetime import datetime, timedelta
import secrets
import re

from .database import get_db
from .models import User, Prediction, Position, GPTransaction, PriceHistory, NewsItem, PredictionStatus
from .schemas import (
    UserCreate, UserLogin, UserResponse, TokenResponse,
    PredictionCreate, PredictionResponse, PredictionListResponse,
    PlaceBet, PositionResponse,
    GPDeposit, GPWithdraw, TransactionResponse,
    PriceHistoryResponse, NewsItemResponse
)
from .auth import get_password_hash, verify_password, create_access_token, get_current_user, require_user
from .osrs_api import osrs_price_api, osrs_news_api

router = APIRouter()


def create_slug(title: str, prediction_id: int) -> str:
    """Create URL-friendly slug from title"""
    slug = re.sub(r'[^a-zA-Z0-9\s-]', '', title.lower())
    slug = re.sub(r'[\s-]+', '-', slug).strip('-')
    return f"{slug[:50]}-{prediction_id}"


# ============== AUTH ROUTES ==============

@router.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        rsn=user_data.rsn,
        gp_balance=0
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create token
    token = create_access_token({"sub": user.id})
    
    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user)
    )


@router.post("/auth/login", response_model=TokenResponse)
async def login(login_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == login_data.username).first()
    
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({"sub": user.id})
    
    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user)
    )


@router.get("/auth/me", response_model=UserResponse)
async def get_me(user: User = Depends(require_user)):
    return UserResponse.model_validate(user)


# ============== PREDICTION ROUTES ==============

@router.get("/predictions", response_model=PredictionListResponse)
async def list_predictions(
    category: Optional[str] = None,
    status: Optional[str] = "active",
    sort: str = "volume",  # volume, newest, ending
    page: int = 1,
    limit: int = 20,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Prediction)
    
    # Filters
    if category:
        query = query.filter(Prediction.category == category)
    if status:
        query = query.filter(Prediction.status == status)
    if search:
        query = query.filter(Prediction.title.ilike(f"%{search}%"))
    
    # Sorting
    if sort == "volume":
        query = query.order_by(desc(Prediction.total_volume))
    elif sort == "newest":
        query = query.order_by(desc(Prediction.created_at))
    elif sort == "ending":
        query = query.order_by(Prediction.end_date)
    
    # Pagination
    total = query.count()
    pages = (total + limit - 1) // limit
    predictions = query.offset((page - 1) * limit).limit(limit).all()
    
    return PredictionListResponse(
        predictions=[PredictionResponse.model_validate(p) for p in predictions],
        total=total,
        page=page,
        pages=pages
    )


@router.get("/predictions/{slug}", response_model=PredictionResponse)
async def get_prediction(slug: str, db: Session = Depends(get_db)):
    prediction = db.query(Prediction).filter(Prediction.slug == slug).first()
    if not prediction:
        # Try by ID
        try:
            pred_id = int(slug)
            prediction = db.query(Prediction).filter(Prediction.id == pred_id).first()
        except ValueError:
            pass
    
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    return PredictionResponse.model_validate(prediction)


@router.post("/predictions", response_model=PredictionResponse)
async def create_prediction(
    data: PredictionCreate,
    user: User = Depends(require_user),
    db: Session = Depends(get_db)
):
    prediction = Prediction(
        title=data.title,
        description=data.description,
        category=data.category,
        end_date=data.end_date,
        item_id=data.item_id,
        item_name=data.item_name,
        target_price=data.target_price,
        price_direction=data.price_direction,
        creator_id=user.id,
        image_url=data.image_url,
        yes_price=0.5,
        slug=""  # Will update after commit
    )
    
    db.add(prediction)
    db.commit()
    db.refresh(prediction)
    
    # Update slug with ID
    prediction.slug = create_slug(data.title, prediction.id)
    db.commit()
    db.refresh(prediction)
    
    # Create initial price history entry
    history = PriceHistory(prediction_id=prediction.id, yes_price=0.5)
    db.add(history)
    db.commit()
    
    return PredictionResponse.model_validate(prediction)


@router.get("/predictions/{prediction_id}/history", response_model=List[PriceHistoryResponse])
async def get_price_history(
    prediction_id: int,
    hours: int = 168,  # 1 week default
    db: Session = Depends(get_db)
):
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    history = db.query(PriceHistory).filter(
        PriceHistory.prediction_id == prediction_id,
        PriceHistory.timestamp >= cutoff
    ).order_by(PriceHistory.timestamp).all()
    
    return [PriceHistoryResponse.model_validate(h) for h in history]


# ============== BETTING ROUTES ==============

@router.post("/bet", response_model=PositionResponse)
async def place_bet(
    bet: PlaceBet,
    user: User = Depends(require_user),
    db: Session = Depends(get_db)
):
    # Get prediction
    prediction = db.query(Prediction).filter(Prediction.id == bet.prediction_id).first()
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    if prediction.status != PredictionStatus.ACTIVE.value:
        raise HTTPException(status_code=400, detail="Prediction is not active")
    
    if prediction.end_date < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Prediction has ended")
    
    # Check balance
    if user.gp_balance < bet.amount:
        raise HTTPException(status_code=400, detail="Insufficient GP balance")
    
    # Calculate price and shares
    price = prediction.yes_price if bet.side == "yes" else prediction.no_price
    shares = bet.amount / price
    
    # Update user balance
    user.gp_balance -= bet.amount
    
    # Create or update position
    existing_position = db.query(Position).filter(
        Position.user_id == user.id,
        Position.prediction_id == prediction.id,
        Position.side == bet.side
    ).first()
    
    if existing_position:
        # Update existing position
        total_shares = existing_position.shares + shares
        total_cost = existing_position.total_cost + bet.amount
        existing_position.shares = total_shares
        existing_position.total_cost = total_cost
        existing_position.avg_price = total_cost / total_shares
        position = existing_position
    else:
        # Create new position
        position = Position(
            user_id=user.id,
            prediction_id=prediction.id,
            side=bet.side,
            shares=shares,
            avg_price=price,
            total_cost=bet.amount
        )
        db.add(position)
    
    # Update prediction volumes
    prediction.total_volume += bet.amount
    if bet.side == "yes":
        prediction.yes_volume += bet.amount
    else:
        prediction.no_volume += bet.amount
    
    # Update market price (simple AMM model)
    total = prediction.yes_volume + prediction.no_volume
    if total > 0:
        new_yes_price = prediction.yes_volume / total
        new_yes_price = max(0.01, min(0.99, new_yes_price))  # Clamp between 1% and 99%
        prediction.yes_price = round(new_yes_price, 4)
        
        # Record price history
        history = PriceHistory(
            prediction_id=prediction.id,
            yes_price=prediction.yes_price
        )
        db.add(history)
    
    # Record transaction
    transaction = GPTransaction(
        user_id=user.id,
        transaction_type="bet",
        amount=-bet.amount,
        description=f"Bet {bet.side.upper()} on: {prediction.title[:50]}",
        verified=True
    )
    db.add(transaction)
    
    db.commit()
    db.refresh(position)
    
    return PositionResponse.model_validate(position)


@router.get("/positions", response_model=List[PositionResponse])
async def get_my_positions(
    user: User = Depends(require_user),
    db: Session = Depends(get_db)
):
    positions = db.query(Position).filter(Position.user_id == user.id).all()
    return [PositionResponse.model_validate(p) for p in positions]


# ============== GP BANK ROUTES ==============

@router.post("/gp/deposit", response_model=TransactionResponse)
async def request_deposit(
    deposit: GPDeposit,
    user: User = Depends(require_user),
    db: Session = Depends(get_db)
):
    # Generate verification code for in-game trade
    verification_code = f"RS-{secrets.token_hex(4).upper()}"
    
    transaction = GPTransaction(
        user_id=user.id,
        transaction_type="deposit",
        amount=deposit.amount,
        description=f"Deposit request for {deposit.amount}M GP",
        verification_code=verification_code,
        verified=False
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    
    return TransactionResponse.model_validate(transaction)


@router.post("/gp/deposit/{transaction_id}/verify")
async def verify_deposit(
    transaction_id: int,
    db: Session = Depends(get_db)
):
    """Admin endpoint to verify a deposit after in-game trade"""
    transaction = db.query(GPTransaction).filter(
        GPTransaction.id == transaction_id,
        GPTransaction.transaction_type == "deposit"
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    if transaction.verified:
        raise HTTPException(status_code=400, detail="Already verified")
    
    # Update user balance
    user = db.query(User).filter(User.id == transaction.user_id).first()
    user.gp_balance += transaction.amount
    transaction.verified = True
    
    db.commit()
    
    return {"status": "verified", "new_balance": user.gp_balance}


@router.post("/gp/withdraw", response_model=TransactionResponse)
async def request_withdrawal(
    withdraw: GPWithdraw,
    user: User = Depends(require_user),
    db: Session = Depends(get_db)
):
    if user.gp_balance < withdraw.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    # Generate verification code
    verification_code = f"WD-{secrets.token_hex(4).upper()}"
    
    # Deduct from balance immediately (pending withdrawal)
    user.gp_balance -= withdraw.amount
    
    transaction = GPTransaction(
        user_id=user.id,
        transaction_type="withdraw",
        amount=-withdraw.amount,
        description=f"Withdrawal to RSN: {withdraw.rsn}",
        verification_code=verification_code,
        verified=False
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    
    return TransactionResponse.model_validate(transaction)


@router.get("/gp/transactions", response_model=List[TransactionResponse])
async def get_transactions(
    user: User = Depends(require_user),
    limit: int = 50,
    db: Session = Depends(get_db)
):
    transactions = db.query(GPTransaction).filter(
        GPTransaction.user_id == user.id
    ).order_by(desc(GPTransaction.created_at)).limit(limit).all()
    
    return [TransactionResponse.model_validate(t) for t in transactions]


# ============== OSRS DATA ROUTES ==============

@router.get("/osrs/items/search")
async def search_items(q: str = Query(..., min_length=2)):
    items = await osrs_price_api.search_items(q)
    return items


@router.get("/osrs/items/{item_id}/price")
async def get_item_price(item_id: int):
    prices = await osrs_price_api.get_latest_prices(item_id)
    return prices


@router.get("/osrs/items/{item_id}/history")
async def get_item_history(item_id: int, timestep: str = "6h"):
    if timestep not in ["5m", "1h", "6h", "24h"]:
        raise HTTPException(status_code=400, detail="Invalid timestep")
    history = await osrs_price_api.get_item_timeseries(item_id, timestep)
    return history


# ============== NEWS ROUTES ==============

@router.get("/news", response_model=List[NewsItemResponse])
async def get_news(
    source: Optional[str] = None,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    # Try to get from cache first
    query = db.query(NewsItem)
    if source:
        query = query.filter(NewsItem.source == source)
    
    cached = query.order_by(desc(NewsItem.fetched_at)).limit(limit).all()
    
    # If cache is old or empty, refresh
    if not cached or (datetime.utcnow() - cached[0].fetched_at).total_seconds() > 300:
        # Fetch fresh data
        reddit_posts = await osrs_news_api.get_reddit_posts(limit=limit)
        
        # Clear old cache and save new
        if not source or source == "reddit":
            db.query(NewsItem).filter(NewsItem.source == "reddit").delete()
            for post in reddit_posts:
                news_item = NewsItem(**post)
                db.add(news_item)
        
        db.commit()
        
        # Re-query
        query = db.query(NewsItem)
        if source:
            query = query.filter(NewsItem.source == source)
        cached = query.order_by(desc(NewsItem.published_at)).limit(limit).all()
    
    return [NewsItemResponse.model_validate(n) for n in cached]


# ============== STATS ROUTES ==============

@router.get("/stats")
async def get_platform_stats(db: Session = Depends(get_db)):
    total_users = db.query(func.count(User.id)).scalar()
    total_predictions = db.query(func.count(Prediction.id)).scalar()
    active_predictions = db.query(func.count(Prediction.id)).filter(
        Prediction.status == PredictionStatus.ACTIVE.value
    ).scalar()
    total_volume = db.query(func.sum(Prediction.total_volume)).scalar() or 0
    
    return {
        "total_users": total_users,
        "total_predictions": total_predictions,
        "active_predictions": active_predictions,
        "total_volume_millions": total_volume
    }

