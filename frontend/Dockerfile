# Stage 1: Build React application
FROM node:24-alpine AS builder

WORKDIR /app

# Install dependencies
COPY package.json package-lock.json ./

RUN npm ci

# Copy frontend source code
COPY . .

# Generate optimized production build
RUN npm run build


# Stage 2: Serve application using Nginx
FROM nginx:alpine

# Copy production build from first stage
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy custom Nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

# Keep Nginx running inside the container
CMD ["nginx", "-g", "daemon off;"]