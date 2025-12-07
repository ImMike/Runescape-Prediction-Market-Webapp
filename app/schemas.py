from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# User schemas
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    rsn: Optional[str] = Field(None, max_length=12)


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    rsn: Optional[str]
    gp_balance: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Prediction schemas
class PredictionCreate(BaseModel):
    title: str = Field(..., min_length=10, max_length=200)
    description: Optional[str] = None
    category: str = "other"
    end_date: datetime
    
    # For item predictions
    item_id: Optional[int] = None
    item_name: Optional[str] = None
    target_price: Optional[int] = None
    price_direction: Optional[str] = None
    
    image_url: Optional[str] = None


class PredictionResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    category: str
    slug: str
    
    yes_price: float
    no_price: float
    total_volume: int
    yes_volume: int
    no_volume: int
    
    item_id: Optional[int]
    item_name: Optional[str]
    target_price: Optional[int]
    price_direction: Optional[str]
    
    created_at: datetime
    end_date: datetime
    status: str
    
    creator_id: int
    image_url: Optional[str]
    
    class Config:
        from_attributes = True
    
    @property
    def no_price(self) -> float:
        return round(1 - self.yes_price, 2)


class PredictionListResponse(BaseModel):
    predictions: List[PredictionResponse]
    total: int
    page: int
    pages: int


# Position schemas
class PlaceBet(BaseModel):
    prediction_id: int
    side: str = Field(..., pattern="^(yes|no)$")
    amount: int = Field(..., gt=0)  # GP in millions


class PositionResponse(BaseModel):
    id: int
    prediction_id: int
    side: str
    shares: float
    avg_price: float
    total_cost: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# GP Transaction schemas
class GPDeposit(BaseModel):
    amount: int = Field(..., gt=0)


class GPWithdraw(BaseModel):
    amount: int = Field(..., gt=0)
    rsn: str = Field(..., max_length=12)


class TransactionResponse(BaseModel):
    id: int
    transaction_type: str
    amount: int
    description: Optional[str]
    verification_code: Optional[str]
    verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Price history
class PriceHistoryResponse(BaseModel):
    timestamp: datetime
    yes_price: float
    
    class Config:
        from_attributes = True


# OSRS API schemas
class OSRSItemPrice(BaseModel):
    id: int
    name: str
    high: Optional[int]
    low: Optional[int]
    high_time: Optional[int]
    low_time: Optional[int]


class NewsItemResponse(BaseModel):
    id: int
    source: str
    title: str
    url: str
    content: Optional[str]
    published_at: Optional[datetime]
    
    class Config:
        from_attributes = True

