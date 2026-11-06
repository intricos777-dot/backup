// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
const fs = require('fs');
const path = require('path');

const scriptsDir = path.resolve(__dirname, '..', 'Source', 'Scripts');
const mcmDir = path.resolve(__dirname, '..', 'Source', 'MCM');
const outputDir = path.resolve(__dirname, '..', 'Build', 'Scripts', 'Source');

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

const allFiles = [...findPscFiles(scriptsDir), ...findPscFiles(mcmDir)];
fs.mkdirSync(outputDir, { recursive: true });

// Phase 1: Collect all struct definitions
const globalStructs = {};

for (const filePath of allFiles) {
  const content = fs.readFileSync(filePath, 'utf8');
  const lines = content.split('\n');
  let i = 0;
  while (i < lines.length) {
    const m = lines[i].match(/^Struct\s+(\w+)/i);
    if (m) {
      const name = m[1];
      const fields = [];
      i++;
      while (i < lines.length && lines[i].trim().toUpperCase() !== 'ENDSTRUCT') {
        const f = lines[i].trim().match(/^(Array<(\w+)>|Var|\w+(?:\[\d+\])?)\s+(\w+)/);
        if (f) fields.push({ type: f[1], name: f[3] });
        i++;
      }
      globalStructs[name] = { fields, sourceFile: filePath };
    }
    i++;
  }
}

console.log(`Struct types found: ${Object.keys(globalStructs).join(', ')}`);

