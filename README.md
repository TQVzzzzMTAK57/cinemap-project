# 🎬 Cinema Map Project - Quick Reference

## 🚀 Start the Application

### Option 1: Use the Quick Start Script (Recommended)
```powershell
.\start.ps1
```

### Option 2: Manual Start

**Terminal 1 - Backend:**
```powershell
cd backend
python manage.py runserver
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
npm run dev
```

## 🌐 Access URLs

| Service | URL | Status |
|---------|-----|--------|
| Frontend | http://localhost:5173 | ✅ Running |
| Backend API | http://localhost:8000/api/cinemas/ | ✅ Running |
| Django Admin | http://localhost:8000/admin/ | ✅ Available |

## 📊 System Status

```
┌─────────────────────────────────────────┐
│  CINEMA MAP PROJECT - SYSTEM STATUS     │
├─────────────────────────────────────────┤
│  Backend (Django)         ✅ RUNNING    │
│  Frontend (Vue + Vite)    ✅ RUNNING    │
│  Database (SQLite)        ✅ READY      │
│  API Endpoint             ✅ WORKING    │
│  Cinema Data              ✅ 31 loaded  │
└─────────────────────────────────────────┘
```

## 🐛 Bugs Fixed

1. ✅ **Duplicate Meta class** in CinemaSerializer
2. ✅ **Redundant source parameter** causing assertion error
3. ✅ **Missing DEFAULT_AUTO_FIELD** setting
4. ✅ **Database migrations** applied
5. ✅ **Cinema data** seeded (31 cinemas)

## 🎯 Features Available

- ✅ Interactive map with OpenLayers
- ✅ 31 cinema locations in Hanoi
- ✅ Brand-specific colored markers
- ✅ Search and filter functionality
- ✅ Geolocation support
- ✅ Routing with OSRM
- ✅ Dark/Light theme toggle
- ✅ Responsive design
- ✅ Cinema details panel
- ✅ Distance calculation

## 📱 How to Use

1. **Open** http://localhost:5173 in your browser
2. **View** cinemas on the interactive map
3. **Click** markers to see cinema details
4. **Search** for specific cinemas
5. **Filter** by brand or district
6. **Enable location** to find nearest cinemas
7. **Get directions** to any cinema

## 🔧 Maintenance Commands

### Backend
```powershell
# Run migrations
python manage.py migrate

# Create superuser for admin
python manage.py createsuperuser

# Seed cinema data
python manage.py seed_cinemas

# Run tests
python manage.py test
```

### Frontend
```powershell
# Install dependencies
npm install

# Run dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## 📁 Important Files

| File | Purpose |
|------|---------|
| `backend/cinemas/models.py` | Cinema data model |
| `backend/cinemas/serializers.py` | API serializer (FIXED) |
| `backend/cinemas/views.py` | API views |
| `backend/config/settings.py` | Django settings (UPDATED) |
| `frontend/src/App.vue` | Main Vue component |
| `frontend/src/composables/useCinemaData.js` | Data fetching logic |
| `frontend/src/composables/useMapLogic.js` | Map functionality |

## 🆘 Need Help?

- See `TROUBLESHOOTING.md` for common issues
- See `SETUP_COMPLETE.md` for detailed documentation
- Check browser console (F12) for frontend errors
- Check terminal output for backend errors

## 📞 Quick Diagnostics

```powershell
# Test backend API
Invoke-WebRequest -Uri http://localhost:8000/api/cinemas/ -UseBasicParsing

# Check if backend is running
Get-NetTCPConnection -LocalPort 8000

# Check if frontend is running
Get-NetTCPConnection -LocalPort 5173
```

## ⚡ Performance Tips

- Use Chrome/Edge for best performance
- Enable hardware acceleration in browser
- Clear browser cache if map doesn't load
- Use dark mode for better battery life

## 🎨 Tech Stack

**Backend:**
- Django 6.0.1
- Django REST Framework
- SQLite

**Frontend:**
- Vue.js 3
- Vite 7.3.1
- OpenLayers
- Tailwind CSS

**External APIs:**
- OSRM (routing)
- CartoDB (map tiles)

---

**Last Updated:** 2026-01-28 11:19  
**Status:** ✅ All systems operational  
**Cinemas:** 31 locations loaded  
**Ready to use!** 🚀


🔧 To Restart Later:
Use the quick start script:

# 1powershell
.\start.ps1
Or manually:

# 2powershell
# Terminal 1 - Backend
cd backend
python manage.py runserver
# Terminal 2 - Frontend
cd frontend
npm run dev

# end process
powershell .\stop.ps1  