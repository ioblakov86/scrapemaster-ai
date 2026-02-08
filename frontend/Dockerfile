# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Install git which is needed for some Python packages
RUN apt-get update && apt-get install -y --no-install-recommends git build-essential libssl-dev libffi-dev && rm -rf /var/lib/apt/lists/*

# Copy the requirements file into the container
COPY requirements.txt .

# Install any dependencies specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY . .

# Create a default session file if it doesn't exist (to prevent errors)
RUN touch session_name.session || true

# Make port 8000 available to the world outside this container
EXPOSE 8000

# Define default command
ENTRYPOINT ["python"]
CMD ["bot/bot.py"]