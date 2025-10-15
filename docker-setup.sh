#!/bin/bash

# AI Job Seeker Docker Setup Script
# This script helps you set up and run the AI Job Seeker with OpenWebUI in Docker

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔══════════════════════════════════════════════════════════╗"
echo "║   AI Job Seeker + OpenWebUI Docker Setup                ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed. Please install Docker Compose first.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Docker and Docker Compose are installed${NC}"

# Check if Ollama is running
echo ""
echo -e "${BLUE}Checking Ollama...${NC}"
if curl -s http://localhost:11434 > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Ollama is running on localhost:11434${NC}"
else
    echo -e "${YELLOW}⚠️  Ollama is not running. Cover letter generation will not work.${NC}"
    echo -e "${YELLOW}   Start Ollama if you want AI-powered cover letters.${NC}"
fi

# Check if .env file exists
echo ""
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found. Creating from template...${NC}"
    if [ -f .env.example ]; then
        cp .env.example .env
        echo -e "${GREEN}✅ Created .env file from template${NC}"
        echo -e "${YELLOW}📝 Please edit .env and add your API keys:${NC}"
        echo "   - JSEARCH_API_KEY (for job search)"
        echo "   - WEBUI_SECRET_KEY (for OpenWebUI security)"
        echo ""
        read -p "Press Enter after updating .env file..."
    else
        echo -e "${RED}❌ .env.example not found${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✅ .env file exists${NC}"
fi

# Display configuration
echo ""
echo -e "${BLUE}Configuration:${NC}"
echo "  - AI Job Seeker API: http://localhost:8000"
echo "  - OpenWebUI: http://localhost:3000"
echo "  - API Documentation: http://localhost:8000/docs"
echo ""

# Ask user what to do
echo -e "${BLUE}What would you like to do?${NC}"
echo "  1) Start services (first time setup)"
echo "  2) Start services (existing setup)"
echo "  3) Stop services"
echo "  4) Restart services"
echo "  5) View logs"
echo "  6) Rebuild containers"
echo "  7) Clean up (remove containers and volumes)"
echo "  8) Backup data"
echo "  9) Exit"
echo ""
read -p "Enter choice [1-9]: " choice

case $choice in
    1)
        echo ""
        echo -e "${BLUE}🚀 Starting services for the first time...${NC}"
        docker-compose -f docker-compose.unified.yml up -d --build
        echo ""
        echo -e "${GREEN}✅ Services started!${NC}"
        echo ""
        echo -e "${BLUE}📋 Next steps:${NC}"
        echo "  1. Open OpenWebUI: http://localhost:3000"
        echo "  2. Create an account (first user is admin)"
        echo "  3. Go to Workspace → Tools"
        echo "  4. Enable 'AI Job Seeker Assistant'"
        echo "  5. Start using the tool in chat!"
        echo ""
        echo -e "${BLUE}📖 To upload a resume:${NC}"
        echo "  curl -X POST http://localhost:8000/upload-resume/ \\"
        echo "    -F \"file=@/path/to/your/resume.pdf\""
        echo ""
        ;;
    2)
        echo ""
        echo -e "${BLUE}🚀 Starting services...${NC}"
        docker-compose -f docker-compose.unified.yml up -d
        echo ""
        echo -e "${GREEN}✅ Services started!${NC}"
        echo "  - OpenWebUI: http://localhost:3000"
        echo "  - API: http://localhost:8000"
        ;;
    3)
        echo ""
        echo -e "${BLUE}🛑 Stopping services...${NC}"
        docker-compose -f docker-compose.unified.yml down
        echo ""
        echo -e "${GREEN}✅ Services stopped${NC}"
        ;;
    4)
        echo ""
        echo -e "${BLUE}🔄 Restarting services...${NC}"
        docker-compose -f docker-compose.unified.yml restart
        echo ""
        echo -e "${GREEN}✅ Services restarted${NC}"
        ;;
    5)
        echo ""
        echo -e "${BLUE}📋 Viewing logs (Ctrl+C to exit)...${NC}"
        docker-compose -f docker-compose.unified.yml logs -f
        ;;
    6)
        echo ""
        echo -e "${BLUE}🔨 Rebuilding containers...${NC}"
        docker-compose -f docker-compose.unified.yml build --no-cache
        docker-compose -f docker-compose.unified.yml up -d
        echo ""
        echo -e "${GREEN}✅ Containers rebuilt and started${NC}"
        ;;
    7)
        echo ""
        echo -e "${RED}⚠️  WARNING: This will remove all data!${NC}"
        read -p "Are you sure? (yes/no): " confirm
        if [ "$confirm" = "yes" ]; then
            echo ""
            echo -e "${BLUE}🗑️  Cleaning up...${NC}"
            docker-compose -f docker-compose.unified.yml down -v
            echo ""
            echo -e "${GREEN}✅ Cleanup complete${NC}"
        else
            echo "Cancelled."
        fi
        ;;
    8)
        echo ""
        echo -e "${BLUE}💾 Backing up data...${NC}"
        BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
        mkdir -p "$BACKUP_DIR"
        
        # Backup uploads
        docker run --rm \
          -v ai-job-seeker_shared-uploads:/data \
          -v "$(pwd)/$BACKUP_DIR":/backup \
          alpine tar czf /backup/uploads.tar.gz -C /data . 2>/dev/null || true
        
        # Backup database
        docker run --rm \
          -v ai-job-seeker_shared-data:/data \
          -v "$(pwd)/$BACKUP_DIR":/backup \
          alpine tar czf /backup/database.tar.gz -C /data . 2>/dev/null || true
        
        echo ""
        echo -e "${GREEN}✅ Backup completed: $BACKUP_DIR${NC}"
        echo "  - uploads.tar.gz"
        echo "  - database.tar.gz"
        ;;
    9)
        echo "Goodbye!"
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac

# Show status
if [ "$choice" != "5" ]; then
    echo ""
    echo -e "${BLUE}📊 Service Status:${NC}"
    docker-compose -f docker-compose.unified.yml ps
fi
