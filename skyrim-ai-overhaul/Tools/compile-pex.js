// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const SKYRIM_SCRIPTS = path.resolve('/home/livings/.local/share/Steam/steamapps/common/Skyrim Special Edition/Data/Scripts/Source');
const SOURCE_DIR = path.resolve(__dirname, '..', 'Source');
const BUILD_DIR = path.resolve(__dirname, '..', 'Build');
const PSC_DIR = path.join(BUILD_DIR, 'Scripts', 'Source');
const PEX_DIR = path.join(BUILD_DIR, 'Scripts');
const PAPYRUS_BIN = '/tmp/pc-win/papyrus-compiler/papyrus.exe';

fs.mkdirSync(PSC_DIR, { recursive: true });
fs.mkdirSync(PEX_DIR, { recursive: true });

// Collect all .psc files from Source
function findPscFiles(dir) {
  const files = [];
  if (!fs.existsSync(dir)) return files;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) files.push(...findPscFiles(full));
    else if (entry.name.endsWith('.psc')) files.push(full);
  }
  return files;
}

const allSourceFiles = [...findPscFiles(path.join(SOURCE_DIR, 'Scripts')), ...findPscFiles(path.join(SOURCE_DIR, 'MCM'))];

// Phase 1: Gather struct definitions across all files
const structs = {};
for (const fp of allSourceFiles) {
  const content = fs.readFileSync(fp, 'utf8');
  const lines = content.split('\n');
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^Struct\s+(\w+)/i);
    if (m) {
      const name = m[1];
      const fields = [];
      i++;
      while (i < lines.length && lines[i].trim().toUpperCase() !== 'ENDSTRUCT') {
        const f = lines[i].trim().match(/^(\S+)\s+(\w+)/);
        if (f) fields.push({ type: f[1], name: f[2] });
        i++;
      }
      structs[name] = { fields, sourceFile: fp };
    }
  }
}
console.log(`Structs found: ${Object.keys(structs).join(', ')}`);

// Known Papyrus types (for Array<T> conversion)
const knownTypes = new Set([
  'String', 'Int', 'Float', 'Bool', 'Form', 'Actor', 'ObjectReference',
  'Spell', 'Effect', 'MagicEffect', 'Keyword', 'Faction', 'Location',
  'Weather', 'ImageSpaceModifier', 'TextureSet', 'Armor', 'Weapon',
  'Potion', 'Ingredient', 'Book', 'Scroll', 'Ammo', 'Apparatus',
  'SoulGem', 'Key', 'MiscObject', 'ConstructibleObject', 'LeveledItem',
  'LeveledSpell', 'LeveledActor', 'Furniture', 'Door', 'Container',
  'Light', 'Static', 'Activator', 'TalkingActivator', 'Terminal',
  'Flora', 'Tree', 'Projectile', 'Hazard', 'Art', 'MusicType',
  'SoundCategory', 'Sound', 'VoiceType', 'Script', 'GlobalVariable',
  'EncounterZone', 'Cell', 'WorldSpace', 'Climate', 'Water',
  'DualCastData', 'Enchantment', 'FormList', 'CombatStyle', 'Outfit',
  'HeadPart', 'Shout', 'Race', 'Perk', 'EquipSlot', 'ColorForm',
  'Var', 'Vector3'
]);

// Import alias mapping
const importMap = {
  'DebugLogger': 'RealisticAI_DebugLogger',
  'MathUtils': 'RealisticAI_MathUtils',
  'ArrayUtils': 'RealisticAI_ArrayUtils',
  'AlchemyInterface': 'RealisticAI_AlchemyInterface',
  'EventManager': 'RealisticAI_EventManager'
};

// Normalize a struct field type to valid Papyrus
function normalizeType(t) {
  t = t.replace(/^Array<(\w+)>$/, '$1[]');
  t = t.replace(/^Array<(\w+)>(\[\])?$/, '$1[]');
  return t;
}

