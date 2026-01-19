/**
 * PM2 Ecosystem Configuration - Bronze Tier (CLI-Agent Architecture)
 * Personal AI Employee Process Management
 *
 * Architecture: Single container with PM2 managing:
 * - Python Watchers (Perception/Sensors)
 * - Ralph Loop (Agent Orchestrator)
 *
 * Usage:
 *   Start all processes: pm2 start config/ecosystem.config.js
 *   Stop all: pm2 stop config/ecosystem.config.js
 *   Restart all: pm2 restart config/ecosystem.config.js
 *   Monitor: pm2 monit
 *   Logs: pm2 logs
 */

module.exports = {
  apps: [
    {
      name: 'gmail-watcher',
      script: 'services/watchers/gmail_watcher.py',
      interpreter: 'python3',
      cwd: '/app',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '300M',
      env: {
        NODE_ENV: 'production',
        LOG_LEVEL: 'INFO',
        VAULT_PATH: '/app/vault',
        GMAIL_CHECK_INTERVAL: '120',  // 2 minutes
        GMAIL_CREDENTIALS_PATH: 'credentials.json',
        GMAIL_TOKEN_PATH: 'token.pickle'
      },
      error_file: '/app/vault/Logs/pm2-gmail-watcher-error.log',
      out_file: '/app/vault/Logs/pm2-gmail-watcher-out.log',
      log_file: '/app/vault/Logs/pm2-gmail-watcher-combined.log',
      time: true,
      merge_logs: true
    },
    // Placeholder for future watchers
    // {
    //   name: 'whatsapp-watcher',
    //   script: 'services/watchers/whatsapp_watcher.py',
    //   interpreter: 'python3',
    //   // ... similar config
    // },

    // Note: Ralph Loop is NOT managed by PM2 in Bronze tier
    // It's triggered by file system events or manually
    // For Gold/Platinum tiers, we'll add:
    // {
    //   name: 'ralph-loop',
    //   script: 'scripts/ralph-loop.sh',
    //   args: 'Monitor vault/Needs_Action',
    //   // ...
    // }
  ],

  // PM2 Deploy configuration (for production deployment)
  deploy: {
    production: {
      user: 'deploy',
      host: 'your-server.com',
      ref: 'origin/main',
      repo: 'git@github.com:your-repo.git',
      path: '/opt/ai-employee',
      'post-deploy': 'npm install && pm2 reload config/ecosystem.config.js'
    }
  }
};
