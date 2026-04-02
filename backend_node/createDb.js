/**
 * Script tạo database "cinemap" nếu chưa tồn tại.
 * Kết nối vào database mặc định "postgres" để thực hiện lệnh CREATE DATABASE.
 */
require('dotenv').config();
const { Client } = require('pg');

async function createDatabase() {
    const client = new Client({
        host: process.env.DB_HOST || 'localhost',
        port: parseInt(process.env.DB_PORT) || 5432,
        database: 'postgres', // kết nối vào db mặc định
        user: process.env.DB_USER || 'postgres',
        password: process.env.DB_PASSWORD || '1234',
    });

    try {
        await client.connect();
        console.log('[CREATE-DB] Connected to PostgreSQL server.');

        const res = await client.query(
            `SELECT 1 FROM pg_database WHERE datname = $1`,
            [process.env.DB_NAME || 'cinemap']
        );

        if (res.rowCount === 0) {
            await client.query(`CREATE DATABASE ${process.env.DB_NAME || 'cinemap'}`);
            console.log(`[CREATE-DB] Database "${process.env.DB_NAME || 'cinemap'}" created successfully!`);
        } else {
            console.log(`[CREATE-DB] Database "${process.env.DB_NAME || 'cinemap'}" already exists.`);
        }
    } catch (err) {
        console.error('[CREATE-DB] Error:', err.message);
        process.exit(1);
    } finally {
        await client.end();
    }
}

createDatabase();
