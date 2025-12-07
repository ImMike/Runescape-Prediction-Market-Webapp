# ⚔️ RSMarket - RuneScape Prediction Market

A **Polymarket-style prediction market** for Old School RuneScape. Bet on OSRS outcomes using GP!

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green)
![License](https://img.shields.io/badge/License-MIT-gold)

---

## 📸 Screenshots & Design Inspiration

> Design inspired by [Polymarket](https://polymarket.com) - the world's largest prediction market

### Polymarket Design Reference
*Our UI is modeled after Polymarket's clean, professional trading interface*

![Polymarket Homepage](screenshots/polymarket-example-1.png)

![Polymarket Market Detail](screenshots/polymarket-example-2.png)

### RSMarket Features
- **Dark theme** with OSRS gold (#d4af37) accents
- **Prediction cards** with YES/NO percentages and GP prices
- **Live charts** showing market sentiment over time
- **Trading panel** for placing GP bets
- **Category filters** (Items, Updates, PvP, PvM, Economy, Community)

---

## 🎮 Features

- **🔮 Prediction Markets** - Create and bet on yes/no predictions about OSRS
- **💰 GP Banking System** - Deposit and withdraw in-game GP to trade on the platform
- **📊 Item Price Predictions** - Bet on whether item prices will go up or down
- **📈 Live Price Charts** - Track market sentiment over time with Chart.js
- **🔗 OSRS API Integration** - Real-time item prices from the OSRS Wiki API
- **📰 Reddit Feed** - Stay updated with r/2007scape posts
- **🐦 Social Sharing** - Share predictions on Twitter and Discord
- **🎨 Beautiful Dark UI** - Polymarket-inspired design with OSRS theming

---

## 📦 Prediction Categories

| Category | Description |
|----------|-------------|
| 💰 **Items** | Price predictions for weapons, armor, rares |
| 📢 **Updates** | Will Jagex release feature X by date Y? |
| ⚔️ **PvP** | Player vs Player predictions |
| 🐉 **PvM** | Boss and PvM content predictions |
| 📊 **Economy** | General game economy predictions |
| 👥 **Community** | Content creators, events, and more |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- pip

### Installation

1. **Clone this repository:**
```bash
git clone https://github.com/ImMike/Runescape-Prediction-Market-Webapp.git
cd Runescape-Prediction-Market-Webapp
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run the development server:**
```bash
python run.py
```

4. **Open http://localhost:8000** in your browser

5. **(Optional) Seed with example data:**
```bash
python seed_data.py
```

---

## 💰 GP Banking System

The platform uses an **in-game GP escrow system**:

### Deposits
1. Request a deposit on your profile page
2. Receive a unique verification code (e.g., `RS-A1B2C3D4`)
3. Trade the GP amount to the holding account in-game
4. Include the verification code in the trade message
5. Your balance updates once verified

### Withdrawals
1. Request withdrawal on your profile page
2. Specify your RSN and amount
3. Receive GP in-game from the holding account

### How Betting Works
- All bets are in **millions of GP**
- Each share pays out **1M GP** if correct
- Example: 35% chance = **350K GP** per share (pay 350K, win 1M)

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **Backend** | FastAPI (Python) |
| **Database** | SQLite + SQLAlchemy |
| **Frontend** | Vanilla HTML/CSS/JS + Jinja2 |
| **Auth** | JWT tokens + bcrypt |
| **Charts** | Chart.js |
| **APIs** | OSRS Wiki Prices API, Reddit RSS |

---

## 📁 Project Structure

```
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app & page routes
│   ├── routes.py        # API endpoints
│   ├── models.py        # SQLAlchemy models
│   ├── schemas.py       # Pydantic schemas
│   ├── auth.py          # Authentication
│   ├── database.py      # Database config
│   └── osrs_api.py      # OSRS Wiki API client
├── templates/           # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html       # Homepage
│   ├── market.html      # Market detail page
│   ├── create.html      # Create prediction
│   ├── profile.html     # User profile & GP bank
│   ├── login.html
│   └── register.html
├── static/
│   ├── css/style.css    # Main styles
│   └── js/app.js        # Frontend JavaScript
├── requirements.txt
├── run.py               # Dev server entry point
├── seed_data.py         # Sample data generator
└── README.md
```

---

## 🔗 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/register` | POST | Create account |
| `/api/auth/login` | POST | Login |
| `/api/auth/me` | GET | Get current user |
| `/api/predictions` | GET | List predictions |
| `/api/predictions` | POST | Create prediction |
| `/api/predictions/{slug}` | GET | Get prediction details |
| `/api/predictions/{id}/history` | GET | Get price history |
| `/api/bet` | POST | Place a bet |
| `/api/positions` | GET | Get your positions |
| `/api/gp/deposit` | POST | Request GP deposit |
| `/api/gp/withdraw` | POST | Request GP withdrawal |
| `/api/gp/transactions` | GET | Transaction history |
| `/api/osrs/items/search` | GET | Search OSRS items |
| `/api/osrs/items/{id}/price` | GET | Get item price |
| `/api/news` | GET | Get Reddit/Wiki news |

📚 **Full API docs:** http://localhost:8000/docs

---

## 🎨 Design Inspiration

The UI is heavily inspired by [Polymarket](https://polymarket.com) with adaptations for the OSRS theme:

- **Dark blue/gray color scheme** matching Polymarket's sleek look
- **Gold accents** (#d4af37) inspired by OSRS gold
- **Cinzel font** for headers (medieval feel)
- **JetBrains Mono** for numbers/prices
- **Green** for "Yes" positions, **Red** for "No" positions

---

## 🧪 Demo Accounts

After running `seed_data.py`:

| Username | Password | GP Balance |
|----------|----------|------------|
| `demo` | `demo` | 500M GP |
| `zezima` | `password123` | 5B GP |
| `woox` | `password123` | 2.5B GP |
| `settled` | `password123` | 1B GP |

---

## ⚠️ Disclaimer

This is a **fan project** and is not affiliated with Jagex or Polymarket. 

- Always gamble responsibly
- In-game item trading carries inherent risks
- This is for educational/entertainment purposes

---

## 📄 License

MIT License - feel free to use this for your own projects!

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first.

---

<p align="center">
  Made with ⚔️ for the OSRS community
</p>
