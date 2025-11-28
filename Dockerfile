FROM python:3.11-slim

# Disable Python bytecode & buffering for cleaner logs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Working directory
WORKDIR /app

# Install Flask
RUN pip install --no-cache-dir flask

# Copy application files
COPY app.py /app/
COPY flag.txt /app/
COPY templates/ /app/templates/

# Create a non-root user
RUN useradd -m -u 1000 ctfuser && chown -R ctfuser:ctfuser /app

# Switch to non-root user
USER ctfuser

# Expose Flask port
EXPOSE 5050

# Run the vulnerable server
CMD ["python3", "app.py"]
