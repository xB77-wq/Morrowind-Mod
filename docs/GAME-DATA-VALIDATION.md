# Game-data backup validation

December 11, 2026. Independently streamed the supplied ZIP and decoded its nested 7z using libarchive. All eleven BSA segments were read in order, and the resulting SHA-256 and header were validated. The public repository contains no original game binaries.

| File | Bytes | SHA-256 |
|---|---:|---|
| Morrowind_game_files.zip | | e289e1f47178c7b305211069c97ac36a3e7c02c8c26ad85d86737e1f59c979f3 |
| Morrowind.esm | 79837557 | 5c3c8c2cbd20e25901b59b3ece33d36b7ef0e3d60ad8d11828bcc61a5ead1647 |
| Morrowind.bsa | 310459500 | 3dcd5e6bfa08245521a53374bf733ee5c920df49103898a15aa31144ad64cf48 |

BSA header: format 256, directory size 490680 bytes, 11090 indexed entries. ESM starts with TES3. This establishes backup integrity against the supplied copy, not authenticity against an official distribution or validation of each indexed file. The GitHub 7-Zip importer and OpenMW runtime have not been executed. Tribunal and Bloodmoon are absent. Private release and environment credentials still require setup by repository owner.
