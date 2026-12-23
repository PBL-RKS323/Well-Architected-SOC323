# Setup DC dan SOC Client

Tanggal: 18 Desember 2026, 11.52-12.05 WIB. Bahan logbook dan backlog.

## Terbukti

- DC WS1-DC, domain ws1.local, SSH key-only administrator. Client SOC-CLIENT-01 domain-joined, SSH key-only socadmin, IP Tailscale baru 100.119.109.31.
- Backup semua GPO sebelum perubahan: C:\SOC323-Backup\GPO-20261218-115318 di DC, termasuk laporan HTML dan XML SOC323-Baseline.
- GPO SOC323-Baseline terlink OU SOC323, terapply di client. Isi awal: firewall domain dan standard, PowerShell module, script block, transcription logging, LimitBlankPasswordUse.
- Ditambah ke GPO: ProcessCreationIncludeCmdLine_Enabled=1, LmCompatibilityLevel=5, RestrictAnonymous=1, ukuran log Security 512 MB dan System 128 MB.
- Audit policy DC dan client: Logon, Process Creation, Account Lockout, User Account Management, Security Group Management Success and Failure. DC ditambah Directory Service Changes.
- Keyboard DC dan client ENG US, en-US, 0409:00000409.
- Adapter diganti nama jujur zona: DC Z05-DC 192.168.50.10/27, client Z02-Client 192.168.20.10/25. Bukan VLAN.
- Rute zona spesifik dipasang di DC dan client lewat gateway zona masing-masing, 192.168.50.1 dan 192.168.20.1.
- DNS DC dibersihkan: record A WS1-DC hanya 192.168.50.10 dan 100.93.202.11, record NAT 192.168.104.128 dihapus, registrasi DNS adapter NAT dimatikan.
- Wazuh agent client diinstall ulang versi 4.14.9, nama client-vlan20, manager 100.99.37.48 port 1514 TCP, WazuhSvc Running Automatic. Agent DC dc-vlan50 juga Running Automatic.
- analyst1 aktif, tidak terkunci. Password tidak direset.

## Belum terbukti, jujur

- s1 dan r1 offline saat setup, laptop host mati. Agent DC dan client belum terhubung ke manager, log agent timeout ke 100.99.37.48:1514. Koneksi dibuktikan ulang saat s1 hidup.
- Jalur client ke DC lewat zona timeout karena r1 offline. Domain tetap jalan lewat Tailscale, nltest menemukan DC. gpupdate gagal name resolution lewat zona, registry GPO baru belum terapply di client sampai r1 hidup.
- ISO Windows dan autounattend di client harus dicabut dari VMware, Connect at power on dimatikan. Itu sisi host, belum terverifikasi dari SSH.
- Snapshot baru client dan DC diambil sesudah login console terbukti dan s1/r1 hidup. Jangan update Windows client sebelum milestone tanpa snapshot.

## Langkah berikutnya

1. Hidupkan laptop Ihsan, r1 dan s1.
2. Dari client uji DC 192.168.50.10 port 53, 88, 389, 445, lalu gpupdate.
3. Cek agent DC dan client Active di dashboard Wazuh.
4. Cabut ISO, snapshot, catat di logbook.
