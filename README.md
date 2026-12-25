# ArcadeShift — Sistema & Tema Customizado para R36S (640×480)

**ArcadeShift** é um pacote completo de interface, tema EmulationStation (`640×480` 4:3), detector automático de cartões **TF-1 / TF-2**, configuração otimizada de **PSP (PPSSPP)** e mapeamento de botões extraído diretamente por engenharia reversa do arquivo **`Backup R36S.img`** do projeto.

---

## Descoberta Técnica Importante (Engenharia Reversa do `Backup R36S.img`)

Ao inspecionar o arquivo **`Backup R36S.img`** (14,8 GB, partição FAT32 com serial `9619-D2C5`), descobrimos detalhes fundamentais sobre o hardware e o firmware original:

- **Firmware original no backup:** **iCube / `cubegm`** (`vmlinux.uImage`, `avp.uImage`, `dtb.bin`, `rkgame`, `UI_Res.cpd`, `resource.cpd`, `joystick.cpd`, `setting.xml`, `allfiles.lst`).
- **Arquitetura dos núcleos (`libemu_stella.so`):** **`ELF 32-bit LSB shared object, MIPS, MIPS32 rel2`** (clone R36SX / R36HD baseado em chip **Hichip MIPS**, e **não** Rockchip RK3326 ARM64 do R36S original).
- **Consequência prática:**
  - **ArkOS** (ARM64 para RK3326) **não inicializa** diretamente em clones Hichip MIPS32 — mas este repositório entrega:
    1. **Tema & Scripts completos para ArkOS / dArkOS (R36S original RK3326 ARM64)** com **PPSSPP/PSP nativo** e **hotplug TF-1 / TF-2**.
    2. **Arquivos originais extraídos do backup** (`configs/cubegm_backup/`), incluindo `setting.xml`, `0000_0000.keymap`, `core_config.xml` e o resumo completo dos **40.818 jogos**.
    3. **Script conversor (`scripts/sync_catalog.py`)** que transforma o `allfiles.lst` do backup em `gamelist.xml` compatíveis com EmulationStation/ArkOS.
  - **Emulador de PSP (PPSSPP):** Roda nativamente no **R36S original (RK3326 ARM64)** com as configurações otimizadas em `configs/ppsspp/`. Clones MIPS32 não têm potência suficiente para PPSSPP em velocidade jogável.

---

## Catálogo de Jogos Encontrado no Backup (`40.818` títulos)

| Plataforma | Quantidade | Exemplo |
| --- | ---: | --- |
| **MAME / Arcade** | 28.203 | KOF 97 |
| **FC (NES)** | 4.763 | Mario Is Missing |
| **SFC (SNES)** | 4.273 | Super Mario World (USA) |
| **GBA** | 1.875 | Teenage Mutant Ninja Turtle 1 |
| **MD (Mega Drive)** | 672 | Island adventure |
| **PCE (PC Engine)** | 380 | Ninja Gaiden |
| **GB** | 192 | Rockman 1 |
| **GBC** | 149 | Super King Kong 1 |
| **SMS (Master System)** | 93 | Asur |
| **GG (Game Gear)** | 89 | Adventures of Batman & Robin |
| **WSC** | 61 | Final Fantasy |
| **NGPC** | 39 | Metal Slug-1st Mission |
| **PS (PlayStation 1)** | 20 | Tekken 3 |
| **ATARI** | 9 | Frankenstein's Monster |

---

## Mapeamento Padrão de Botões (Extraído de `KeyMapping.png` & `setting.xml`)

| Botão / Combinação | Função |
| --- | --- |
| **D-Pad** | Escolher / Rolar lista de consoles e jogos (mostra imagens/capas ao descer) |
| **A** | Entrar / Confirmar (`ENTER`) |
| **B** | Voltar (`RETURN`) |
| **X** | Favoritar (`FAVORITE`) |
| **Y** | Pesquisar (`SEARCH`) |
| **L1 / R1** | Alternar plataforma / página |
| **SELECT + START** | Menu do emulador (`gamemenuhotkey`) |
| **FN + A** | Quick Save (`quicksavehotkey`) |
| **FN + B** | Quick Load (`quickloadhotkey`) |
| **FN + START** | Captura de tela (`quicksnaphotkey`) |
| **R1 + START** | Cheats / Busca na memória (`memorysearchhotkey`) |

---

## Detector Automático de Cartão TF-1 / TF-2

O sistema inclui detecção automática via `udev` (`scripts/udev/99-arcadeshift-tf2.rules`) + `scripts/tf2_autodect.sh` + `scripts/tf2_inject_es.py`:

- Detecta automaticamente um segundo cartão microSD inserido no slot **TF-2** (`/dev/mmcblk1p1` ou `/dev/mmcblk1`) em `FAT32`, `exFAT`, `EXT4` ou `NTFS`.
- Monta em `/roms2` e gera automaticamente `/roms2/gamelist.xml` com capas da pasta `images/`.
- Injeta `<system name="tf2">` no `es_systems.cfg` para abrir **imediatamente como um novo emulador na lista**, com arte dedicada (`theme/_inc/assets/tf2.png`).
- Ao remover o cartão TF-2, remove a entrada limpa automaticamente.

---

## Estrutura do Repositório

```text
ArcadeShift/
├── theme/                 # Tema EmulationStation 640×480 (ArkOS / dArkOS)
├── scripts/               # Instalador ArkOS, detector TF-1/TF-2 e conversor de catálogo
├── configs/
│   ├── r36s_arkos/        # es_input.cfg, retroarch.cfg e snippet TF-2
│   ├── ppsspp/            # ppsspp.ini e controls.ini otimizados para RK3326
│   └── cubegm_backup/     # Arquivos originais extraídos do Backup R36S.img
└── preview/               # Simulador interativo 640×480 + screenshots + vídeo MP4
```

## Como Instalar no R36S (ArkOS)

```bash
git clone https://github.com/Pedro21062014/ArcadeShift.git
cd ArcadeShift
sudo bash scripts/install_arkos.sh
```

Para converter o `allfiles.lst` do seu backup em listas `gamelist.xml` do EmulationStation:

```bash
python3 scripts/sync_catalog.py --input /caminho/para/cubegm/allfiles.lst --output /roms
```
