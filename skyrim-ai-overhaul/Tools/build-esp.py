#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Build ESP and PEX for Skyrim AI Overhaul"""

import struct
import os
import sys

SKYRIM_DIR = "/home/livings/.local/share/Steam/steamapps/common/Skyrim Special Edition"
DATA_DIR = f"{SKYRIM_DIR}/Data"
SCRIPTS_DIR = f"{SKYRIM_DIR}/Data/Scripts"
PEX_DIR = f"{SCRIPTS_DIR}"

OUTPUT_ESP = f"{DATA_DIR}/RealisticAIOverhaul.esp"

def write_u32(f, v): f.write(struct.pack('<I', v))
def write_u16(f, v): f.write(struct.pack('<H', v))
def write_f32(f, v): f.write(struct.pack('<f', v))

class ESPBuilder:
    def __init__(self):
        self.data = bytearray()
        self.masters = [
            "Skyrim.esm", "Update.esm", "Dawnguard.esm",
            "HearthFires.esm", "Dragonborn.esm"
        ]
        # Next object ID must be unique across all plugins
        self.next_object_id = 0x1000

    def write_subrecord(self, type_str, data):
        self.data.extend(type_str.encode('ascii'))
        write_u32(self, len(data))
        self.data.extend(data)

    def write_string(self, s):
        return s.encode('ascii') + b'\x00'

    def build(self):
        self._build_tes4()
        self._build_quest_group()
        return bytes(self.data)

    def _build_tes4(self):
        tes4_start = len(self.data)
        # TES4 will be placed at the beginning
        pass

    def build_esp(self):
        """Build complete ESP file"""
        self.data = bytearray()

        # === TES4 Record ===
        tes4_data = bytearray()

        # HEDR subrecord
        hed = bytearray()
        write_f32(hed, 1.0)  # version
        write_u32(hed, 0x801)  # num records (quest + 0)
        write_u32(hed, self.next_object_id)  # next object ID
        tes4_data.extend(b'HEDR')
        write_u32(tes4_data, len(hed))
        tes4_data.extend(hed)

        # CNAM - author
        cnam = self.write_string("Living_Sin")
        tes4_data.extend(b'CNAM')
        write_u32(tes4_data, len(cnam))
        tes4_data.extend(cnam)

        # SNAM - description
        sname = self.write_string("Realistic AI Overhaul - Complete NPC behavior overhaul")
        tes4_data.extend(b'SNAM')
        write_u32(tes4_data, len(sname))
        tes4_data.extend(sname)

        # Masters
        for master in self.masters:
            mdata = self.write_string(master)
            tes4_data.extend(b'MAST')
            write_u32(tes4_data, len(mdata))
            tes4_data.extend(mdata)
            # DATA subrecord for each master (file size - can be 0)
            tes4_data.extend(b'DATA')
            write_u32(tes4_data, 8)
            write_u64(tes4_data, 0)

        # OFST subrecord (optional - offsets, can be skipped)
        # But we should include it for compatibility

        # Now write the TES4 record
        result = bytearray()
        result.extend(b'TES4')
        write_u32(result, len(tes4_data))
        write_u32(result, 0)  # flags
        write_u32(result, 0)  # formID
        write_u32(result, 0)  # unknown
        write_u16(result, 44)  # version
        write_u16(result, 0)  # unknown
        result.extend(tes4_data)

        # === GRUP Top (children of TES4) ===
        # Usually there's a GRUP of type 0 (top) that contains WRLD, CELL, etc.
        # For our simple AI mod, we just need the quest in a top-level GRUP

        grup_data = bytearray()
        # Quest record
        grup_data.extend(self._build_quest())

        grup_header = bytearray()
        grup_header.extend(b'GRUP')
        write_u32(grup_header, 24 + len(grup_data))  # total GRUP size incl header
        grup_header.extend(b'XXXX')  # placeholder label - actually should be formIDs
        write_u32(grup_header, 0)  # group type = 0 (top)
        write_u32(grup_header, 0)  # stamp
        write_u32(grup_header, 0)  # unknown
        result.extend(grup_header)
        result.extend(grup_data)

        return bytes(result)

    def _build_quest(self):
        """Build a Quest (QUST) record for the AI Manager"""
        quest_data = bytearray()

        # EDID - Editor ID
        edid = self.write_string("RealisticAI_Quest")
        quest_data.extend(b'EDID')
        write_u32(quest_data, len(edid))
        quest_data.extend(edid)

        # FULL - Name
        full = self.write_string("Realistic AI Overhaul")
        quest_data.extend(b'FULL')
        write_u32(quest_data, len(full))
        quest_data.extend(full)

        # DATA - Quest data
        # Flags: bit 0 (start game enabled), bit 8 (run once), bit 14 (ignore crime)
        data_val = bytearray()
        write_u8(data_val, 0x01)  # flags byte 0: start game enabled
        write_u8(data_val, 0x00)  # flags byte 1
        write_u8(data_val, 0x00)  # type
        write_u8(data_val, 0x00)  # unknown
        quest_data.extend(b'DATA')
        write_u32(quest_data, len(data_val))
        quest_data.extend(data_val)

        # Script property data will go here
        quest_data.extend(self._build_script_data())

        # Build the QUST record
        result = bytearray()
        result.extend(b'QUST')
        write_u32(result, len(quest_data))
        write_u32(result, 0x00000000)  # flags: 0x00000000 = not mastered, not deleted
        write_u32(result, 0x00000800)  # formID
        write_u32(result, 0x00000000)  # version control info 1
        write_u16(result, 44)  # version
        write_u16(result, 0)  # version 2
        result.extend(quest_data)

        return bytes(result)

    def _build_script_data(self):
        """Build VMAD (virtual machine data) subrecord for script attachment"""
        internal_data = bytearray()

        # Script version
        write_u16(internal_data, 5)  # version 5 for SE

        # Object format: 1 script
        write_u16(internal_data, 1)  # number of scripts

        # --- Script: RealisticAI_AIManager ---
        script_name = self.write_string("RealisticAI_AIManager")
        internal_data.extend(script_name)

        # Status: 0x01 = initialized, 0x02 = modified
        write_u8(internal_data, 0x01)

        # Property count
        write_u16(internal_data, 13)  # number of properties

        # Property 1: PlayerRef (Actor)
        self._write_property(internal_data, "PlayerRef", "Actor", [0x00000014])

        # Property 2: ManagedActors (FormList)
        self._write_property(internal_data, "ManagedActors", "FormList", [0x00000000])

        # Property 3: ExcludedActors (FormList)
        self._write_property(internal_data, "ExcludedActors", "FormList", [0x00000000])

        # Property 4: EventMgr (script: RealisticAI_EventManager)
        self._write_property(internal_data, "EventMgr", "RealisticAI_EventManager", [0x00000000])

        # Property 5: CombatMgr (script: RealisticAI_CombatStyleManager)
        self._write_property(internal_data, "CombatMgr", "RealisticAI_CombatStyleManager", [0x00000000])

        # Property 6: DetectionMgr (script: RealisticAI_DetectionManager)
        self._write_property(internal_data, "DetectionMgr", "RealisticAI_DetectionManager", [0x00000000])

        # Property 7: ScheduleMgr (script: RealisticAI_ScheduleManager)
        self._write_property(internal_data, "ScheduleMgr", "RealisticAI_ScheduleManager", [0x00000000])

        # Property 8: DialogueMgr (script: RealisticAI_DialogueManager)
        self._write_property(internal_data, "DialogueMgr", "RealisticAI_DialogueManager", [0x00000000])

        # Property 9: RelationshipMgr (script: RealisticAI_RelationshipManager)
        self._write_property(internal_data, "RelationshipMgr", "RealisticAI_RelationshipManager", [0x00000000])

        # Property 10: AIUpdateInterval (Int)
        self._write_property(internal_data, "AIUpdateInterval", "Int", [5])

        # Property 11: MaxActorsPerFrame (Int)
        self._write_property(internal_data, "MaxActorsPerFrame", "Int", [20])

        # Property 12: bDebugMode (Bool)
        self._write_property(internal_data, "bDebugMode", "Bool", [0])

        # Property 13: bEnabled (Bool)
        self._write_property(internal_data, "bEnabled", "Bool", [1])

        # Now wrap in VMAD subrecord
        result = bytearray()
        result.extend(b'VMAD')
        write_u32(result, len(internal_data))
        result.extend(internal_data)
        return bytes(result)

    def _write_property(self, buf, name, type_name, values):
        """Write a script property entry"""
        # Property name
        buf.extend(self.write_string(name))
        # Property type: 1=Object, 2=String, 3=Int, 4=Float, 5=Bool, 11=Array
        type_map = {
            "Actor": 1, "FormList": 1, "RealisticAI_EventManager": 1,
            "RealisticAI_CombatStyleManager": 1, "RealisticAI_DetectionManager": 1,
            "RealisticAI_ScheduleManager": 1, "RealisticAI_DialogueManager": 1,
            "RealisticAI_RelationshipManager": 1,
            "Int": 3, "Float": 4, "Bool": 5
        }
        ptype = type_map.get(type_name, 1)
        write_u8(buf, ptype)

        # Status
        write_u8(buf, 0x01)  # edited

        # Object property data
        if ptype == 1:
            if type_name == "Actor":
                write_u16(buf, 3)  # type: 3=ObjectRef
                write_u32(buf, values[0])  # formID
                # For auto-fill, we can leave the alias/quest fields
                write_u32(buf, 0x00000000)  # alias
                write_u32(buf, 0x00000000)
            else:
                write_u16(buf, 2)  # type: 2=Object
                write_u32(buf, values[0])  # formID (0=none)
        elif ptype == 3:  # Int
            write_u32(buf, values[0] & 0xFFFFFFFF)
        elif ptype == 4:  # Float
            buf.extend(struct.pack('<f', float(values[0])))
        elif ptype == 5:  # Bool
            write_u8(buf, values[0])


def write_u8(f, v):
    if isinstance(f, bytearray):
        f.extend(struct.pack('<B', v))
    else:
        f.write(struct.pack('<B', v))

def write_u16(f, v):
    if isinstance(f, bytearray):
        f.extend(struct.pack('<H', v))
    else:
        f.write(struct.pack('<H', v))

def write_u32(f, v):
    if isinstance(f, bytearray):
        f.extend(struct.pack('<I', v))
    else:
        f.write(struct.pack('<I', v))

def write_u64(f, v):
    if isinstance(f, bytearray):
        f.extend(struct.pack('<Q', v))
    else:
        f.write(struct.pack('<Q', v))

def write_f32(f, v):
    if isinstance(f, bytearray):
        f.extend(struct.pack('<f', v))
    else:
        f.write(struct.pack('<f', v))


def main():
    builder = ESPBuilder()
    esp_data = builder.build_esp()

    os.makedirs(os.path.dirname(OUTPUT_ESP), exist_ok=True)
    with open(OUTPUT_ESP, 'wb') as f:
        f.write(esp_data)

    print(f"ESP written: {OUTPUT_ESP} ({len(esp_data)} bytes)")


if __name__ == "__main__":
    main()
