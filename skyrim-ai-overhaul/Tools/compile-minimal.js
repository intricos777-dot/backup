// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const SKYRIM_SCRIPTS = path.resolve('/home/livings/.local/share/Steam/steamapps/common/Skyrim Special Edition/Data/Scripts/Source');
const SKSE_PATCHES = '/tmp/skse-header-patches';
const SOURCE_DIR = path.resolve(__dirname, '..', 'Source');
const BUILD_DIR = path.resolve(__dirname, '..', 'Build');
const PSC_DIR = path.join(BUILD_DIR, 'Scripts', 'Source');
const PEX_DIR = path.join(BUILD_DIR, 'Scripts');
const PAPYRUS_BIN = '/tmp/skse64_extracted/skse64_2_02_06/src/skse64/papyrus' || '/tmp/papyrus-binary';

const compileFiles = [
  'DebugLogger.psc',
  'AIConfig.psc',
  'MathUtils.psc',
  'MCMMenu.psc',
];

const importAliases = {
  'DebugLogger': 'RealisticAI_DebugLogger',
  'MathUtils': 'RealisticAI_MathUtils',
  'AIConfig': 'RealisticAI_AIConfig',
};

function findFile(name) {
  for (const dir of [path.join(SOURCE_DIR, 'Scripts'), path.join(SOURCE_DIR, 'MCM')]) {
    const subdirs = [];
    function walk(d) {
      const entries = fs.readdirSync(d, { withFileTypes: true });
      for (const e of entries) {
        const full = path.join(d, e.name);
        if (e.isDirectory()) walk(full);
        else if (e.name === name) subdirs.push(full);
      }
    }
    walk(dir);
    if (subdirs.length > 0) return subdirs[0];
  }
  return null;
}

for (const filename of compileFiles) {
  const srcPath = findFile(filename);
  if (!srcPath) {
    console.log(`Not found: ${filename}`);
    continue;
  }

  let content = fs.readFileSync(srcPath, 'utf8');

  // --- File-specific fixes ---

  if (filename === 'MathUtils.psc') {
    // Remove GetFleePosition (uses Vector3, GetPosition — no SKSE stub yet)
    content = content.replace(/Vector3\s+Function\s+GetFleePosition[\s\S]*?EndFunction\s*\n/i, '');
  }

  // --- General transforms ---

  content = content.replace(/\bextends\s+Object\b/g, 'extends Form');

  // Transform known alias imports, keep others (vanilla scripts) as-is
  content = content.replace(/^import\s+(\w+)\s*$/gm, (match, name) => {
    if (importAliases[name]) {
      return `import ${importAliases[name]}`;
    }
    return match;
  });

  // Resolve alias prefixes in function calls
  for (const [alias, full] of Object.entries(importAliases)) {
    content = content.replace(new RegExp(`\\b${alias}\\.`, 'g'), `${full}.`);
  }

  // Convert Array<T> -> T[]
  content = content.replace(/Array<(\w+)>/g, '$1[]');

  // Fix new Type[] patterns
  content = content.replace(/new\s+(\w+)\[\]\s*\(\)/g, 'new $1[128]');
  content = content.replace(/new\s+(\w+)\s*\[(\d+)\]\s*\(\)/g, 'new $1[$2]');
  content = content.replace(/\bnew\s+(\w+)\[\]/g, 'new $1[128]');

  content = content.replace(/\n{3,}/g, '\n\n');

  const scriptName = content.match(/Scriptname\s+(\w+)/);
  if (!scriptName) {
    console.error(`No Scriptname in ${srcPath}`);
    continue;
  }

  const outPath = path.join(PSC_DIR, `${scriptName[1]}.psc`);
  fs.writeFileSync(outPath, content);
  console.log(`Preprocessed: ${filename} -> ${scriptName[1]}.psc`);
}

// Write vanilla Debug.psc header stub (non-native — compiler crashes on native gen)
const debugPsc = path.join(PSC_DIR, 'Debug.psc');
if (!fs.existsSync(debugPsc)) {
  fs.writeFileSync(debugPsc,
    'Scriptname Debug\n' +
    'Function Trace(string asText) global\n' +
    '  ; stub\n' +
    'EndFunction\n' +
    'Function MessageBox(string asText) global\n' +
    '  ; stub\n' +
    'EndFunction\n' +
    'Function Notification(string asText) global\n' +
    '  ; stub\n' +
    'EndFunction\n'
  );
  console.log('Wrote Debug.psc header stub');
}

// Compile
console.log('\n--- Compiling ---');
try {
  const result = execSync(
    `'${PAPYRUS_BIN}' compile -nocache -h '${SKYRIM_SCRIPTS}' -h '${SKSE_PATCHES}' -i '${PSC_DIR}' -o '${PEX_DIR}' 2>&1`,
    { encoding: 'utf8', timeout: 180000 }
  );
  for (const line of result.split('\n')) {
    if (line.trim()) console.log(line);
  }
} catch (e) {
  for (const line of e.stdout.split('\n')) {
    if (line.trim()) console.log(line);
  }
}

console.log(`\nPEX files:`);
const pexFiles = fs.readdirSync(PEX_DIR).filter(f => f.endsWith('.pex'));
for (const f of pexFiles) console.log(`  ${f}`);
console.log(`Total: ${pexFiles.length}`);
