# Virtual Network Editor

[Bahasa Indonesia](README.md)

`Virtual_Network_Editor__VMware.bin` is an exported VMware Virtual Network Editor configuration. It holds the seven subnet zones Z01-DMZ to Z07-DB-Backup.

SHA256: `47c5b982ad22bb32b15ca7f9226d4181c57cd5ce80d6e81ff39ce111a10f1430`

## Import

1. Open Virtual Network Editor as administrator.
2. Click Import and select this `.bin` file.
3. Check each zone name, subnet, and mask.
4. Check every VM still uses the right VMnet.
5. Only then click Apply or OK.

## Warning

Do not Apply right away. Check the masks in the export against the zone design, especially Z03-SOC, Z05-DC, and Z07-DB-Backup. Import can overwrite existing VMnet settings. Export your current configuration first as a backup.
