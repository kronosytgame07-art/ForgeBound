FROM node:22-alpine
WORKDIR /app
COPY package.json ./
COPY src ./src
ENV NODE_ENV=production
ENV PORT=8787
ENV DB_PATH=/data/forgebound.sqlite
VOLUME ["/data"]
EXPOSE 8787
CMD ["node", "src/server.js"]
