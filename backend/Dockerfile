FROM node:22-alpine
WORKDIR /app
COPY backend/package*.json ./backend/
RUN cd backend && npm install --omit=dev
COPY backend ./backend
COPY frontend ./frontend
WORKDIR /app/backend
EXPOSE 3000
CMD ["sh", "-c", "node seed_users.js && node server.js"]
