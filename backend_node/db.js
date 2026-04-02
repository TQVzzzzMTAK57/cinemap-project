require('dotenv').config();
const { Pool } = require('pg');

const pool = new Pool({
    host: process.env.DB_HOST || 'localhost',
    port: parseInt(process.env.DB_PORT) || 5432,
    database: process.env.DB_NAME || 'cinemap',
    user: process.env.DB_USER || 'postgres',
    password: process.env.DB_PASSWORD || '1234',
});

pool.on('connect', () => {
    console.log('[DB] Connected to PostgreSQL - cinemap database');
});

pool.on('error', (err) => {
    console.error('[DB] Unexpected error on idle client', err);
});

module.exports = pool;
