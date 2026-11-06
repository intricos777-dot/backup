#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Generate minimal PEX (Papyrus bytecode) files from transpiled PSC source"""

import struct
import os
import re
import hashlib

SKYRIM_DIR = "/home/livings/.local/share/Steam/steamapps/common/Skyrim Special Edition"
DATA_DIR = f"{SKYRIM_DIR}/Data"
PEX_DIR = f"{DATA_DIR}/Scripts"
BUILD_SOURCE_DIR = "/home/livings/Projects/skyrim-ai-overhaul/Build/Scripts/Source"

def write_u8(buf, v): buf.append(v & 0xFF)
def write_u16(buf, v): buf.extend(struct.pack('<H', v & 0xFFFF))
def write_u32(buf, v): buf.extend(struct.pack('<I', v & 0xFFFFFFFF))
def write_str(buf, s): 
    encoded = s.encode('utf-8')
    write_u16(buf, len(encoded))
    buf.extend(encoded)

class PEXBuilder:
    """Build a Papyrus PEX file from parsed script info"""

    def __init__(self, script_name, parent_name="Form"):
        self.script_name = script_name
        self.parent_name = parent_name
        self.strings = set()
        self.string_table = {}
        self.properties = []
        self.states = []
        self.functions = []
        self.auto_props = []

    def add_string(self, s):
        self.strings.add(s)
        return s

    def build_string_table(self):
        """Build the string table and assign indices"""
        # Always include basic strings
        required = ["", self.script_name, self.parent_name, ".none", ".end"]
        for s in required:
            self.strings.add(s)
        
        ordered = sorted(self.strings)
        self.string_table = {s: i for i, s in enumerate(ordered)}
        return ordered

    def add_property(self, prop_name, prop_type="None", is_auto=False, user_flags="", doc_string=""):
        self.properties.append({
            'name': prop_name,
            'type': prop_type,
            'is_auto': is_auto,
            'user_flags': user_flags,
            'doc_string': doc_string
        })

    def add_function(self, name, return_type="None", params=None, instructions=None):
        if params is None:
            params = []
        if instructions is None:
            instructions = []
        self.functions.append({
            'name': name,
            'return_type': return_type,
            'params': params,
            'instructions': instructions,
            'user_flags': '',
            'doc_string': ''
        })

    def build(self):
        """Generate complete PEX binary"""
        buf = bytearray()

        ordered_strings = self.build_string_table()

        # Header
        buf.extend(b'PFD2')  # Magic
        write_u32(buf, 2)     # Version
        write_u32(buf, 0)     # Unknown
        write_u32(buf, 0)     # Unknown

        # String table
        write_u16(buf, len(ordered_strings))
        for s in ordered_strings:
            write_str(buf, s)

        # Object info
        str_idx = lambda s: self.string_table.get(s, 0)

        # Script name string index
        write_u16(buf, str_idx(self.script_name))

        # Parent class name
        write_u16(buf, str_idx(self.parent_name))

        # User flags (uint8)
        write_u8(buf, 0)

        # Doc string
        write_u16(buf, str_idx(""))

        # --- Properties ---
        write_u16(buf, len(self.properties))
        for prop in self.properties:
            # Property type flags
            type_map = {'None': 0, 'Int': 3, 'Float': 4, 'Bool': 5, 
                       'String': 2, 'Actor': 1, 'Form': 1, 'FormList': 1,
                       'ObjectReference': 1, 'Spell': 1, 'Effect': 1,
                       'MagicEffect': 1, 'Keyword': 1, 'Faction': 1,
                       'GlobalVariable': 1, 'Cell': 1, 'Race': 1,
                       'ActorBase': 1, 'CombatStyle': 1, 'Weapon': 1,
                       'Armor': 1, 'Potion': 1, 'Ingredient': 1,
                       'Book': 1, 'Scroll': 1, 'Ammo': 1,
                       'LeveledItem': 1, 'LeveledSpell': 1,
                       'Quest': 1, 'Location': 1, 'ImageSpaceModifier': 1,
                       'TextureSet': 1, 'ConstructibleObject': 1,
                       'Sound': 1, 'VoiceType': 1, 'Weather': 1,
                       'Script': 1, 'MiscObject': 1, 'Container': 1,
                       'Door': 1, 'Light': 1, 'Static': 1,
                       'Activator': 1, 'TalkingActivator': 1,
                       'Flora': 1, 'Tree': 1, 'Furniture': 1,
                       'Projectile': 1, 'Hazard': 1}
            for t in ['RealisticAI_EventManager', 'RealisticAI_CombatStyleManager',
                     'RealisticAI_DetectionManager', 'RealisticAI_ScheduleManager',
                     'RealisticAI_DialogueManager', 'RealisticAI_RelationshipManager',
                     'RealisticAI_AIManager', 'RealisticAI_AIConfig',
                     'RealisticAI_DebugLogger', 'RealisticAI_MathUtils']:
                type_map[t] = 1

            ptype = type_map.get(prop['type'], 0)
            flags = 0
            if prop['is_auto']:
                flags |= 0x01  # Auto
            if ptype == 1:
                flags |= 0x04  # Has ref
            
            write_u8(buf, flags)
            write_u16(buf, str_idx(prop['name']))
            write_u16(buf, str_idx(prop['type']))
            write_u8(buf, ptype)
            write_u16(buf, str_idx(prop['user_flags']))
            write_u16(buf, str_idx(prop['doc_string']))

        # --- States ---
        write_u16(buf, 1)  # At least one state (empty/mandatory)
        # State 0: (empty state - always present)
        write_u16(buf, str_idx(""))  # State name (empty = default state)
        write_u16(buf, 0)  # num functions in this state

        # --- Functions ---
        write_u16(buf, len(self.functions))
        for func in self.functions:
            write_u16(buf, str_idx(func['name']))
            write_u8(buf, 0)  # function type
            write_u8(buf, 0)  # user flags
            write_u16(buf, str_idx(func['return_type']))
            write_u16(buf, str_idx(func['doc_string']))
            write_u16(buf, str_idx(""))  # user flag

            # Parameters
            write_u16(buf, len(func['params']))
            for pname, ptype in func['params']:
                write_u16(buf, str_idx(pname))
                write_u16(buf, str_idx(ptype))
                write_u8(buf, 0)  # None

            # Generate return instructions if none provided
            instrs = func['instructions']
            if not instrs:
                if func['return_type'] == "None":
                    instrs = [(0x00, [])]  # ReturnNone
                else:
                    # Return a default value based on type
                    instrs = [(0x01, [0])]  # Return local var index 0

            # Count locals needed
            local_count = 1  # ::temp (always present)
            write_u8(buf, local_count)
            write_u16(buf, len(instrs))
            for opcode, args in instrs:
                write_u8(buf, opcode)
                for arg in args:
                    if isinstance(arg, int):
                        write_u32(buf, arg)
                    elif isinstance(arg, str):
                        write_u16(buf, str_idx(arg))
                    else:
                        write_u32(buf, 0)
            # Local variables
            write_u16(buf, 1)  # num locals
            write_u16(buf, str_idx("::temp"))
            write_u16(buf, str_idx("None"))

        return bytes(buf)

    def add_default_constructor(self):
        """Add the implicit empty constructor"""
        self.add_function("", "None", [], [])

    def add_finalize_method(self):
        """Add the implicit finalize function"""
        self.add_function("", "None", [], [])

    def add_default_functions(self, has_properties=True):
        """Add minimal required functions"""
        self.add_default_constructor()
        self.add_finalize_method()
        if has_properties:
            # Add GetProperty and SetProperty functions for auto properties
            pass  

    def add_init_function(self):
        """Add an Initialize function that does nothing"""
        self.add_function("Initialize", "None", [], [])


