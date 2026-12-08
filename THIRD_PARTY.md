# Third-party notices and release review

## English

- **SDL2 2.32.10** — zlib license. Exact license in `_moteur/SDL2_LICENSE_2.32.10.txt`. Upstream: https://github.com/libsdl-org/SDL/tree/release-2.32.10 . The publisher verifies and includes this license in the player ZIP.
- **MAME hardware references** — attribution and BSD-3-Clause notice in `_moteur/LICENSE_REFERENCE.txt`; references in `_moteur/SOURCES_GRAPHIQUES.txt`.
- **librashader 0.11.2** — MPL-2.0. Upstream: https://github.com/SnowflakePowered/librashader/tree/librashader-v0.11.2 . The publisher obtains the pinned runtime and retains notices present in the official archive. Review MPL source-availability obligations before binary distribution.
- **Libretro Slang shaders** — https://github.com/libretro/slang-shaders . Individual shader authors and license notices apply. The publisher retains adapted single-pass sources, upstream multipass source/dependencies and commit manifests. Verify the licenses of every bundled shader and its dependencies; the source bundle does not supply their downloaded code.
- **Python 3.14.9** — https://www.python.org/downloads/release/python-3149/ . Embedded runtime and its supplied license are collected by the publisher.
- **Compiler runtime DLLs** — any non-system dependencies found by the publication tool are collected from the actual compiler/runtime; inspect `publication_logs/dll_imports.json` and confirm notices and any corresponding source requirements before redistribution.

Original game code/assets are not licensed by these third-party notices. The statically translated game executable and any derived code require a separate redistribution-rights review. No blanket project-wide license is asserted here. Do not treat successful publication tests as permission to release proprietary code.

## Français — Notices tierces et vérification avant diffusion

- **SDL2 2.32.10** — licence zlib. Licence exacte dans `_moteur/SDL2_LICENSE_2.32.10.txt`. Source amont : https://github.com/libsdl-org/SDL/tree/release-2.32.10 . L'outil vérifie et inclut cette licence dans le ZIP joueur.
- **Références matérielles MAME** — crédits et notice BSD-3-Clause dans `_moteur/LICENSE_REFERENCE.txt` ; références dans `_moteur/SOURCES_GRAPHIQUES.txt`.
- **librashader 0.11.2** — MPL-2.0. Source amont : https://github.com/SnowflakePowered/librashader/tree/librashader-v0.11.2 . L'outil récupère le runtime à la version fixée et conserve les notices présentes dans l'archive officielle. Vérifier les obligations de disponibilité du code source prévues par la MPL avant distribution binaire.
- **Shaders Slang Libretro** — https://github.com/libretro/slang-shaders . Les notices et licences propres à chaque auteur s'appliquent. L'outil conserve les sources adaptées monopasses, les sources et dépendances amont multipasses ainsi que les manifestes de révision. Vérifier les licences de chaque shader fourni et de ses dépendances ; le paquet source n'inclut pas leur code téléchargé.
- **Python 3.14.9** — https://www.python.org/downloads/release/python-3149/ . Le runtime embarqué et sa licence fournie sont collectés par l'outil.
- **DLL du runtime du compilateur** — les dépendances non système identifiées sont collectées depuis le compilateur/runtime réellement utilisé ; inspecter `publication_logs/dll_imports.json` et vérifier les notices et éventuelles obligations de fourniture du code source avant redistribution.

Ces notices tierces ne confèrent aucune licence sur le code et les données du jeu original. L'exécutable du jeu traduit statiquement et les éventuels codes dérivés nécessitent une vérification distincte des droits de redistribution. Aucune licence globale du projet n'est affirmée ici. La réussite des tests de publication ne constitue pas une autorisation de diffuser du code propriétaire. Les textes de licence originaux restent inchangés.
