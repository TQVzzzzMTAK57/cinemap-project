const express = require('express');
const router = express.Router();
const pool = require('../db');

// GET /api/cinemas - Lấy tất cả rạp chiếu phim
router.get('/', async (req, res) => {
    try {
        const { rows } = await pool.query(
            `SELECT id, name, brand, brand_color AS "brandColor", rating,
                    ARRAY[longitude, latitude] AS coords,
                    address, image
             FROM cinemas
             ORDER BY id`
        );
        res.json(rows);
    } catch (err) {
        console.error('[cinemas] GET / error:', err.message);
        res.status(500).json({ message: 'Internal Server Error' });
    }
});

// GET /api/cinemas/:id - Lấy thông tin một rạp theo ID
router.get('/:id', async (req, res) => {
    try {
        const id = parseInt(req.params.id);
        if (isNaN(id)) return res.status(400).json({ message: 'Invalid ID' });

        const { rows } = await pool.query(
            `SELECT id, name, brand, brand_color AS "brandColor", rating,
                    ARRAY[longitude, latitude] AS coords,
                    address, image
             FROM cinemas
             WHERE id = $1`,
            [id]
        );

        if (rows.length === 0) {
            return res.status(404).json({ message: 'Cinema not found' });
        }
        res.json(rows[0]);
    } catch (err) {
        console.error('[cinemas] GET /:id error:', err.message);
        res.status(500).json({ message: 'Server Error' });
    }
});

// POST /api/cinemas - Thêm rạp mới
router.post('/', async (req, res) => {
    try {
        const { name, brand, brandColor, rating, coords, address, image } = req.body;
        const { rows } = await pool.query(
            `INSERT INTO cinemas (name, brand, brand_color, rating, longitude, latitude, address, image)
             VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
             RETURNING id, name, brand, brand_color AS "brandColor", rating,
                       ARRAY[longitude, latitude] AS coords, address, image`,
            [name, brand, brandColor, rating, coords[0], coords[1], address, image]
        );
        res.status(201).json(rows[0]);
    } catch (err) {
        console.error('[cinemas] POST / error:', err.message);
        res.status(500).json({ message: 'Server Error' });
    }
});

// PUT /api/cinemas/:id - Cập nhật thông tin rạp
router.put('/:id', async (req, res) => {
    try {
        const id = parseInt(req.params.id);
        const { name, brand, brandColor, rating, coords, address, image } = req.body;
        const { rows } = await pool.query(
            `UPDATE cinemas SET name=$1, brand=$2, brand_color=$3, rating=$4,
                               longitude=$5, latitude=$6, address=$7, image=$8
             WHERE id = $9
             RETURNING id, name, brand, brand_color AS "brandColor", rating,
                       ARRAY[longitude, latitude] AS coords, address, image`,
            [name, brand, brandColor, rating, coords[0], coords[1], address, image, id]
        );
        if (rows.length === 0) return res.status(404).json({ message: 'Cinema not found' });
        res.json(rows[0]);
    } catch (err) {
        console.error('[cinemas] PUT /:id error:', err.message);
        res.status(500).json({ message: 'Server Error' });
    }
});

// DELETE /api/cinemas/:id - Xóa rạp
router.delete('/:id', async (req, res) => {
    try {
        const id = parseInt(req.params.id);
        const { rowCount } = await pool.query('DELETE FROM cinemas WHERE id = $1', [id]);
        if (rowCount === 0) return res.status(404).json({ message: 'Cinema not found' });
        res.json({ message: 'Cinema deleted successfully' });
    } catch (err) {
        console.error('[cinemas] DELETE /:id error:', err.message);
        res.status(500).json({ message: 'Server Error' });
    }
});

module.exports = router;
