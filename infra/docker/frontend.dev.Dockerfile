FROM node:20-slim

WORKDIR /app

COPY frontend/package*.json ./

RUN npm install

EXPOSE 5173