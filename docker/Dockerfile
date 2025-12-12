# Use slim Python image to reduce size
FROM python:3.11-slim

WORKDIR /app

# Copy requirements first to install dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY . .

# Expose the port the server listens on
EXPOSE 8000

# Set default environment variable for prompts file
ENV PROMPTS_PATH=prompts/prompts.yaml

# Run the application when the container starts
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]