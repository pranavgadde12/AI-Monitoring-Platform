FROM node:20-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy application
COPY . .

# Expose port
EXPOSE 3000

# Start application in development mode (doesn't require pre-built .next)
CMD ["npm", "run", "dev"]
