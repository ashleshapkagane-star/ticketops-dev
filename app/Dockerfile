
# 1. Start with a lightweight Python image
FROM python:3.12-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Copy dependency list
COPY requirements.txt .

# 4. Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy application code
COPY main.py .

# 6. Create a non-root user
RUN useradd -m appuser

# 7. Run the application as that user
USER appuser

# 8. Document the application port
EXPOSE 8000

# 9. Start the FastAPI application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