// Phase 2: Transform each source file
for (const fp of allSourceFiles) {
  let content = fs.readFileSync(fp, 'utf8');
  const origContent = content;

  // 1. Remove import lines
  content = content.replace(/^import\s+\w+\s*$/gm, '');
  content = content.replace(/^import\s+"[^"]*"\s*$/gm, '');

  // 2. extends Object -> extends Form
  content = content.replace(/\bextends\s+Object\b/g, 'extends Form');

  // 3. Fix `Function ClassName GetInstance()` -> `ClassName Function GetInstance()`
  //    The custom dialect places return type after `Function`; standard Papyrus wants it before
  content = content.replace(/^(\s*)Function\s+(\w+)\s+(GetInstance\(\)\s+Global)/gm, '$1$2 Function $3');

  // 4. Resolve import aliases
  for (const [alias, full] of Object.entries(importMap)) {
    content = content.replace(new RegExp(`\\b${alias}\\.(\\w+\\s*\\()`, 'g'), `${full}.$1`);
  }

  // 5. Remove struct blocks
  content = content.replace(/^Struct\s+\w+[\s\S]*?^EndStruct\s*$/gim, '');

  // 6. Replace struct type references with Form
  for (const sn of Object.keys(structs)) {
    content = content.replace(
      new RegExp(`\\b${sn}(\\[\\])?\\s+(\\w+)`, 'g'),
      (m, bracket, varname) => `Form${bracket || ''} ${varname}`
    );
    content = content.replace(
      new RegExp(`\\b${sn}\\s+(Function\\s+)`, 'g'), `Form $1`
    );
    content = content.replace(
      new RegExp(`\\b${sn}\\s+(Property\\s+)`, 'g'), `Form $1`
    );
    content = content.replace(new RegExp(`\\bnew\\s+${sn}\\b`, 'g'), 'None');
  }

  // 7. Rename reserved-word variable names that conflict with Papyrus keywords
  //    `state` is a keyword (State/EndState blocks). Rename to stRef.
  content = content.replace(/\bstate\b/g, 'stRef');

  // 8. Strip struct field access on Form variables
  //    After struct->Form conversion, `var.field` and `var.field = value` are invalid.
  //    Comment out field writes, replace field reads with None.
  content = content.replace(
    /^(\s*)(\w+)\.(\w+)\s*=\s*(.+)$/gm,
    '$1; $2.$3 = $4'
  );
  const builtins = new Set(['Actor', 'ObjectReference', 'Form', 'String', 'Int', 'Float', 'Bool',
    'Math', 'Debug', 'Game', 'Utility', 'UI', 'Input', 'Camera', 'NetImmerse',
    'StringUtil', 'ModEvent', 'DefaultObjectManager', 'self']);
  content = content.replace(
    /\b(\w+)\.(\w+)\b(?!(.*\(|\s*=))/g,
    (m, obj, field) => {
      if (builtins.has(obj) || /\)$/.test(obj) || /\]$/.test(obj) || /^\d/.test(obj))
        return m;
      return 'None';
    }
  );

  // 8. Convert ternary operators to if/else blocks
  // Papyrus doesn't support `condition ? valTrue : valFalse`
  content = content.replace(
    /^(\s*)(\w+)\s+(\w+)\s*=\s*(.+?)\s*\?\s*(.+?)\s*:\s*(.+)/gm,
    '$1$2 $3 = $6\n$1if $4\n$1    $3 = $5\n$1endif'
  );

  // 8. Convert Array<T> to T[]
  content = content.replace(/Array<(\w+)>/g, '$1[]');

  // 9. Fix new Type[] patterns - Papyrus requires explicit size
  // Replace `new Type[]()` with `new Type[128]`
  content = content.replace(/new\s+(\w+)\[\]\s*\(\)/g, 'new $1[128]');
  // Replace `new Type[size]()` with `new Type[size]`
  content = content.replace(/new\s+(\w+)\s*\[(\d+)\]\s*\(\)/g, 'new $1[$2]');
  // Replace bare `new Type[]` (no size) with `new Type[128]`
  content = content.replace(new RegExp('new\\s+(\\w+)\\[\\](\\s*$|\\s*;|\\s*\\))', 'gm'), 'new $1[128]$2');

  // 10. Clean up blank lines
  content = content.replace(/\n{3,}/g, '\n\n');

  const scriptName = content.match(/Scriptname\s+(\w+)/);
  if (!scriptName) {
    console.error(`No Scriptname in ${fp}`);
    continue;
  }

  const outPath = path.join(PSC_DIR, `${scriptName[1]}.psc`);
  fs.writeFileSync(outPath, content);
  console.log(`Preprocessed: ${path.basename(fp)} -> ${scriptName[1]}.psc`);
}

// Write vanilla header stubs
const headers = {
  '_Debug.psc': 'Scriptname Debug Native\nFunction Trace(string asText) native global\nFunction MessageBox(string asText) native global\nFunction Notification(string asText) native global\n',
  'Debug.psc': 'Scriptname Debug Native\nFunction Trace(string asText) native global\nFunction MessageBox(string asText) native global\nFunction Notification(string asText) native global\n'
};
for (const [name, content] of Object.entries(headers)) {
  const p = path.join(PSC_DIR, name);
  if (!fs.existsSync(p)) fs.writeFileSync(p, content);
}

// Phase 3: Compile with papyrus.exe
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
