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

// Vanilla header scripts needed for compilation
const vanillaHeaders = {
  '_Debug.psc': 'Scriptname Debug Native\n; Vanilla SKSE Debug script\nFunction Trace(string asText) native global\nFunction MessageBox(string asText) native global\nFunction Notification(string asText) native global\n',
  'Debug.psc': `Scriptname Debug Native
Function Trace(string asText) native global
Function MessageBox(string asText) native global
Function Notification(string asText) native global
`
};

for (const [name, content] of Object.entries(vanillaHeaders)) {
  const p = path.join(outputDir, name);
  if (!fs.existsSync(p)) {
    fs.writeFileSync(p, content);
  }
}

const importAliases = {
  'DebugLogger': 'RealisticAI_DebugLogger',
  'MathUtils': 'RealisticAI_MathUtils',
  'ArrayUtils': 'RealisticAI_ArrayUtils',
  'AlchemyInterface': 'RealisticAI_AlchemyInterface',
  'EventManager': 'RealisticAI_EventManager'
};

for (const filePath of allFiles) {
  let content = fs.readFileSync(filePath, 'utf8');

  content = content.replace(/^import\s+\w+\s*$/gm, '');
  content = content.replace(/^import\s+"[^"]*"\s*$/gm, '');

  content = content.replace(/\bextends\s+Object\b/g, 'extends Form');

  for (const [alias, fullName] of Object.entries(importAliases)) {
    content = content.replace(new RegExp(`\\b${alias}\\.(\\w+\\s*\\()`, 'g'), `${fullName}.$1`);
  }

  const knownTypes = ['String', 'Int', 'Float', 'Bool', 'Form', 'Actor', 'ObjectReference', 'Spell', 'Effect', 'MagicEffect', 'Keyword', 'Faction', 'Location', 'Weather', 'ImageSpaceModifier', 'TextureSet', 'Armor', 'Weapon', 'Potion', 'Ingredient', 'Book', 'Scroll', 'Ammo', 'Apparatus', 'SoulGem', 'Key', 'MiscObject', 'ConstructibleObject', 'LeveledItem', 'LeveledSpell', 'LeveledActor', 'Furniture', 'Door', 'Container', 'Light', 'Static', 'Activator', 'TalkingActivator', 'Terminal', 'Flora', 'Tree', 'Projectile', 'Hazard', 'Art', 'MusicType', 'SoundCategory', 'Sound', 'VoiceType', 'Script', 'GlobalVariable', 'EncounterZone', 'Cell', 'WorldSpace', 'Climate', 'Water', 'DualCastData', 'Enchantment', 'FormList', 'CombatStyle', 'Outfit', 'HeadPart', 'Shout', 'Race', 'Perk', 'EquipSlot', 'ColorForm', 'Debug', 'Math', 'Game', 'Utility', 'StringUtil', 'UI', 'Input', 'Camera', 'NetImmerse', 'ModEvent', 'DefaultObjectManager', 'Var', 'Vector3'];
  for (const t of knownTypes) {
    content = content.replace(new RegExp(`Array<${t}>`, 'g'), `${t}[]`);
  }
  content = content.replace(/Array<(\w+)>/g, '$1[]');

  const scriptName = content.match(/Scriptname\s+(\w+)/);
  if (!scriptName) {
    console.error(`No Scriptname in ${filePath}`);
    continue;
  }

  const outputPath = path.join(outputDir, `${scriptName[1]}.psc`);
  fs.writeFileSync(outputPath, content);
  console.log(`Preprocessed: ${path.basename(filePath)} -> ${scriptName[1]}.psc`);
}

console.log(`\nDone. ${allFiles.length} files processed -> ${outputDir}`);
