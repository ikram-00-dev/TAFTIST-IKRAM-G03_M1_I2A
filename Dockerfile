# ==========================================
# DOCKERFILE FOR FLASK APPLICATION
# ==========================================

# 1. Start with a lightweight Python image
FROM python:3.10-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Copy requirements.txt first (for caching)
COPY requirements.txt .

# 4. Install the Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the rest of the application files
# (app.py, .env, templates folder, etc.)
COPY . .

# 6. Expose port 5000 so the outside world can reach the app
EXPOSE 5000

# 7. Start the app using Gunicorn (production server)
# The format is: gunicorn -b 0.0.0.0:5000 app:app
# "app:app" means the file app.py, and the variable "app" inside it
CMD ["gunicorn", "-b", "0.0.0.0:5000", "app:app"]