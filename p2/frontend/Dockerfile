FROM node:22-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build
EXPOSE 5173
# Podman may mount an empty anonymous volume over the image dependencies.
CMD ["sh", "-c", "if [ ! -x node_modules/.bin/tailwindcss ]; then npm ci --no-audit --no-fund || exit 1; fi; exec npm run dev"]
