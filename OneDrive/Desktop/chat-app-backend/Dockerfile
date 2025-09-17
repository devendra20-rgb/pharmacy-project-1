# API Dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --production
COPY . .
# 👇 service account JSON ko bhi copy karna hoga
COPY campaign-management-94481-firebase-adminsdk-fbsvc-f49082d4cb.json .
EXPOSE 5000
CMD ["node", "server.js"]