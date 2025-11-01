#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/frontend" || exit 1

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    npm install
fi

# Run the frontend
echo "🚀 Starting frontend server on http://localhost:5173"
npm run dev
