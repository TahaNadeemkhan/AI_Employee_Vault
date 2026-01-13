/**
 * PM2 Ecosystem Configuration
 * Personal AI Employee Process Management
 *
 * Usage:
 *   Start all processes: pm2 start ecosystem.config.js
 *   Stop all: pm2 stop ecosystem.config.js
 *   Restart all: pm2 restart ecosystem.config.js
 *   Monitor: pm2 monit
 *   Logs: pm2 logs
 */

module.exports = {
  apps: [
    {
      name: 'orchestrator',
      script: 'orchestrator.py',
      interpreter: 'python3',
      cwd: '/mnt/d/piaic/AI_Employee_Vault',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '200M',
      env: {
        NODE_ENV: 'production',
        LOG_LEVEL: 'INFO'
      },
      error_file: './Logs/pm2-orchestrator-error.log',
      out_file: './Logs/pm2-orchestrator-out.log',
      log_file: './Logs/pm2-orchestrator-combined.log',
      time: true,
      merge_logs: true
    },
    {
      name: 'filesystem-watcher',
      script: 'filesystem_watcher.py',
      interpreter: 'python3',
      cwd: '/mnt/d/piaic/AI_Employee_Vault',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '150M',
      env: {
        NODE_ENV: 'production',
        LOG_LEVEL: 'INFO'
      },
      error_file: './Logs/pm2-filesystem-watcher-error.log',
      out_file: './Logs/pm2-filesystem-watcher-out.log',
      log_file: './Logs/pm2-filesystem-watcher-combined.log',
      time: true,
      merge_logs: true
    },
    {
      name: 'gmail-watcher',
      script: 'gmail_watcher.py',
      interpreter: 'python3',
      cwd: '/mnt/d/piaic/AI_Employee_Vault',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '200M',
      env: {
        NODE_ENV: 'production',
        LOG_LEVEL: 'INFO'
      },
      error_file: './Logs/pm2-gmail-watcher-error.log',
      out_file: './Logs/pm2-gmail-watcher-out.log',
      log_file: './Logs/pm2-gmail-watcher-combined.log',
      time: true,
      merge_logs: true
    },
    {
      name: 'whatsapp-watcher',
      script: 'whatsapp_watcher.py',
      interpreter: 'python3',
      cwd: '/mnt/d/piaic/AI_Employee_Vault',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '300M',
      env: {
        NODE_ENV: 'production',
        LOG_LEVEL: 'INFO'
      },
      error_file: './Logs/pm2-whatsapp-watcher-error.log',
      out_file: './Logs/pm2-whatsapp-watcher-out.log',
      log_file: './Logs/pm2-whatsapp-watcher-combined.log',
      time: true,
      merge_logs: true
    }
  ]
};
