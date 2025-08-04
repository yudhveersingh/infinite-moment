# ∞ Infinite Moment

A collaborative platform for writing, sharing, and editing infinite loops. Users can create loops, save them, and edit them later. All users can view all loops, creating a collaborative environment for loop enthusiasts.

## Features

- 🔐 **User Authentication** - Sign up and sign in with custom User IDs
- ✍️ **Loop Creation** - Write and save infinite loops
- 📝 **Loop Editing** - Edit your own loops anytime
- 👥 **Collaborative Viewing** - All users can view all loops
- 🎨 **Modern UI** - Beautiful, responsive design with gradient backgrounds
- 📱 **Mobile Friendly** - Works perfectly on all devices

## Tech Stack

- **Backend**: Python Flask
- **Database**: SQLite (can be upgraded to PostgreSQL for production)
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Authentication**: Flask-Login
- **Deployment**: Render.com

## Local Development

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd infinite-moment
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5000`

## Usage

### Getting Started

1. **Sign Up**: Create a new account with a custom User ID and password
2. **Sign In**: Use your credentials to access the platform
3. **Create Loops**: Click the "+" button to create a new loop
4. **Edit Loops**: Click on any loop to edit it (you can only edit your own)
5. **View All Loops**: Browse all loops created by all users

## Deployment

### Render.com (Recommended)

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Deploy on Render**
   - Go to [Render.com](https://render.com)
   - Create new Web Service
   - Connect your GitHub repository
   - Configure:
     - **Name**: `infinite-moment`
     - **Environment**: `Python`
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `gunicorn app:app`

## License

MIT License - feel free to use this code for your own projects.
# infinite-moment
