# Meal Planner App

A full-stack meal planning application to track nutrition and calories using AI.

## Stack
- **Backend**: FastAPI, Python 3.11
- **Database**: NeonDB (PostgreSQL)
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **AI**: OpenRouter API (GPT-4o Mini Free)
- **Analytics**: Pandas
- **Deployment**: Vercel (Coming soon)

## Features

✅ **Phase 1: Backend Foundation**
- FastAPI with CORS enabled
- NeonDB PostgreSQL connection
- Automatic database table creation (meals, weekly_goals)
- Health check endpoint

✅ **Phase 2: AI Integration**
- OpenRouter API integration for meal nutrition extraction
- POST /meals/log - Log meals in plain English, get AI nutrition analysis
- GET /meals/today - Retrieve today's meals
- DELETE /meals/{id} - Delete meals
- JSON parsing from AI responses

✅ **Phase 3: Frontend & Analytics**
- Beautiful responsive HTML UI with gradient design
- Real-time meal tracking table
- Daily nutrition summary cards (Calories, Protein, Carbs, Fats)
- Weekly breakdown with Pandas analytics
- Loading spinner and error handling
- Auto-refresh on meal log/delete

## Getting Started

### Prerequisites
- Python 3.8+
- PostgreSQL (NeonDB free tier)
- OpenRouter API key (free tier with gpt-4o-mini:free)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/mohammadmazeed/meal-planner
   cd meal-planner
   ```

2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create `.env` file:
   ```
   DATABASE_URL=postgresql://user:password@host/database
   OPENROUTER_API_KEY=sk-or-v1-xxxxx
   ENVIRONMENT=development
   ```

5. Initialize database:
   ```bash
   python database.py
   ```

6. Run the server:
   ```bash
   python -m uvicorn main:app --reload
   ```

7. Open browser:
   ```
   http://localhost:8000
   ```

## API Endpoints

### Meal Management
- `POST /meals/log` - Log a meal (AI extracts nutrition)
- `GET /meals/today` - Get today's meals
- `DELETE /meals/{id}` - Delete a meal

### Nutrition Summary
- `GET /nutrition/today-summary` - Daily totals
- `GET /nutrition/weekly` - 7-day breakdown with Pandas

### Health
- `GET /health` - Health check
- `GET /` - Homepage (serves index.html)

## Database Schema

### meals table
```sql
id: serial (PK)
name: varchar(255)
calories: int
protein: float
carbs: float
fats: float
meal_type: varchar(50) -- breakfast, lunch, dinner, snack
health_tip: text
created_at: timestamp (default: now)
```

### weekly_goals table
```sql
id: serial (PK)
day_of_week: varchar(10)
daily_calories: int
daily_protein: float
daily_carbs: float
daily_fats: float
created_at: timestamp (default: now)
```

## How It Works

1. **User describes a meal**: "2 chapati with dal and rice"
2. **AI analyzes**: OpenRouter calls GPT-4o-mini to extract nutrition
3. **Save to database**: Nutrition data stored in PostgreSQL
4. **Frontend updates**: Real-time UI refresh with new meal data
5. **Analytics**: Pandas groups by date for weekly breakdown

## Next Phase: Deployment

- Deploy backend to Vercel
- Set up environment variables on Vercel
- Add live URL to resume
- GitHub Actions CI/CD (optional)

## Project Status

🟢 Phase 1: Complete (Backend setup)
🟢 Phase 2: Complete (AI integration)
🟢 Phase 3: Complete (Frontend & analytics)
🟡 Phase 4: In Progress (Vercel deployment)

## Author
Mohammad Mazeed

## License
MIT