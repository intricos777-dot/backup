// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const SKYRIM_SCRIPTS = path.resolve('/home/livings/.local/share/Steam/steamapps/common/Skyrim Special Edition/Data/Scripts/Source');
const PSC_DIR = path.resolve(__dirname, '..', 'Build', 'Scripts', 'Source');
const PEX_DIR = path.resolve(__dirname, '..', 'Build', 'Scripts');
const PAPYRUS_BIN = '/tmp/skse64_extracted/skse64_2_02_06/src/skse64/papyrus' || '/tmp/papyrus-binary';

// Write vanilla header stubs if needed
const headers = {
  'Debug.psc': 'Scriptname Debug Native\nFunction Trace(string asText) native global\nFunction MessageBox(string asText) native global\nFunction Notification(string asText) native global\n'
};
for (const [name, content] of Object.entries(headers)) {
  const p = path.join(PSC_DIR, name);
  if (!fs.existsSync(p)) fs.writeFileSync(p, content);
}

// Post-process each transpiled file
const pscFiles = fs.readdirSync(PSC_DIR).filter(f => f.endsWith('.psc'));
for (const f of pscFiles) {
  if (f === '_Debug.psc' || f === 'Debug.psc') continue;
  const fp = path.join(PSC_DIR, f);
  let content = fs.readFileSync(fp, 'utf8');

  // 1. Fix ternary operators
  content = content.replace(
    /^(\s*)(\w+)\s+(\w+)\s*=\s*(.+?)\s*\?\s*(.+?)\s*:\s*(.+)/gm,
    '$1$2 $3 = $6\n$1if $4\n$1    $3 = $5\n$1endif'
  );

  // 2. Fix new Type[]() patterns
  content = content.replace(/new\s+(\w+)\[\]\s*\(\)/g, 'new $1[128]');
  content = content.replace(/new\s+(\w+)\s*\[(\d+)\]\s*\(\)/g, 'new $1[$2]');
  content = content.replace(new RegExp('new\\s+(\\w+)\\[\\](\\s*$|\\s*;|\\s*\\))', 'gm'), 'new $1[128]$2');

  // 3. Rename reserved keyword `state` -> `stRef`
  content = content.replace(/\bstate\b/g, 'stRef');

  // 4. Convert any remaining Array<T> -> T[]
  content = content.replace(/Array<(\w+)>/g, '$1[]');

  // 5. Fix: `Function ClassName GetInstance()` -> `ClassName Function GetInstance()`
  content = content.replace(/^(\s*)Function\s+(\w+)\s+(GetInstance\(\)\s+Global)/gm, '$1$2 Function $3');

  // 6. extends Object -> extends Form
  content = content.replace(/\bextends\s+Object\b/g, 'extends Form');

  fs.writeFileSync(fp, content);
  console.log(`Patched: ${f}`);
}

// Compile
console.log('\n--- Compiling ---');
try {
  const result = execSync(
    `wine '${PAPYRUS_BIN}' compile -nocache -h '${SKYRIM_SCRIPTS}' -i '${PSC_DIR}' -o '${PEX_DIR}' 2>&1`,
    { encoding: 'utf8', timeout: 180000 }
  );
  for (const line of result.split('\n')) {
    if (!line.includes('fixme:') && !line.includes('libEGL') && !line.includes('pci id') && !line.includes('print_backtrace') && line.trim()) {
      console.log(line);
    }
  }
} catch (e) {
  for (const line of e.stdout.split('\n')) {
    if (!line.includes('fixme:') && !line.includes('libEGL') && !line.includes('pci id') && !line.includes('print_backtrace') && line.trim()) {
      console.log(line);
    }
  }
}

console.log(`\nPEX files produced:`);
const pexFiles = fs.readdirSync(PEX_DIR).filter(f => f.endsWith('.pex'));
for (const f of pexFiles) console.log(`  ${f}`);
console.log(`Total: ${pexFiles.length} .pex files`);
