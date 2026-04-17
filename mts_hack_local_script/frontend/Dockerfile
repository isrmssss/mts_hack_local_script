FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
COPY postcss.config.js ./
COPY tailwind.config.js ./
COPY vite.config.ts ./
COPY index.html ./
COPY tsconfig.json ./
COPY tsconfig.node.json ./
COPY .env ./
COPY src ./src

RUN npm install

EXPOSE 3000

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]