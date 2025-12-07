from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from .database import Base


class PredictionStatus(str, enum.Enum):
    ACTIVE = "active"
    RESOLVED_YES = "resolved_yes"
    RESOLVED_NO = "resolved_no"
    CANCELLED = "cancelled"


class PredictionCategory(str, enum.Enum):
    ITEMS = "items"           # Item price predictions
    UPDATES = "updates"       # Game update predictions
    PVP = "pvp"              # PvP/clan related
    PVESCAPE = "pvm"             # Boss/PvM related
    ECONOMY = "economy"       # General economy predictions
    COMMUNITY = "community"   # Community events, content creators
    OTHER = "other"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    rsn = Column(String(12), nullable=True)  # RuneScape Name (max 12 chars)
    gp_balance = Column(Integer, default=0)  # GP in their "bank" (stored in millions)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    positions = relationship("Position", back_populates="user")
    created_predictions = relationship("Prediction", back_populates="creator")
    transactions = relationship("GPTransaction", back_populates="user")


class Prediction(Base):
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), default=PredictionCategory.OTHER.value)
    
    # Market data
    yes_price = Column(Float, default=0.5)  # Price in cents (0-100)
    total_volume = Column(Integer, default=0)  # Total GP wagered (in millions)
    yes_volume = Column(Integer, default=0)
    no_volume = Column(Integer, default=0)
    
    # Item-specific (for price predictions)
    item_id = Column(Integer, nullable=True)  # OSRS item ID if applicable
    item_name = Column(String(100), nullable=True)
    target_price = Column(Integer, nullable=True)  # Target price for item predictions
    price_direction = Column(String(10), nullable=True)  # "above" or "below"
    
    # Timing
    created_at = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime, nullable=False)
    resolved_at = Column(DateTime, nullable=True)
    
    # Status
    status = Column(String(20), default=PredictionStatus.ACTIVE.value)
    
    # Creator
    creator_id = Column(Integer, ForeignKey("users.id"))
    creator = relationship("User", back_populates="created_predictions")
    
    # Relationships
    positions = relationship("Position", back_populates="prediction")
    price_history = relationship("PriceHistory", back_populates="prediction")
    
    # Social/sharing
    slug = Column(String(100), unique=True, index=True)  # URL-friendly slug
    image_url = Column(String(500), nullable=True)
    
    @property
    def no_price(self):
        return round(1 - self.yes_price, 2)


class Position(Base):
    __tablename__ = "positions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    prediction_id = Column(Integer, ForeignKey("predictions.id"))
    
    side = Column(String(3), nullable=False)  # "yes" or "no"
    shares = Column(Float, nullable=False)  # Number of shares
    avg_price = Column(Float, nullable=False)  # Average entry price
    total_cost = Column(Integer, nullable=False)  # Total GP spent (millions)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="positions")
    prediction = relationship("Prediction", back_populates="positions")


class PriceHistory(Base):
    __tablename__ = "price_history"
    
    id = Column(Integer, primary_key=True, index=True)
    prediction_id = Column(Integer, ForeignKey("predictions.id"))
    yes_price = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    prediction = relationship("Prediction", back_populates="price_history")


class GPTransaction(Base):
    __tablename__ = "gp_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    transaction_type = Column(String(20), nullable=False)  # deposit, withdraw, bet, payout
    amount = Column(Integer, nullable=False)  # GP amount in millions
    description = Column(String(200), nullable=True)
    
    # For verification
    verification_code = Column(String(50), nullable=True)
    verified = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="transactions")


class NewsItem(Base):
    """Cached news from Reddit and Wiki"""
    __tablename__ = "news_items"
    
    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(20), nullable=False)  # "reddit" or "wiki"
    title = Column(String(500), nullable=False)
    url = Column(String(500), nullable=False)
    content = Column(Text, nullable=True)
    published_at = Column(DateTime, nullable=True)
    fetched_at = Column(DateTime, default=datetime.utcnow)

