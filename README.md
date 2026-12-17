# Run and Gun Recomp

## Run and Gun Recomp v1.1.0

Native Linux and Windows x64 builds. Includes controller and menu improvements, CRT profiles and automatic cursor hiding outside the menu. Use Esc or Start + Select for the menu.

Extract into a writable folder. Supply your own **rungun.zip** in `roms/`. No ROMs or BIOS included.

* Linux x64 requires SDL 3.2+, Python 3.10+, flock, ALSA and X11 or Wayland. Run `Jouer.sh`.
* Windows x64 runs `RunAndGun.exe`.
* RecompLauncher uses the included recomplauncher.json. Selected ZIPs are copied to roms/ on first use. Move existing copies aside before changing them.
* Quiver Launcher users can add https://github.com/lovemakerz/Run-And-Gun-Recomp manually and select the program above if prompted.

[Downloads](https://github.com/lovemakerz/Run-And-Gun-Recomp/releases/latest)

## Previous Windows release (1.0.0)

Assisted by IA ( ChatGPT )

**Version 1.0.0 — Recompiled by LoVeMaKeRz**

[Français](#français) · [English](#english) · [Build / Compilation](#building-from-source)

## English

An unofficial Windows x64 recompilation project for Konami's 1993 arcade basketball game **Run and Gun**, based on the Europe AA (1993-10-08) revision. The release uses the V104 engine with static Motorola 68000/Z80 translation and an independent hardware/rendering layer. It does not include original ROMs or a BIOS download.

### Features

- 4:3 original aspect ratio or automatic 16:9 gameplay with adapted HUD and replay layout.
- Native x1, x2 and HD x3 internal rendering; higher-resolution terrain and sprite sampling.
- Vulkan CRT rendering with 11 classic effects and five multipass Libretro presets through librashader, including EasyMode and CRT Guest Advanced HD.
- Four graphics presets: **16:9 Original style** (default), 16:9 HD, 4:3 Original style and 4:3 HD. Custom settings are identified automatically.
- Live graphics preview while paused, VSync controls and optional multipass output resolution limits.
- English/French menu with automatic Windows UI language detection; keyboard, mouse and SDL2 controller remapping with XInput fallback.
- Original arcade service menu and local EEPROM; portable settings and saves.
- V104 CPU/GPU overlap optimization and generic x86-64/SSE2 baseline with optional SSSE3/AVX2 pixel conversion.
- No routine session reports: temporary logs are removed after normal exit. Crash reports, manual F6 captures and requested performance benchmarks remain local.

## Screenshots / Captures d'écran

| 16:9 Original Style | 16:9 HD Style |
|:---:|:---:|
| ![Original Style](images/RNG_Original_Style.png) | ![HD Style](images/RNG_HD_Style.png) |

### Play (Windows 10/11 x64)

1. Obtain the validated Windows player ZIP from the release assets (not the source ZIP).
2. Extract the entire archive to a writable folder.
3. Place your legally obtained **`rungun.zip`** (MAME set `Run and Gun (ver EAA 1993 10.8)`, Europe AA) in `roms/`. Do not extract it. No external BIOS, `konamigx.zip` or `rungun2.zip` is required. See the [player guide](PLAYER_GUIDE.txt) for exact ROM checksums.
4. Double-click **RunAndGun.exe**. No compiler, separate Python installation or shader download is needed by players. A current Vulkan-capable graphics driver is recommended.

Default keyboard: arrows to move, Z/X/C for action buttons, 5 for credits and Enter for Start. Open the menu with **Esc** or **START + SELECT** on a controller. You can configure inputs in Controls. The pointer is hidden during play.

If the HD preset is demanding, use Original style, or adjust the multipass output limit independently of internal resolution. Preserve `saves/` when updating. For support, run `Diagnostic_Performance.exe` only when needed. Nothing is uploaded automatically. Review reports before sharing them; F6 captures may contain game imagery and runtime state. A forced termination of the launcher itself may leave raw local logs for recovery.

### Building from source

The source package is also a graphical Windows publishing tool. A build requires a legally obtained exact 14-member ROM set; the publisher does not ship it. The player loader accepts larger archives if the required members are present at the ZIP root; the current build auditor requires the exact inventory.

**Build prerequisites (developer only):** Windows x64, MSYS2 UCRT64 with GCC/MinGW-w64, Python, glslang or glslangValidator, Vulkan headers, objdump, network access for missing dependencies, and a Vulkan-capable GPU/driver for the final graphical tests. The tool detects an existing UCRT64 installation; `RUNGUN_MSYS2_ROOT` can point at a custom MSYS2 installation. See https://www.msys2.org/ for installing and maintaining MSYS2. In the UCRT64 shell, the corresponding package families are `mingw-w64-ucrt-x86_64-gcc`, `mingw-w64-ucrt-x86_64-python`, `mingw-w64-ucrt-x86_64-glslang`, `mingw-w64-ucrt-x86_64-vulkan-headers` and `mingw-w64-ucrt-x86_64-binutils`.

- Run **PUBLIER.vbs** from the source directory. Select the ROM folder if auto-detection fails. Click Create user ZIP.
- The tool translates the local ROM, compiles the CPU and host, collects the 16 shader presets and required runtimes, executes the CPU and BIOS audit and tests the actual packaged player with both Vulkan paths. Failed checks block publication.
- The resulting player ZIP and SHA-256 are in `PUBLICATION/`. The private **Tester le jeu** copy is for local testing only.
- Do not commit the generated executable, translated ROM-derived C files, extracted assets, ROM archives, personal saves, caches or private test folders to the source repository.

Optional developer tests from `_moteur/`: `python -m unittest discover -s tests`. Set `RG_TEST_ROMS` to the directory containing the exact `rungun.zip` to enable ROM-dependent checks. Some focused tests use GCC/Clang when available. Tests do not require a physical controller, and mocked Vulkan tests are not a substitute for the Windows graphical validation. The publisher separately runs the actual engine audit before packaging.

#### Source layout

| Path | Purpose |
| --- | --- |
| `PUBLIER.vbs` | Graphical publishing entry point |
| `_moteur/native_v098.py` | Static CPU translation |
| `_moteur/live_v098.c` | V104 runtime, input, menus and host loop |
| `_moteur/crt_vulkan_v087.h`, `_moteur/multipass_v087.h` | Vulkan shaders and GPU synchronization |
| `_moteur/player_v100.py` | Portable player bootstrap and diagnostic retention |
| `_moteur/publish_v100.py` | Validated distribution builder |
| `_moteur/tests/` | Regression tests and command fixtures |

Internal file names retain their historical versions because they are active dependencies, not obsolete builds. The title of the engine may still display V0.0.104; the package and launcher are version 1.0.0.

### Validation and known limitations

- V104 was reported fluid by the project owner on a Ryzen 7 5800H / Radeon RX 6600M system, following previous testing on a Ryzen 7 9800X3D / RTX 3090 system. This is not a universal performance guarantee.
- The 1.0.0 source package passed 74 automated tests including ROM-dependent checks. The core rendering/CPU code is unchanged from V104. The earlier CPU audits cover many gameplay/BIOS paths, not all possible dynamic destinations. A rare untranslated CPU path may still stop the game safely.
- The complete Windows 1.0.0 build and physical controller tests must still be validated on the publisher's machine. No native Linux build is supplied. Proton/Steam Deck compatibility is experimental and unverified.
- Shader downloads can resolve a different upstream revision if no previous verified cache is present; the selected files and revision are recorded by the publisher. Review the release asset before distributing.

### Licensing and attribution

Run and Gun is a Konami game. This is an independent fan project, not endorsed by Konami. Original ROM files are not included. Hardware reference attribution is provided in `_moteur/LICENSE_REFERENCE.txt` and `_moteur/SOURCES_GRAPHIQUES.txt`. SDL2, librashader, Python and Libretro shaders retain their own licenses; see [THIRD_PARTY.md](THIRD_PARTY.md).

No new project-wide open-source license has been assigned by this packaging step. Review and approve the project's own licensing and third-party obligations before making the repository public. In particular, the compiled engine contains static translations of original game code; absence of ROM archives does not by itself establish the right to redistribute that executable. A successful build/audit is technical validation only, not legal clearance.

---

## Français

Projet non officiel de recompilation Windows x64 de **Run and Gun**, jeu de basket arcade de Konami sorti en 1993, basé sur la révision Europe AA (1993-10-08). Cette version utilise le moteur V104, une traduction statique des processeurs Motorola 68000/Z80 et une couche matérielle et graphique indépendante. Aucune ROM originale ni téléchargement de BIOS n'est fourni.

### Fonctionnalités

- Format 4:3 original ou 16:9 automatique en match, avec HUD et replays adaptés.
- Rendu interne natif x1, x2 et HD x3 : échantillonnage plus précis du terrain et des sprites.
- Rendu CRT Vulkan : 11 effets classiques et cinq presets Libretro multipasses via librashader, dont EasyMode et CRT Guest Advanced HD.
- Quatre presets graphiques : **16:9 Original style** (par défaut), 16:9 HD, 4:3 Original style et 4:3 HD. Les réglages personnalisés sont signalés par Custom.
- Aperçu graphique en direct pendant la pause, VSync configurable et limite facultative de résolution de sortie des shaders multipasses.
- Menu français/anglais avec détection automatique de la langue d'affichage de Windows ; clavier, souris et manettes SDL2 configurables, avec XInput en secours.
- Mode service arcade original et EEPROM locale ; réglages et sauvegardes portables.
- Optimisation V104 du traitement simultané CPU/GPU ; base x86-64/SSE2, conversion des pixels SSSE3/AVX2 facultative selon le processeur.
- Aucun rapport systématique après une partie : les logs temporaires sont supprimés après une fermeture normale. Les rapports de crash, captures F6 volontaires et diagnostics de performances demandés restent locaux.

### Jouer (Windows 10/11 x64)

1. Récupérer le ZIP joueur Windows validé depuis les fichiers de la release (pas le ZIP source).
2. Décompresser toute l'archive dans un dossier accessible en écriture.
3. Placer son propre **`rungun.zip`** obtenu légalement (set MAME `Run and Gun (ver EAA 1993 10.8)`, Europe AA) dans `roms/`. Ne pas le décompresser. Aucun BIOS externe, `konamigx.zip` ni `rungun2.zip` requis. Consulter la [notice joueur](PLAYER_GUIDE.txt) pour les sommes de contrôle exactes.
4. Double-cliquer sur **RunAndGun.exe**. Le joueur n'a besoin ni d'un compilateur, ni d'une installation séparée de Python, ni d'un téléchargement de shaders. Un pilote graphique compatible Vulkan et à jour est recommandé.

Clavier par défaut : flèches pour les déplacements, Z/X/C pour les actions, 5 pour les crédits et Entrée pour Start. Ouvrir le menu avec **Échap** ou **START + SELECT** à la manette. Les commandes sont configurables dans Contrôles. Le curseur est masqué pendant le jeu.

Si le preset HD est trop gourmand, choisir Original style ou ajuster la limite de sortie multipasse indépendamment de la résolution interne. Conserver `saves/` lors des mises à jour. Pour l'assistance, lancer `Diagnostic_Performance.exe` uniquement si nécessaire. Rien n'est envoyé automatiquement. Vérifier les rapports avant de les partager : les captures F6 peuvent contenir des images et l'état du moteur. Un arrêt forcé du lanceur lui-même peut laisser des logs bruts locaux à des fins de récupération.

### Compiler depuis les sources

Le paquet source constitue également un outil graphique de publication Windows. La compilation nécessite le set exact de 14 fichiers ROM obtenus légalement ; l'outil ne les fournit pas. Le lanceur joueur accepte les archives plus grandes si les fichiers requis sont à la racine du ZIP ; l'audit de compilation exige actuellement l'inventaire exact.

**Prérequis de compilation (développeur uniquement) :** Windows x64, MSYS2 UCRT64 avec GCC/MinGW-w64, Python, glslang ou glslangValidator, en-têtes Vulkan, objdump, connexion Internet pour les dépendances manquantes, GPU et pilote Vulkan pour les tests graphiques finaux. L'outil détecte une installation UCRT64 existante ; `RUNGUN_MSYS2_ROOT` permet d'indiquer une installation MSYS2 personnalisée. Voir https://www.msys2.org/ pour l'installation et la maintenance. Dans le terminal UCRT64, les familles de paquets correspondantes sont `mingw-w64-ucrt-x86_64-gcc`, `mingw-w64-ucrt-x86_64-python`, `mingw-w64-ucrt-x86_64-glslang`, `mingw-w64-ucrt-x86_64-vulkan-headers` et `mingw-w64-ucrt-x86_64-binutils`.

- Lancer **PUBLIER.vbs** depuis le dossier source. Choisir le dossier ROM si la détection automatique échoue. Cliquer sur CRÉER LE ZIP UTILISATEUR.
- L'outil traduit la ROM locale, compile les CPU et le moteur hôte, rassemble les 16 shaders et les runtimes requis, exécute l'audit CPU/BIOS et teste le véritable paquet joueur avec les deux chemins Vulkan. Tout échec de validation bloque la publication.
- Le ZIP joueur et son SHA-256 sont dans `PUBLICATION/`. La copie privée **Tester le jeu** est réservée aux essais locaux.
- Ne pas ajouter au dépôt les exécutables générés, fichiers C traduits issus de ROM, données extraites, archives ROM, sauvegardes personnelles, caches ni dossiers de test privés.

Tests développeur facultatifs depuis `_moteur/` : `python -m unittest discover -s tests`. Définir `RG_TEST_ROMS` sur le dossier contenant le `rungun.zip` exact pour activer les tests dépendant des ROM. Certains tests ciblés utilisent GCC/Clang s'ils sont disponibles. Les tests ne nécessitent pas de manette physique et les simulations Vulkan ne remplacent pas la validation graphique Windows. L'outil de publication exécute séparément l'audit réel du moteur avant l'emballage.

#### Organisation des sources

| Chemin | Rôle |
| --- | --- |
| `PUBLIER.vbs` | Entrée de l'outil graphique de publication |
| `_moteur/native_v098.py` | Traduction statique CPU |
| `_moteur/live_v098.c` | Moteur V104, entrées, menus et boucle hôte |
| `_moteur/crt_vulkan_v087.h`, `_moteur/multipass_v087.h` | Shaders Vulkan et synchronisation GPU |
| `_moteur/player_v100.py` | Lanceur portable et conservation des diagnostics |
| `_moteur/publish_v100.py` | Fabrication et validation de la distribution |
| `_moteur/tests/` | Tests de non-régression et séquences de commandes |

Les noms internes conservent leurs numéros historiques car ce sont des dépendances actives, pas d'anciennes builds. Le titre du moteur peut encore afficher V0.0.104 ; le paquet et le lanceur sont en version 1.0.0.

### Validation et limites connues

- Le propriétaire du projet a constaté la fluidité de la V104 sur Ryzen 7 5800H / Radeon RX 6600M, après les essais précédents sur Ryzen 7 9800X3D / RTX 3090. Cela ne garantit pas les performances sur toutes les configurations.
- Le paquet source 1.0.0 a passé 74 tests automatisés, dont des contrôles dépendant des ROM. Le code CPU et graphique central reste celui de la V104. Les précédents audits couvrent de nombreux parcours de jeu/BIOS, mais pas toutes les destinations dynamiques possibles. Une rare routine CPU non traduite peut encore provoquer un arrêt sécurisé.
- La compilation Windows complète de la 1.0.0 et les tests physiques de manettes restent à valider sur le PC de publication. Aucune version Linux native n'est fournie. Proton/Steam Deck reste expérimental et non validé.
- En l'absence de cache vérifié, les téléchargements de shaders peuvent récupérer une autre révision amont ; les fichiers choisis et leur révision sont enregistrés par l'outil. Vérifier la distribution avant de la diffuser.

### Licences et crédits

Run and Gun est un jeu de Konami. Ce projet de fans indépendant n'est pas approuvé par Konami. Les ROM originales ne sont pas incluses. Les références matérielles et leurs crédits figurent dans `_moteur/LICENSE_REFERENCE.txt` et `_moteur/SOURCES_GRAPHIQUES.txt`. SDL2, librashader, Python et les shaders Libretro conservent leurs propres licences ; voir [THIRD_PARTY.md](THIRD_PARTY.md).

Aucune nouvelle licence open source globale n'a été attribuée au projet lors de cette préparation. Vérifier et approuver la licence du projet et les obligations envers les tiers avant de rendre le dépôt public. L'exécutable compilé contient notamment des traductions statiques du code original du jeu ; l'absence d'archives ROM ne suffit pas à établir le droit de le redistribuer. Une compilation ou un audit réussi constitue une validation technique, pas une autorisation juridique.
