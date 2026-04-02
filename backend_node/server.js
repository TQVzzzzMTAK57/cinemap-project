require('dotenv').config();
const express = require('express');
const cors = require('cors');
const app = express();
const port = process.env.PORT || 3000;

const initDatabase = require('./initDb');

// Middleware
app.use(cors());
app.use(express.json());

// Routes
const cinemaRoutes = require('./routes/cinemas');
app.use('/api/cinemas', cinemaRoutes);

// Base route
app.get('/', (req, res) => {
    res.send('Cinemap Backend is running! (PostgreSQL)');
});

// Khởi động server sau khi DB sẵn sàng
initDatabase()
    .then(() => {
        app.listen(port, () => {
            console.log(`[SERVER] Backend running at http://localhost:${port}`);
        });
    })
    .catch((err) => {
        console.error('[SERVER] Failed to initialize database:', err.message);
        process.exit(1);
    });
