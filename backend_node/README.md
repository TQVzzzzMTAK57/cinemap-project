# Backend for Cinemap Project

This is a simple Node.js + Express backend serving cinema data.

## Structure
- `server.js`: Main entry point.
- `routes/cinemas.js`: Routes for cinema API.
- `data/cinemas.json`: JSON data storage (simulating a database).

## Setup
1. Open this directory in terminal.
2. Run `npm install` (already done).

## Running
Run the development server:
```bash
npm run dev
```
Server runs on http://localhost:3000

## API Endpoints
- `GET /api/cinemas`: Get all cinemas.
- `GET /api/cinemas/:id`: Get a cinema by ID.

## Database Note
Currently using a JSON file (`data/cinemas.json`) for simplicity and portability.
To upgrade to PostgreSQL/PostGIS:
1. Install PostgreSQL.
2. Install `pg` and `sequelize` (or `typeorm`).
3. Update `routes/cinemas.js` to query the database instead of reading the JSON file.
