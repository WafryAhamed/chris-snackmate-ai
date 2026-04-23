/**
 * Middleware directory
 * 
 * Middleware functions that process requests before they reach route handlers.
 * Middleware should:
 * - Be composable and chainable
 * - Handle cross-cutting concerns (auth, logging, validation)
 * - Call next() to pass control to the next middleware/handler
 */
