# Build stage
FROM node:20-slim as build

WORKDIR /app

COPY frontend/package*.json ./
RUN npm ci --quiet

COPY frontend/ .
RUN npm run build

# Production stage
FROM nginx:alpine-slim

COPY infra/nginx/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
