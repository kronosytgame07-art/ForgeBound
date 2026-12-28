import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const jwtSecret = process.env.JWT_SECRET || 'forgebound-era-of-ashes-dev-secret-change-in-prod';
if (process.env.NODE_ENV === 'production' && !process.env.JWT_SECRET) {
  throw new Error('JWT_SECRET is required in production. Set a unique secret before starting FORGEBOUND.');
}

export const CONFIG = {
  port: Number(process.env.PORT || 8787),
  host: process.env.HOST || '0.0.0.0',
  jwtSecret,
  tokenTtlSeconds: Number(process.env.TOKEN_TTL_SECONDS || 60 * 60 * 24 * 30),
  dbPath: process.env.DB_PATH || path.join(__dirname, '..', 'data', 'forgebound.sqlite'),
  maxOfflineSeconds: 12 * 3600,
};
