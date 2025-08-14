# Integration Service Frontend

A modern React dashboard for the multi-channel e-commerce integration service.

## Features

- **Dashboard Overview**: Real-time statistics and quick actions
- **Product Management**: View and manage products with variants
- **Integration Flows**: Monitor sync operations and flows
- **Data Mappings**: Configure transformation rules
- **Analytics**: Performance metrics and insights
- **Logs**: Integration activity and error tracking

## Tech Stack

- **React 18** with TypeScript
- **Tailwind CSS** for styling
- **Lucide React** for icons
- **Axios** for API communication
- **React Router** for navigation

## Getting Started

### Prerequisites

- Node.js 14+ (recommended)
- The Django backend running on `localhost:8001`

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start the development server:
   ```bash
   npm start
   ```

3. Open [http://localhost:3000](http://localhost:3000) in your browser

### Available Scripts

- `npm start` - Start development server
- `npm build` - Build for production
- `npm test` - Run tests
- `npm eject` - Eject from Create React App

## API Integration

The frontend connects to the Django backend API at `http://localhost:8001`. Make sure the backend is running before using the frontend.

### Available Endpoints

- `/test-products/` - Product data (no auth required)
- `/api/flows/` - Integration flows
- `/api/mappings/` - Data mapping rules
- `/api/logs/` - Integration logs

## Project Structure

```
src/
├── components/     # Reusable UI components
├── services/       # API service functions
├── types/          # TypeScript type definitions
├── App.tsx         # Main application component
└── index.tsx       # Application entry point
```

## Development

The frontend is configured with:
- **Proxy**: Automatically forwards API calls to the Django backend
- **Hot Reload**: Changes reflect immediately in the browser
- **TypeScript**: Type safety and better development experience
- **Tailwind CSS**: Utility-first CSS framework

## Deployment

To build for production:

```bash
npm run build
```

This creates a `build` folder with optimized static files that can be served by any web server.
