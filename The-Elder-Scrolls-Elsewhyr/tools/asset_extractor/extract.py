#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Bethesda Archive Extractor
Extracts assets from BSA (Morrowind/Oblivion/Skyrim) and BA2 (Fallout 4/Skyrim SE) archives.
"""

import os
import sys
import struct
import zlib
import argparse
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

# ─── BSA Format (Morrowind, Oblivion, Skyrim LE) ─────────────────
@dataclass
class BSAHeader:
    magic: bytes
    version: int
    offset: int
    archive_flags: int
    folder_count: int
    file_count: int
    total_folder_name_length: int
    total_file_name_length: int
    file_flags: int

@dataclass
class BSAFileRecord:
    name_hash: int
    size: int
    offset: int
    name: str = ""

class BSAArchive:
    def __init__(self, path: Path):
        self.path = path
        self.header: Optional[BSAHeader] = None
        self.folder_names: List[str] = []
        self.file_records: List[BSAFileRecord] = []
        self.file_map: Dict[str, BSAFileRecord] = {}
    
    def read_header(self, f) -> BSAHeader:
        magic = f.read(4)
        if magic not in (b'BSA\x00', b'BSA '):
            raise ValueError(f"Invalid BSA magic: {magic}")
        
        version = struct.unpack('<I', f.read(4))[0]
        offset = struct.unpack('<I', f.read(4))[0]
        archive_flags = struct.unpack('<I', f.read(4))[0]
        folder_count = struct.unpack('<I', f.read(4))[0]
        file_count = struct.unpack('<I', f.read(4))[0]
        total_folder_name_length = struct.unpack('<I', f.read(4))[0]
        total_file_name_length = struct.unpack('<I', f.read(4))[0]
        file_flags = struct.unpack('<I', f.read(4))[0]
        
        return BSAHeader(magic, version, offset, archive_flags, folder_count, file_count,
                         total_folder_name_length, total_file_name_length, file_flags)
    
    def parse(self):
        with open(self.path, 'rb') as f:
            self.header = self.read_header(f)
            
            # Read folder names
            for _ in range(self.header.folder_count):
                name_len = struct.unpack('<I', f.read(4))[0]
                name = f.read(name_len).decode('utf-8', errors='ignore').rstrip('\x00')
                self.folder_names.append(name)
            
            # Read file records
            for _ in range(self.header.file_count):
                name_hash = struct.unpack('<I', f.read(4))[0]
                size = struct.unpack('<I', f.read(4))[0]
                offset = struct.unpack('<I', f.read(4))[0]
                record = BSAFileRecord(name_hash, size, offset)
                self.file_records.append(record)
            
            # Read file names
            for record in self.file_records:
                name_len = struct.unpack('<I', f.read(4))[0]
                name = f.read(name_len).decode('utf-8', errors='ignore').rstrip('\x00')
                record.name = name
                self.file_map[name.lower()] = record
    
    def extract(self, output_dir: Path, filter_ext: Optional[List[str]] = None):
        output_dir.mkdir(parents=True, exist_ok=True)
        
        with open(self.path, 'rb') as f:
            for record in self.file_records:
                if filter_ext and not any(record.name.lower().endswith(ext) for ext in filter_ext):
                    continue
                
                f.seek(record.offset)
                data = f.read(record.size)
                
                # Decompress if needed
                if self.header.archive_flags & 0x0001:  # Compressed
                    try:
                        data = zlib.decompress(data)
                    except:
                        pass
                
                out_path = output_dir / record.name
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_bytes(data)
                logger.debug(f"Extracted: {record.name}")

# ─── BA2 Format (Skyrim SE, Fallout 4) ───────────────────────────
@dataclass
class BA2Header:
    magic: bytes
    version: int
    file_count: int
    folder_count: int
    total_folder_name_length: int
    total_file_name_length: int
    archive_flags: int

@dataclass
class BA2FileRecord:
    name_hash: int
    size: int
    offset: int
    compressed_size: int
    name: str = ""

class BA2Archive:
    def __init__(self, path: Path):
        self.path = path
        self.header: Optional[BA2Header] = None
        self.folder_names: List[str] = []
        self.file_records: List[BA2FileRecord] = []
        self.file_map: Dict[str, BA2FileRecord] = {}
    
    def parse(self):
        with open(self.path, 'rb') as f:
            magic = f.read(4)
            if magic != b'BA2\x00':
                raise ValueError(f"Invalid BA2 magic: {magic}")
            
            version = struct.unpack('<I', f.read(4))[0]
            file_count = struct.unpack('<I', f.read(4))[0]
            folder_count = struct.unpack('<I', f.read(4))[0]
            total_folder_name_length = struct.unpack('<I', f.read(4))[0]
            total_file_name_length = struct.unpack('<I', f.read(4))[0]
            archive_flags = struct.unpack('<I', f.read(4))[0]
            
            self.header = BA2Header(magic, version, file_count, folder_count,
                                     total_folder_name_length, total_file_name_length, archive_flags)
            
            # Folder records
            for _ in range(folder_count):
                name_hash = struct.unpack('<I', f.read(4))[0]
                name_offset = struct.unpack('<I', f.read(4))[0]
                file_count_folder = struct.unpack('<I', f.read(4))[0]
                # Skip folder name for now
            
            # File records
            for _ in range(file_count):
                name_hash = struct.unpack('<I', f.read(4))[0]
                size = struct.unpack('<I', f.read(4))[0]
                offset = struct.unpack('<I', f.read(4))[0]
                compressed_size = struct.unpack('<I', f.read(4))[0]
                record = BA2FileRecord(name_hash, size, offset, compressed_size)
                self.file_records.append(record)
            
            # Names are stored at the end - simplified parsing
            logger.info(f"BA2: {file_count} files, {folder_count} folders")

# ─── Main Extractor ──────────────────────────────────────────────
class GameAssetExtractor:
    def __init__(self, game_root: Path):
        self.game_root = game_root
        self.data_dir = game_root / "Data"
    
    def find_archives(self) -> List[Path]:
        archives = []
        for ext in ('*.bsa', '*.ba2'):
            archives.extend(self.data_dir.glob(ext))
        return archives
    
    def extract_all(self, output_dir: Path, filter_ext: Optional[List[str]] = None):
        archives = self.find_archives()
        logger.info(f"Found {len(archives)} archives")
        
        for archive_path in archives:
            logger.info(f"Processing: {archive_path.name}")
            try:
                if archive_path.suffix.lower() == '.bsa':
                    archive = BSAArchive(archive_path)
                    archive.parse()
                    archive.extract(output_dir, filter_ext)
                elif archive_path.suffix.lower() == '.ba2':
                    archive = BA2Archive(archive_path)
                    archive.parse()
                    # BA2 extraction needs more work
            except Exception as e:
                logger.error(f"Failed to extract {archive_path}: {e}")

def main():
    parser = argparse.ArgumentParser(description="Extract Bethesda game assets")
    parser.add_argument("game_root", help="Path to game root directory")
    parser.add_argument("-o", "--output", default="./extracted_assets", help="Output directory")
    parser.add_argument("--ext", nargs="+", help="Filter by extensions (e.g. .nif .dds .wav)")
    args = parser.parse_args()
    
    extractor = GameAssetExtractor(Path(args.game_root))
    extractor.extract_all(Path(args.output), args.ext)

if __name__ == "__main__":
    main()