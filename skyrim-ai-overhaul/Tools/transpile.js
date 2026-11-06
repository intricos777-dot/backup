// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
const fs = require('fs');
const path = require('path');

const scriptsDir = path.resolve(__dirname, '..', 'Source', 'Scripts');
const mcmDir = path.resolve(__dirname, '..', 'Source', 'MCM');
const outputDir = path.resolve(__dirname, '..', 'Build', 'Scripts', 'Source');

// Collect all .psc files
function findPscFiles(dir) {
  const files = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) files.push(...findPscFiles(full));
    else if (entry.name.endsWith('.psc')) files.push(full);
  }
  return files;
}

const allFiles = [...findPscFiles(scriptsDir), ...findPscFiles(mcmDir)];

fs.mkdirSync(outputDir, { recursive: true });

const arrayTypes = ['String', 'Int', 'Float', 'Bool', 'Form', 'Actor', 'ObjectReference', 'Spell', 'Effect', 'MagicEffect', 'Keyword', 'Faction', 'Location', 'Weather', 'ImageSpaceModifier', 'TextureSet', 'Armor', 'Weapon', 'Potion', 'Ingredient', 'Book', 'Scroll', 'Ammo', 'Apparatus', 'SoulGem', 'Key', 'MiscObject', 'ConstructibleObject', 'LeveledItem', 'LeveledSpell', 'LeveledActor', 'Furniture', 'Door', 'Container', 'Light', 'Static', 'Activator', 'TalkingActivator', 'Terminal', 'Flora', 'Tree', 'Projectile', 'Hazard', 'Art', 'MusicType', 'SoundCategory', 'Sound', 'VoiceType', 'Script', 'GlobalVariable', 'ImageSpaceModifier', 'ImageSpace', 'EncounterZone', 'Cell', 'WorldSpace', 'Climate', 'Water', 'DualCastData'];

for (const filePath of allFiles) {
  let content = fs.readFileSync(filePath, 'utf8');
  const originalContent = content;

  // Remove import statements
  content = content.replace(/^import\s+"[^"]*"\s*$/gm, '');

  // Object is not a valid Papyrus base class in Skyrim; use Form instead
  content = content.replace(/\bextends\s+Object\b/g, 'extends Form');

  // Convert Array<T> to T[] for known types
  for (const t of arrayTypes) {
    const regex = new RegExp(`Array<${t}>`, 'g');
    content = content.replace(regex, `${t}[]`);
  }
  // Generic fallback: Array<SomeType> -> SomeType[]
  content = content.replace(/Array<(\w+)>/g, '$1[]');

  // Extract script name
  const match = content.match(/Scriptname\s+(\w+)\s+extends\s+\w+/);
  if (!match) {
    console.error(`No Scriptname declaration in ${filePath}`);
    continue;
  }
  const scriptName = match[1];
  const expectedFile = `${scriptName}.psc`;
  const outputPath = path.join(outputDir, expectedFile);

  // Check if content changed
  if (content !== originalContent || path.basename(filePath) !== expectedFile) {
    fs.writeFileSync(outputPath, content);
    console.log(`Transpiled: ${path.basename(filePath)} -> ${expectedFile}`);
  } else {
    // Just copy
    fs.copyFileSync(filePath, outputPath);
    console.log(`Copied: ${path.basename(filePath)}`);
  }
}

console.log(`\nDone. ${allFiles.length} files processed -> ${outputDir}`);
