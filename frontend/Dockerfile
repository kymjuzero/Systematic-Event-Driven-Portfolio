# ---------- deps ----------
FROM node:20-alpine AS deps
WORKDIR /app

# Copy only manifests to maximize cache hits
COPY package.json package-lock.json* ./

# Use npm ci if a lockfile exists; otherwise fall back to npm install
# Cache npm dir between builds for speed
RUN --mount=type=cache,target=/root/.npm \
    if [ -f package-lock.json ]; then \
      npm ci --no-audit --no-fund; \
    else \
      npm install --no-audit --no-fund; \
    fi

# ---------- build ----------
FROM node:20-alpine AS build
WORKDIR /app

# Bring in deps first (cached)
COPY --from=deps /app/node_modules ./node_modules
# Then the rest of the source
COPY . .

# Build your production assets (adjust if not Vite)
RUN npm run build

# ---------- runtime ----------
FROM nginx:1.27-alpine
# Copy built frontend to Nginx
COPY --from=build /app/dist /usr/share/nginx/html

# Optional: long-cache static, short-cache HTML (helps favicon/asset busting)
# Uncomment if you want cache headers baked in.
# RUN printf 'location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff2?)$ { expires 7d; add_header Cache-Control "public, max-age=604800"; }\n\
# location ~* \.(html)$ { expires -1; add_header Cache-Control "no-cache"; }\n' \
# >> /etc/nginx/conf.d/default.conf
