/**
 * build-index.mjs — 扫描 files/ 目录生成 index.json
 *
 * 用法: node scripts/build-index.mjs
 * 输出: files/index.json
 *
 * 配合 EdgeOne Pages 部署
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const FILES_DIR = path.resolve(__dirname, '..', 'files');
const EXCLUDE = new Set(['.DS_Store', '.gitkeep', 'Thumbs.db', 'index.json']);
const OUTPUT = path.join(FILES_DIR, 'index.json');

function getFiles(dir, baseDir = '') {
  let entries;
  try {
    entries = fs.readdirSync(dir);
  } catch {
    return [];
  }

  const result = [];

  for (const entry of entries) {
    if (EXCLUDE.has(entry)) continue;
    const filePath = path.join(dir, entry);
    let stats;
    try {
      stats = fs.statSync(filePath);
    } catch {
      continue;
    }
    const relativePath = baseDir ? `${baseDir}/${entry}` : entry;

    if (stats.isDirectory()) {
      const children = getFiles(filePath, relativePath);
      if (children.length > 0) {
        result.push({
          name: entry,
          path: relativePath,
          type: 'directory',
          children,
        });
      }
    } else {
      result.push({
        name: entry,
        path: relativePath,
        type: 'file',
        size: stats.size,
        mtime: stats.mtime.toISOString(),
        ext: path.extname(entry).toLowerCase(),
      });
    }
  }

  return result.sort((a, b) => {
    if (a.type === b.type) return a.name.localeCompare(b.name, 'zh-CN');
    return a.type === 'directory' ? -1 : 1;
  });
}

function countFiles(items) {
  let count = 0;
  for (const item of items) {
    if (item.type === 'file') count++;
    if (item.children) count += countFiles(item.children);
  }
  return count;
}

// 确保 files/ 目录存在
if (!fs.existsSync(FILES_DIR)) {
  fs.mkdirSync(FILES_DIR, { recursive: true });
  console.log(`📁 已创建 ${FILES_DIR} —— 把你的博客文件放进去`);
}

// 检查 files/ 目录是否为空
const filesPresent = fs.readdirSync(FILES_DIR).some(
  (f) => !EXCLUDE.has(f) && f !== 'index.json',
);

if (!filesPresent) {
  console.warn('⚠️   files/ 目录为空。请先把文件放入 files/ 目录再构建。');
  fs.writeFileSync(OUTPUT, '[]\n', 'utf-8');
  console.log('✅ 已生成空的 index.json');
  process.exit(0);
}

const tree = getFiles(FILES_DIR);
fs.writeFileSync(OUTPUT, JSON.stringify(tree, null, 2) + '\n', 'utf-8');
const n = countFiles(tree);
console.log(`✅ 已生成 index.json — 共索引 ${n} 个文件`);
