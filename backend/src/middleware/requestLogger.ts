import { Request, Response, NextFunction } from 'express';
import morgan from 'morgan';
import logger from '../logger';

// Custom morgan format
const morganFormat = ':remote-addr - :remote-user [:date[clf]] ":method :url HTTP/:http-version" :status :res[content-length] ":referrer" ":user-agent" - :response-time ms';

export const requestLogger = morgan(morganFormat, {
  stream: {
    write: (message: string) => {
      logger.info(message.trim());
    },
  },
});

export const errorLogger = (
  err: any,
  _req: Request,
  _res: Response,
  next: NextFunction
): void => {
  logger.error('Request error:', err);
  next(err);
};
