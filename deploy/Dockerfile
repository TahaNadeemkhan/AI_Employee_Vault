# Bronze Tier - CLI-Agent Runtime
# Single "Mega-Container" with Node.js, Python, and Agent CLIs

FROM node:20-slim

# Install Python 3.11 and system dependencies
RUN apt-get update && apt-get install -y \
    python3.11 \
    python3-pip \
    python3.11-venv \
    curl \
    git \
    bash \
    && rm -rf /var/lib/apt/lists/*

# Set Python 3.11 as default
RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1

# Install Node.js global packages
RUN npm install -g \
    pm2 \
    @anthropic/claude-code

# Note: Gemini CLI installation
# As of Jan 2026, official Gemini CLI may be:
# - @google-ai/gemini-cli (if available)
# - Or we use Python SDK wrapper (scripts/gemini_wrapper.py)
# For now, we'll use the Python wrapper approach

# Create app directory
WORKDIR /app

# Copy Python requirements
COPY pyproject.toml ./
COPY uv.lock ./

# Install Python dependencies using uv
RUN pip3 install uv && \
    uv sync --frozen

# Copy application code
COPY . /app

# Create vault directories
RUN mkdir -p /app/vault/{Inbox,Needs_Action,Plans,Pending_Approval,Approved,Done,Errors,Logs}

# Copy entrypoint script
COPY scripts/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Expose ports (if needed for future HTTP health checks)
# For Bronze tier, we don't need HTTP servers
# EXPOSE 8080

# Set environment variables
ENV NODE_ENV=production
ENV PYTHONUNBUFFERED=1
ENV VAULT_PATH=/app/vault
ENV LLM_PROVIDER=claude

# Start PM2 in runtime mode (keeps container alive)
ENTRYPOINT ["/entrypoint.sh"]
CMD ["pm2-runtime", "config/ecosystem.config.js"]
