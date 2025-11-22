# PulseAI Chatbot - Multi-stage Dockerfile (Node.js + Python)
FROM node:20-bullseye

# Install Python and system dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install Node.js dependencies
RUN npm install

# Install Python dependencies
COPY requirements.txt ./
RUN pip3 install --no-cache-dir -r requirements.txt || echo "No requirements.txt found"

# Copy application files
COPY . .

# Expose port
EXPOSE 5000

# Default command (can be overridden in docker-compose.yml)
CMD ["npm", "run", "dev"]
