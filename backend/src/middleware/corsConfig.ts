import { CorsOptions } from 'cors';
import { config } from '../config';
import logger from '../logger';

export const corsOptions: CorsOptions = {
  origin: config.frontendUrl,
  credentials: true,
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS', 'PATCH'],
  allowedHeaders: ['Content-Type', 'Authorization'],
  maxAge: 86400, // 24 hours
};

export const corsErrorHandler = (err: any, req: any, res: any, next: any) => {
  if (err.message.includes('CORS')) {
    logger.warn(`CORS error: ${err.message} for origin: ${req.headers.origin}`);
  }
  next(err);
};
