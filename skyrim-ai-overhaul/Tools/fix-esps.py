#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Fix ESP files: correct formIDs, flags, HEDR data"""

import struct
import os

SKYRIM_DATA = "/home/livings/.local/share/Steam/steamapps/common/Skyrim Special Edition/Data"

def write_u8(buf, v): buf.extend(struct.pack('<B', v & 0xFF))
def write_u16(buf, v): buf.extend(struct.pack('<H', v & 0xFFFF))
def write_u32(buf, v): buf.extend(struct.pack('<I', v & 0xFFFFFFFF))
def write_f32(buf, v): buf.extend(struct.pack('<f', v))

def read_u8(data, pos): return struct.unpack('<B', data[pos:pos+1])[0], pos+1
def read_u16(data, pos): return struct.unpack('<H', data[pos:pos+2])[0], pos+2
def read_u32(data, pos): return struct.unpack('<I', data[pos:pos+4])[0], pos+4
def read_f32(data, pos): return struct.unpack('<f', data[pos:pos+4])[0], pos+4

def reverse_str(s):
    """Reverse a 4-char string (TES4 byte-swapped format)"""
    return s[::-1]

def fix_esp(filepath):
    with open(filepath, 'rb') as f:
        data = bytearray(f.read())

    print(f"\n=== {os.path.basename(filepath)} ({len(data)} bytes) ===")
    
    fixed = bytearray()
    pos = 0
    next_form_id = 0x800  # Standard starting formID for ESPs
    record_count = 0

    while pos < len(data):
        if pos + 8 > len(data):
            fixed.extend(data[pos:])
            break

        sig = data[pos:pos+4].decode('ascii', errors='replace')
        rec_size = struct.unpack('<I', data[pos+4:pos+8])[0]
        
        if pos + 8 + rec_size > len(data):
            print(f"  ERROR: Record at {pos} extends past EOF")
            fixed.extend(data[pos:])
            break
        
        # Handle TES4 record separately
        if sig == '4SET':  # TES4
            header_size = 12  # 4(sig) + 4(size) + 4(unknown)
            rec_header = data[pos:pos+header_size]
            rec_data = data[pos+header_size:pos+8+rec_size]
            
            # Fix HEDR subrecord data
            new_rec_data = bytearray()
            sub_pos = 0
            while sub_pos < len(rec_data):
                if sub_pos + 8 > len(rec_data):
                    new_rec_data.extend(rec_data[sub_pos:])
                    break
                
                sub_sig = rec_data[sub_pos:sub_pos+4].decode('ascii', errors='replace')
                sub_size = struct.unpack('<I', rec_data[sub_pos+4:sub_pos+8])[0]
                sub_data = rec_data[sub_pos+8:sub_pos+8+sub_size]
                
                if sub_sig == 'RDEH':  # HEDR - replace with standard 12 bytes
                    new_hedr = bytearray()
                    write_f32(new_hedr, 1.0)       # version
                    write_u32(new_hedr, 0x801)     # num records (will be updated later as total records)
                    write_u32(new_hedr, next_form_id)  # next object ID
                    
                    new_rec_data.extend(b'RDEH')
                    write_u32(new_rec_data, len(new_hedr))
                    new_rec_data.extend(new_hedr)
                    print(f"  Fixed HEDR: {len(sub_data)}b -> {len(new_hedr)}b, nextID=0x{next_form_id:X}")
                else:
                    new_rec_data.extend(rec_data[sub_pos:sub_pos+8+sub_size])
                
                sub_pos += 8 + sub_size
            
            fixed.extend(rec_header)
            # Update TES4 data size
            new_rec_size = len(new_rec_data)
            fixed[-4:] = struct.pack('<I', new_rec_size)  # fix size at offset 4
            # Actually we already wrote rec_header with old size, let me fix this differently
            # Rewrite: sig(4) + new_size(4) + unknown(4)
            fixed[-8:-4] = struct.pack('<I', new_rec_size)
            fixed.extend(new_rec_data)
            
            print(f"  TES4: header={header_size}b data={new_rec_size}b")
        elif sig == 'PURG':  # GRUP
            group_size = struct.unpack('<I', data[pos+4:pos+8])[0]
            fixed.extend(data[pos:pos+group_size])
        else:
            # Regular record - fix formID and flags
            # Header: sig(4) + size(4) + flags(4) + formID(4) + revision(4) + version(2) + version2(2) = 24 bytes
            
            if pos + 8 + 16 > len(data):
                fixed.extend(data[pos:])
                break
            
            old_form_id = struct.unpack('<I', data[pos+12:pos+16])[0]
            old_flags = struct.unpack('<I', data[pos+8:pos+12])[0]
            
            # Assign new formID
            new_form_id = next_form_id
            next_form_id += 1
            record_count += 1
            
            # Fix flags: only keep valid flags
            # Bit 0 (ESM) = 0, Bit 6 (compressed) = 0, Bit 9 (ESL) = 0
            # For ESP mod: flags = 0
            new_flags = 0
            
            # Keep record type specific flags if needed
            # For now, clear all non-standard flags
            new_flags = old_flags & 0x00000000  # Clear all
            
            # Write fixed record
            sig_bytes = data[pos:pos+4]
            fixed.extend(sig_bytes)
            write_u32(fixed, rec_size)  # size stays same
            write_u32(fixed, new_flags)
            write_u32(fixed, new_form_id)
            fixed.extend(data[pos+16:pos+8+rec_size])  # rest of record data
            
            print(f"  [{sig}] oldID=0x{old_form_id:08X} -> newID=0x{new_form_id:08X} oldFlags=0x{old_flags:08X} -> newFlags=0x{new_flags:08X}")
        
        pos += 8 + rec_size

    # Update HEDR numRecords
    # Find HEDR subrecord in fixed data
    hedr_pos = fixed.find(b'RDEH')
    if hedr_pos >= 0:
        hedr_size = struct.unpack('<I', fixed[hedr_pos+4:hedr_pos+8])[0]
        if hedr_size >= 8:
            # Update numRecords at byte 12 from HEDR start
            fixed[hedr_pos+8+4:hedr_pos+8+8] = struct.pack('<I', record_count)
            # Update nextObjectID
            fixed[hedr_pos+8+8:hedr_pos+8+12] = struct.pack('<I', next_form_id)
            print(f"  Updated HEDR: numRecords={record_count}, nextID=0x{next_form_id:X}")

    # Write fixed file
    outpath = filepath  # overwrite
    with open(outpath, 'wb') as f:
        f.write(bytes(fixed))
    
    print(f"  Written: {len(fixed)} bytes (was {len(data)})")
    return True

# Fix all 4 ESPs
for fname in ['Elsewhyr.esp', 'BlackMarsh.esp', 'BoatTravel.esp', 'NarrativeEngine.esp']:
    fpath = os.path.join(SKYRIM_DATA, fname)
    if os.path.exists(fpath):
        fix_esp(fpath)

print("\nDone fixing ESP files.")
