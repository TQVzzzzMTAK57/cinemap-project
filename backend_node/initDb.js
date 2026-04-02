require('dotenv').config();
const pool = require('./db');

async function initDatabase() {
    const client = await pool.connect();
    try {
        console.log('[INIT] Initializing database schema...');

        // Tạo bảng cinemas
        await client.query(`
            CREATE TABLE IF NOT EXISTS cinemas (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                brand VARCHAR(100),
                brand_color VARCHAR(100),
                rating NUMERIC(3,1),
                longitude NUMERIC(12,7),
                latitude NUMERIC(12,7),
                address TEXT,
                image TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            );
        `);
        console.log('[INIT] Table "cinemas" ready.');

        // Kiểm tra xem đã có dữ liệu chưa
        const { rows } = await client.query('SELECT COUNT(*) FROM cinemas');
        const count = parseInt(rows[0].count);

        if (count === 0) {
            console.log('[INIT] Seeding cinemas data...');
            const cinemas = require('./data/cinemas.json');

            for (const c of cinemas) {
                await client.query(
                    `INSERT INTO cinemas (name, brand, brand_color, rating, longitude, latitude, address, image)
                     VALUES ($1, $2, $3, $4, $5, $6, $7, $8)`,
                    [
                        c.name,
                        c.brand,
                        c.brandColor,
                        c.rating,
                        c.coords[0],
                        c.coords[1],
                        c.address,
                        c.image
                    ]
                );
            }
            console.log(`[INIT] Seeded ${cinemas.length} cinemas successfully.`);
        } else {
            console.log(`[INIT] Database already has ${count} cinemas. Skipping seed.`);
        }

    } catch (err) {
        console.error('[INIT] Error initializing database:', err.message);
        throw err;
    } finally {
        client.release();
    }
}

module.exports = initDatabase;
