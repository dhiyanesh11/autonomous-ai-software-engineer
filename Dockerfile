FROM python:3.11-slim

# Prevent Python from writing .pyc files and buffer stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the primary app directory
WORKDIR /app

# Install system utilities needed for package compilation (e.g. chromadb compilation if needed)
# and curl for container health check commands.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy backend application source code
COPY backend/ /app/backend/

# Switch context to backend root to launch FastAPI
WORKDIR /app/backend

# Ensure default workspace dir exists in case volumes aren't mounted immediately
RUN mkdir -p workspace

# Expose FastAPI port
EXPOSE 8000

# Start server using Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
