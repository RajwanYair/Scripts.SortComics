# Comic Book Sorter Frontend

Modern React + TypeScript web interface for Comic Book Sorter v2.1.0.

## Features

- **React 18** with TypeScript
- **Vite** for fast development
- **TailwindCSS** for styling
- **React Query** for server state
- **React Router** for navigation
- **WebSocket** for real-time updates
- **Lucide Icons** for beautiful icons

## Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## Development

The frontend runs on port 3000 and proxies API requests to the backend on port 8000.

### Project Structure

```
frontend/
├── src/
│   ├── components/       # Reusable components
│   │   └── Layout.tsx   # Main layout with sidebar
│   ├── pages/           # Route pages
│   │   ├── Dashboard.tsx
│   │   ├── Scanner.tsx
│   │   ├── Grouper.tsx
│   │   ├── Converter.tsx
│   │   ├── Config.tsx
│   │   ├── Operations.tsx
│   │   └── NotFound.tsx
│   ├── services/        # API and WebSocket services
│   │   ├── api.ts
│   │   └── websocket.ts
│   ├── App.tsx         # Main app component
│   ├── main.tsx        # Entry point
│   └── index.css       # Global styles
├── index.html          # HTML template
├── vite.config.ts      # Vite configuration
├── tailwind.config.js  # Tailwind configuration
└── package.json
```

## Usage

### Starting Both Backend and Frontend

```bash
# Terminal 1: Start backend
cd backend
python main.py

# Terminal 2: Start frontend
cd frontend
npm run dev
```

Then open http://localhost:3000 in your browser.

## Features Implemented

- ✅ Dashboard with system status and statistics
- ✅ File scanner with recursive scanning
- ✅ Operations history with real-time updates
- ✅ Responsive sidebar navigation
- ✅ API client with error handling
- ✅ WebSocket service for live updates
- 🚧 File grouper (placeholder)
- 🚧 Format converter (placeholder)
- 🚧 Visual YAML editor (placeholder)

## Environment Variables

Create a `.env` file in the frontend directory:

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_WS_URL=localhost:8000/ws
```

## Building for Production

```bash
npm run build
```

The build output will be in the `dist/` directory, which can be served by any static file server.

## Technology Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool
- **TailwindCSS** - Utility-first CSS
- **React Router** - Client-side routing
- **React Query** - Server state management
- **Axios** - HTTP client
- **Lucide React** - Icon library
