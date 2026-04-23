import { Router, Request, Response } from 'express';
import { checkHealth } from '../db';
import logger from '../logger';

const router = Router();

/**
 * GET /health
 * Check API and database connectivity
 */
router.get('/', async (req: Request, res: Response) => {
  try {
    const dbHealthy = await checkHealth();

    if (!dbHealthy) {
      return res.status(503).json({
        status: 'unhealthy',
        timestamp: new Date().toISOString(),
        checks: {
          database: 'failed',
        },
      });
    }

    logger.debug('Health check passed');
    res.status(200).json({
      status: 'healthy',
      timestamp: new Date().toISOString(),
      checks: {
        database: 'ok',
      },
    });
  } catch (err) {
    logger.error('Health check error:', err);
    res.status(503).json({
      status: 'unhealthy',
      timestamp: new Date().toISOString(),
      checks: {
        database: 'error',
      },
    });
  }
});

export default router;
