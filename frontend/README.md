# RAG Chatbot Frontend

A beautiful, modern chatbot UI built with Next.js 16 and React 19, featuring real-time streaming responses.

## Features

- 🎨 **Beautiful UI** - Modern design with Tailwind CSS
- ⚡ **Real-time Streaming** - Messages appear as they're generated
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile
- 🔌 **Configurable Backend** - Easy to switch between different API endpoints
- 🚀 **Production Ready** - Optimized builds with Next.js

## Quick Start

### Development

```bash
# Install dependencies
pnpm install

# Start development server
pnpm dev
```

Open http://localhost:3000

### Production Build

```bash
# Build the application
pnpm build

# Start production server
pnpm start
```

## Configuration

### Backend API URL

Set the backend API URL using environment variable `NEXT_PUBLIC_API_URL`:

**Development** (`.env.local`):
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Production**:
```
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

## Docker

### Build Docker Image

```bash
docker build -t rag-chatbot-frontend .
```

### Run Container

```bash
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=https://api.yourdomain.com \
  rag-chatbot-frontend
```

### Using Docker Compose

From the root directory:

```bash
docker-compose up
```

## Deployment

See [FRONTEND_DEPLOYMENT.md](../FRONTEND_DEPLOYMENT.md) for detailed deployment instructions.

## Project Structure

```
frontend/
├── app/
│   ├── page.tsx          # Main chat component
│   ├── layout.tsx        # Root layout
│   └── globals.css       # Global styles
├── public/               # Static assets
├── package.json          # Dependencies
├── Dockerfile            # Docker configuration
└── .env.local            # Environment variables
```

## API Integration

**Endpoint**: `POST /api/chat`

**Request**:
```json
{
  "message": "User message"
}
```

**Response** (Streaming NDJSON):
```
{"type": "text", "content": "Response chunk 1 "}
{"type": "text", "content": "Response chunk 2 "}
{"type": "end"}
```

## Scripts

```bash
pnpm dev          # Start dev server
pnpm build        # Build for production
pnpm start        # Start production server
pnpm lint         # Run ESLint
```

## Troubleshooting

### Backend connection fails
- Check `NEXT_PUBLIC_API_URL` is set correctly
- Ensure backend server is running
- Check browser console for CORS errors

### Build fails
```bash
rm -rf .next node_modules
pnpm install
pnpm build
```

## License

MIT
