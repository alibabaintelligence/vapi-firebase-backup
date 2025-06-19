# ---- Stage 1: Build ----
# Use an official Node.js LTS (Long Term Support) version on a lean OS (Alpine).
FROM node:18-alpine AS builder

# Set the working directory in the container.
WORKDIR /app

# Copy package.json and package-lock.json first to leverage Docker's layer caching.
# If these files haven't changed, Docker will use the cached layer for the next step.
COPY package*.json ./

# Use 'npm ci' for clean, reproducible installs from package-lock.json. It's faster
# and safer for production/CI environments than 'npm install'.
RUN npm ci

# Copy the rest of your application's source code.
COPY . .

# ---- Stage 2: Production ----
# Start from a fresh, lean Node.js image for the final production container.
FROM node:18-alpine

# Set the working directory.
WORKDIR /app

# Copy the installed dependencies from the 'builder' stage.
COPY --from=builder /app/node_modules ./node_modules

# Copy the application code from the 'builder' stage.
# We only need the files required to run the app.
COPY --from=builder /app/server.js ./server.js
COPY --from=builder /app/package.json ./package.json

# Expose the port the app will run on. Fly.io will use this internally.
# Your code uses `process.env.PORT || 8080`, so we expose 8080 as the default.
EXPOSE 8080

# The command that will be run to start your application.
CMD ["node", "server.js"]