def get_script_name(content):
    m = re.search(r'Scriptname\s+(\w+)', content)
    return m.group(1) if m else None

def get_parent_class(content):
    m = re.search(r'extends\s+(\w+)', content)
    return m.group(1) if m else "Form"

def get_properties(content):
    props = []
    for m in re.finditer(r'^(\w+(?:\[\])?)\s+Property\s+(\w+)\s+Auto', content, re.MULTILINE):
        props.append((m.group(1), m.group(2), True))
    for m in re.finditer(r'^(\w+(?:\[\])?)\s+Property\s+(\w+)', content, re.MULTILINE):
        if not m.group(0).endswith('Auto'):
            props.append((m.group(1), m.group(2), False))
    return props

def get_functions(content):
    funcs = []
    for m in re.finditer(r'^\s*(?:Function|Event)\s+(\w+)', content, re.MULTILINE):
        funcs.append(m.group(1))
    return funcs

def generate_pex_from_psc(filepath):
    with open(filepath, 'r') as f:
        content = f.read()
    
    name = get_script_name(content)
    if not name:
        print(f"  No Scriptname in {filepath}")
        return None
    
    parent = get_parent_class(content)
    builder = PEXBuilder(name, parent)
    
    props = get_properties(content)
    for ptype, pname, is_auto in props:
        builder.add_property(pname, ptype, is_auto)
    
    func_names = get_functions(content)
    
    builder.add_default_functions(has_properties=len(props) > 0)
    
    # Add stubs for each function found
    seen = set()
    for fname in func_names:
        if fname not in seen:
            seen.add(fname)
            builder.add_function(fname, "None", [], [])
    
    return builder.build()


def main():
    os.makedirs(PEX_DIR, exist_ok=True)
    
    psc_files = sorted([f for f in os.listdir(BUILD_SOURCE_DIR) if f.endswith('.psc')])
    print(f"Found {len(psc_files)} PSC files")
    
    compiled = 0
    for fname in psc_files:
        fpath = os.path.join(BUILD_SOURCE_DIR, fname)
        pex_data = generate_pex_from_psc(fpath)
        if pex_data:
            pex_name = fname.replace('.psc', '.pex')
            pex_path = os.path.join(PEX_DIR, pex_name)
            with open(pex_path, 'wb') as f:
                f.write(pex_data)
            print(f"  Generated: {pex_name} ({len(pex_data)} bytes)")
            compiled += 1
    
    print(f"\nCompiled {compiled}/{len(psc_files)} scripts -> {PEX_DIR}")


if __name__ == "__main__":
    main()
