# Stage 1: Build the React application
FROM node:18-alpine AS build

WORKDIR /workspace

# Install dependencies
COPY package.json ./
RUN npm install

# Copy application files
COPY index.html ./
COPY vite.config.js ./
COPY tailwind.config.js ./
COPY postcss.config.js ./
COPY src /workspace/src

# Build production bundle
RUN npm run build

# Stage 2: Serve using Nginx
FROM nginx:1.25-alpine

# Copy built assets
COPY --from=build /workspace/dist /usr/share/nginx/html

# Expose HTTP port
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