// Phase 2: Transform each file
for (const filePath of allFiles) {
  let content = fs.readFileSync(filePath, 'utf8');

  // Remove import lines
  content = content.replace(/^import\s+\w+\s*$/gm, '');
  content = content.replace(/^import\s+"[^"]*"\s*$/gm, '');

  // Object -> Form
  content = content.replace(/\bextends\s+Object\b/g, 'extends Form');

  // Replace import aliases with full script names
  const importAliases = {
    'DebugLogger': 'RealisticAI_DebugLogger',
    'MathUtils': 'RealisticAI_MathUtils',
    'ArrayUtils': 'RealisticAI_ArrayUtils',
    'AlchemyInterface': 'RealisticAI_AlchemyInterface',
    'EventManager': 'RealisticAI_EventManager'
  };
  const aliasMap = importAliases;
  for (const [alias, fullName] of Object.entries(aliasMap)) {
    // Replace `alias.FunctionName` with `fullName.FunctionName`
    content = content.replace(new RegExp(`\\b${alias}\\.(\\w+\\s*\\()`, 'g'), `${fullName}.$1`);
  }

  // Convert Array<Type> to Type[]
  const knownTypes = ['String', 'Int', 'Float', 'Bool', 'Form', 'Actor', 'ObjectReference', 'Spell', 'Effect', 'MagicEffect', 'Keyword', 'Faction', 'Location', 'Weather', 'ImageSpaceModifier', 'TextureSet', 'Armor', 'Weapon', 'Potion', 'Ingredient', 'Book', 'Scroll', 'Ammo', 'Apparatus', 'SoulGem', 'Key', 'MiscObject', 'ConstructibleObject', 'LeveledItem', 'LeveledSpell', 'LeveledActor', 'Furniture', 'Door', 'Container', 'Light', 'Static', 'Activator', 'TalkingActivator', 'Terminal', 'Flora', 'Tree', 'Projectile', 'Hazard', 'Art', 'MusicType', 'SoundCategory', 'Sound', 'VoiceType', 'Script', 'GlobalVariable', 'EncounterZone', 'Cell', 'WorldSpace', 'Climate', 'Water', 'DualCastData', 'Enchantment', 'FormList', 'CombatStyle', 'Outfit', 'HeadPart', 'Shout', 'Race', 'Perk', 'EquipSlot', 'ColorForm', 'Debug', 'Math', 'Game', 'Utility', 'StringUtil', 'UI', 'Input', 'Camera', 'NetImmerse', 'ModEvent', 'DefaultObjectManager', 'Var', 'Vector3'];
  for (const t of knownTypes) {
    content = content.replace(new RegExp(`Array<${t}>`, 'g'), `${t}[]`);
  }
  content = content.replace(/Array<(\w+)>/g, '$1[]');

  // Fix: `Function ClassName GetInstance() Global` -> `ClassName Function GetInstance() Global`
  // The custom dialect places `Function` BEFORE the return type; standard Papyrus wants it AFTER
  content = content.replace(/^(\s*)Function\s+(\w+)\s+(GetInstance\(\)\s+Global)/gm, '$1$2 Function $3');

  // Collect which structs are used in THIS file
  const usedStructs = {};
  for (const [sn, sd] of Object.entries(globalStructs)) {
    // Check if struct type is referenced as a type or member access target
    // Must check for type declarations: StructType var, StructType[] var
    if (new RegExp(`\\b${sn}\\b`).test(content)) {
      usedStructs[sn] = sd;
    }
  }

  if (Object.keys(usedStructs).length === 0) {
    // No structs, just rename and output
    const scriptName = content.match(/Scriptname\s+(\w+)/);
    if (scriptName) {
      fs.writeFileSync(path.join(outputDir, `${scriptName[1]}.psc`), content);
      console.log(`Skip: ${path.basename(filePath)} -> ${scriptName[1]}.psc`);
    }
    continue;
  }

  // Parse lines for member access transformation
  let lines = content.split('\n');

  // Track struct variable names in this file
  const structVars = {};  // varName -> { structName, isArray }
  const structParams = {}; // paramName -> structName (in function signatures)

  // Pass 1: Find struct variable declarations
  for (let li = 0; li < lines.length; li++) {
    const line = lines[li].trim();
    for (const [sn, sd] of Object.entries(usedStructs)) {
      // Single: `StructType varName`
      let m = line.match(new RegExp(`^${sn}\\s+(\\w+)\\s*(?:;|$|\\/\\/)`)); // at top level, not inside function
      if (m) structVars[m[1]] = { structName: sn, isArray: false };
      
      // Array: `StructType[] varName` or `StructType varName[]`
      m = line.match(new RegExp(`^${sn}\\[\\]\\s+(\\w+)\\s*(?:;|$|\\/\\/)`));
      if (m) structVars[m[1]] = { structName: sn, isArray: true };
      
      m = line.match(new RegExp(`^Array<${sn}>\\s+(\\w+)\\s*(?:;|$|\\/\\/)`));
      if (m) structVars[m[1]] = { structName: sn, isArray: true };

      // Local variable declarations inside functions: `StructType varName`
      m = line.match(new RegExp(`\\b${sn}\\s+(\\w+)(?:\\s*=|\\s*$|\\s*;|\\s*\\/\\/)`));
      if (m && !line.match(/^(Scriptname|Function|Event|Property|Struct|State|Import)\b/i)) {
        structVars[m[1]] = { structName: sn, isArray: false };
      }
      
      // Function params: `StructType paramName`
      m = line.match(new RegExp(`${sn}\\s+(\\w+)(?:\\)|,|=)`));
      if (m) structParams[m[1]] = sn;
    }
  }

  // Merge params into vars
  for (const [pn, sn] of Object.entries(structParams)) {
    if (!structVars[pn]) structVars[pn] = { structName: sn, isArray: false };
  }

  // Pass 2: Transform struct variable to field-level access
  for (const [varName, info] of Object.entries(structVars)) {
    const sd = globalStructs[info.structName];
    if (!sd) continue;

    if (info.isArray) {
      // Array struct: `arrName[i].field` -> `StructName_field[i]`
      // Build regex for all fields
      const fieldNames = sd.fields.map(f => f.name);
      const fieldPattern = new RegExp(
        `\\b${varName}\\[([^\\]]+)\\]\\.(${fieldNames.join('|')})\\b`, 'g'
      );
      content = content.replace(fieldPattern, (m, idx, fname) => {
        return `${info.structName}_${fname}[${idx}]`;
      });

      // Replace the declaration line
      // `StructType[] varName` -> field-level array declarations
      const declRegex = new RegExp(
        `^(\\s*)(${info.structName}\\[\\]|Array<${info.structName}>)\\s+${varName}\\s*$`, 'm'
      );
      content = content.replace(declRegex, (m, indent, type) => {
        return sd.fields.map(f => {
          // Flatten nested arrays: Array<Foo> -> Foo, then append [] gives Foo[]
          const flatType = f.type.replace(/^Array<(\w+)>$/, '$1');
          return `${indent}${flatType}[] ${info.structName}_${f.name}`;
        }).join('\n');
      });
    } else {
      // Single struct variable
      // `varName.fieldName` -> `varName_fieldName`
      const fieldNames = sd.fields.map(f => f.name).join('|');
      const memberPattern = new RegExp(`\\b${varName}\\.(${fieldNames})\\b`, 'g');
      content = content.replace(memberPattern, (m, fname) => {
        // Find the field type
        const field = sd.fields.find(f => f.name === fname);
        return `${varName}_${fname}`;
      });

      // Replace the declaration / local variable
      // `StructType varName` (new) -> individual field vars
      const declRegex = new RegExp(
        `\\b${info.structName}\\s+${varName}\\b`, 'g'
      );
      // Can't easily replace with multi-line, so we'll handle it differently
      // Just leave it but mark with comments - the type isn't checked at runtime
      
      // Actually, replace local `StructType varName = ...` with field declarations
      const localRegex = new RegExp(
        `^(\\s*)${info.structName}\\s+${varName}(\\s*;.*|\\s*)$`, 'm'
      );
      content = content.replace(localRegex, (m, indent, rest) => {
        return sd.fields.map(f =>
          `${indent}${f.type} ${varName}_${f.name}${rest}`
        ).join('\n');
      });
    }
  }

  // Pass 3: Replace `new StructType` (used as standalone expression)
  for (const sn of Object.keys(usedStructs)) {
    // `new CombatTactic[128]` -> `new Form[128]`
    content = content.replace(
      new RegExp(`\\bnew\\s+${sn}\\s*\\[(\\d+)\\]`, 'g'),
      'new Form[$1]'
    );
    // `new CombatTactic[]` -> `new Form[128]`
    content = content.replace(
      new RegExp(`\\bnew\\s+${sn}\\s*\\[\\]`, 'g'),
      'new Form[128]'
    );
    // `new CombatTactic` (standalone) -> None
    content = content.replace(new RegExp(`\\bnew\\s+${sn}\\b`, 'g'), 'None');
  }

  // Fix `new Type[]()` patterns - Papyrus uses `new Type[size]` not `new Type[]()`
  content = content.replace(/new\s+(\w+)\[\]\s*\(\)/g, 'new $1[128]');
  content = content.replace(/new\s+(\w+)\s*\[(\d+)\]\s*\(\)/g, 'new $1[$2]');

  // Pass 4: Remove struct definition blocks
  content = content.replace(/^Struct\s+\w+[\s\S]*?^EndStruct\s*$/gim, '');

  // Replace C-style braces { } (custom dialect feature, Papyrus doesn't support them)
  // { is a no-op block start, } closes the most recent if/while block
  content = content.replace(/^\s*\{\s*$/gm, '');
  content = content.replace(/^\s*\}\s*$/gm, 'EndIf');

  // Pass 5: Function return types and params with struct types
  for (const [sn, sd] of Object.entries(usedStructs)) {
    // Function returning struct array: `StructType[] Function Foo()` -> `Form[] Function Foo()`
    content = content.replace(
      new RegExp(`\\b${sn}\\[\\]\\s+(Function\\s+)`, 'g'), `Form[] $1`
    );
    // Function returning struct: `StructType Function Foo()` -> `Form Function Foo()`
    content = content.replace(
      new RegExp(`\\b${sn}\\s+(Function\\s+)`, 'g'), `Form $1`
    );
    
    // Property declarations of struct type
    content = content.replace(
      new RegExp(`\\b${sn}\\s+(Property\\s+)`, 'g'), `Form $1`
    );
  }

  // Clean up: remove empty lines left by struct removal
  content = content.replace(/\n{3,}/g, '\n\n');

  // Output with correct filename
  const scriptName = content.match(/Scriptname\s+(\w+)/);
  if (!scriptName) {
    console.error(`No Scriptname in ${filePath}`);
    continue;
  }
  const outputPath = path.join(outputDir, `${scriptName[1]}.psc`);
  fs.writeFileSync(outputPath, content);
  console.log(`Transformed: ${path.basename(filePath)} -> ${scriptName[1]}.psc`);
}

console.log(`\nDone. ${allFiles.length} files processed -> ${outputDir}`);
