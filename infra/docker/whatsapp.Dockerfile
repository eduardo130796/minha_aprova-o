# =========================
# Build stage
# =========================
FROM node:20-slim AS builder

WORKDIR /app

# Copia apenas dependências primeiro (cache eficiente)
COPY whatsapp/package.json whatsapp/package-lock.json ./

# Instala todas dependências (incluindo devDependencies)
RUN npm ci

# Copia restante do projeto
COPY whatsapp/ .

# Build TypeScript
RUN npm run build

# =========================
# Runtime stage
# =========================
FROM node:20-slim

WORKDIR /app

ENV NODE_ENV=production

# Evita downloads desnecessários do Chromium
ENV PUPPETEER_SKIP_CHROMIUM_DOWNLOAD=true

# Copia apenas arquivos de dependência
COPY whatsapp/package.json whatsapp/package-lock.json ./

# Instala somente dependências de produção
RUN npm ci --omit=dev && npm cache clean --force

# Copia build final
COPY --from=builder /app/dist ./dist

EXPOSE 3001

CMD ["node", "dist/index.js"]