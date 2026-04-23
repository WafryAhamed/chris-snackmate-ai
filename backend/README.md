# SnackMate Backend - Node.js + TypeScript

This is the Node.js + TypeScript backend for SnackMate AI, featuring:

## Features
- **Express.js** - Web framework
- **TypeScript** - Type-safe development
- **PostgreSQL 16 + pgvector** - Database with vector embeddings support
- **Winston Logger** - Structured logging
- **Helmet** - Security headers
- **CORS** - Cross-origin resource sharing
- **Morgan** - Request logging
- **PG Connection Pool** - Efficient database connections

## Project Structure
```
src/
├── index.ts              # Application entry point
├── config.ts             # Configuration management
├── logger.ts             # Winston logger setup
├── db.ts                 # Database connection pool
├── types/
│   └── index.ts          # TypeScript interfaces
├── middleware/
│   ├── corsConfig.ts     # CORS configuration
│   ├── errorHandler.ts   # Global error handler
│   └── requestLogger.ts  # Request logging
├── routes/
│   └── health.ts         # Health check endpoint
├── controllers/          # Request handlers (add your endpoints here)
└── services/             # Business logic layer
```

## Quick Start

### Prerequisites
- Node.js 18+ and npm
- PostgreSQL 16 running (via Docker Compose)

### Setup
```bash
# Install dependencies
npm install

# Create environment file
cp ../.env.example ../.env

# Start Docker Compose (from project root)
docker-compose up -d

# Start development server
npm run dev
```

### Available Scripts
- `npm run dev` - Start development server with hot reload
- `npm run build` - Compile TypeScript to JavaScript
- `npm start` - Start production server
- `npm run type-check` - Check TypeScript types without emitting

## API Endpoints

### Health Check
- `GET /health` - Returns API and database health status

## Environment Variables
See `../.env.example` for required configuration.

## Database

The database is automatically initialized with the schema from `database/schema.sql` when Docker Compose starts. Tables include:
- `products` - Product catalog
- `product_embeddings` - Vector embeddings for semantic search
- `sessions` - User sessions
- `conversations` - Chat conversation history
- `orders` - Order management

## Adding New Endpoints

### 1. Create a Service
```typescript
// src/services/productService.ts
import { query } from '../db';
import { Product } from '../types';

export async function getProducts(): Promise<Product[]> {
  const result = await query<Product>('SELECT * FROM products WHERE available = true');
  return result.rows;
}
```

### 2. Create a Controller
```typescript
// src/controllers/productController.ts
import { Request, Response } from 'express';
import * as productService from '../services/productService';

export async function getProducts(req: Request, res: Response) {
  try {
    const products = await productService.getProducts();
    res.json(products);
  } catch (err) {
    res.status(500).json({ error: 'Failed to fetch products' });
  }
}
```

### 3. Create a Route
```typescript
// src/routes/products.ts
import { Router } from 'express';
import * as controller from '../controllers/productController';

const router = Router();

router.get('/', controller.getProducts);

export default router;
```

### 4. Register the Route
In `src/index.ts`:
```typescript
import productRoutes from './routes/products';

app.use('/api/products', productRoutes);
```

## Logging

Winston logger is configured in `src/logger.ts`:
- Console output with colors (development)
- File output in production (error.log, combined.log)
- Configurable log levels via `LOG_LEVEL` env var

Usage:
```typescript
import logger from './logger';

logger.info('Information message');
logger.error('Error message', error);
logger.debug('Debug message');
logger.warn('Warning message');
```

## Error Handling

Global error handler in `src/middleware/errorHandler.ts` catches and formats all errors:
```json
{
  "error": {
    "message": "Error description",
    "status": 500
  }
}
```

## Security

Helmet.js provides security headers protection. Custom CORS configuration allows requests from the frontend URL specified in `.env`.

## Development Tips

1. **Hot Reload**: Nodemon automatically restarts on file changes
2. **Database Debugging**: Check logs with `docker-compose logs postgres`
3. **Connection Issues**: Ensure postgres container is running: `docker-compose ps`
4. **Type Safety**: Run `npm run type-check` before commits
