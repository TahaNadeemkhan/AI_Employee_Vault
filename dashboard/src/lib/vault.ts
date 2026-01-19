import fs from 'fs';
import path from 'path';
import { parse } from 'csv-parse/sync';

// Adjust path to point to your actual vault
const VAULT_PATH = path.resolve(process.cwd(), '../vault');

// --- Helper Types ---
export interface FileItem {
  name: string;
  path: string;
  content: string;
  created: number;
  folder: string;
}

export interface Transaction {
  date: string;
  description: string;
  amount: number;
  category: string;
  status: string;
}

// --- File Operations ---

export const getFiles = (folder: string): FileItem[] => {
  const targetPath = path.join(VAULT_PATH, folder);
  if (!fs.existsSync(targetPath)) return [];

  return fs.readdirSync(targetPath)
    .filter(f => f.endsWith('.md'))
    .map(file => {
      const filePath = path.join(targetPath, file);
      const stats = fs.statSync(filePath);
      const content = fs.readFileSync(filePath, 'utf-8');
      return {
        name: file,
        path: filePath,
        content,
        created: stats.birthtimeMs,
        folder
      };
    })
    .sort((a, b) => b.created - a.created);
};

export const moveFile = (filename: string, fromFolder: string, toFolder: string) => {
  const source = path.join(VAULT_PATH, fromFolder, filename);
  const dest = path.join(VAULT_PATH, toFolder, filename);
  
  // Ensure dest folder exists
  if (!fs.existsSync(path.dirname(dest))) {
    fs.mkdirSync(path.dirname(dest), { recursive: true });
  }

  if (fs.existsSync(source)) {
    fs.renameSync(source, dest);
    return true;
  }
  return false;
};

export const createFile = (folder: string, filename: string, content: string) => {
  const targetPath = path.join(VAULT_PATH, folder, filename);
  fs.writeFileSync(targetPath, content, 'utf-8');
  return true;
};

// --- Specialized Data Fetchers ---

export const getFinanceData = () => {
  const csvPath = path.join(VAULT_PATH, 'Accounting/Bank_Transactions.csv');
  if (!fs.existsSync(csvPath)) return [];

  const fileContent = fs.readFileSync(csvPath, 'utf-8');
  const records = parse(fileContent, {
    columns: true,
    skip_empty_lines: true
  });

  return records.map((r: any) => ({
    ...r,
    amount: parseFloat(r.Amount)
  }));
};

export const getConfig = (filename: string) => {
  // Only allow reading specific config files for security
  const allowed = ['Business_Goals.md', 'Company_Handbook.md', 'dashboard.md'];
  if (!allowed.includes(filename)) return null;

  const targetPath = path.join(VAULT_PATH, filename);
  if (!fs.existsSync(targetPath)) return "";
  return fs.readFileSync(targetPath, 'utf-8');
};

export const saveConfig = (filename: string, content: string) => {
  const allowed = ['Business_Goals.md', 'Company_Handbook.md'];
  if (!allowed.includes(filename)) return false;

  const targetPath = path.join(VAULT_PATH, filename);
  fs.writeFileSync(targetPath, content, 'utf-8');
  return true;
};

export const getAuditLogs = () => {
  const logsPath = path.join(VAULT_PATH, 'Logs');
  if (!fs.existsSync(logsPath)) return [];

  // Get JSON files
  const files = fs.readdirSync(logsPath).filter(f => f.endsWith('.json'));
  
  let allLogs: any[] = [];
  
  files.forEach(file => {
    try {
      const content = fs.readFileSync(path.join(logsPath, file), 'utf-8');
      // JSON logs are often line-delimited or a single array? 
      // Our JsonLogger writes one JSON object per line usually, or creates a valid JSON file?
      // Let's assume standard NDJSON (Newline Delimited JSON) which standard python loggers often do, 
      // OR standard JSON array. 
      // Actually, my JsonLogger implementation seemed to use standard file handler...
      // Let's assume line-by-line reading for robustness.
      const lines = content.split('\n').filter(line => line.trim());
      lines.forEach(line => {
        try {
           allLogs.push(JSON.parse(line));
        } catch(e) {}
      });
    } catch (e) {
      console.error(`Error parsing log ${file}`, e);
    }
  });

  return allLogs.sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
};