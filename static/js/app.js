// Script ditaruh di file terpisah (bukan inline) agar sesuai Content-Security-Policy.

// ---------------------------------------------------------------------------------------------
// VALIDASI SISI KLIEN (lapis 1)
// Form memakai atribut novalidate agar gelembung bawaan browser (bahasa Inggris, tampilan beda tiap
// browser) tidak muncul. Penggantinya fungsi di bawah: dijalankan sebelum form dikirim, membaca aturan
// dari atribut HTML yang dibuat WTForms (required, minlength, maxlength, min, max, type="email") dan
// atribut tambahan dari forms/*.py (data-pola, data-sama-dengan, data-maks-byte). Pesan tampil di bawah
// kolom dengan gaya yang sama dengan pesan dari server.
// Validasi server (WTForms di folder forms/) tetap berjalan sebagai lapis 2, karena validasi browser
// bisa dilewati (JavaScript dimatikan, request dikirim langsung lewat curl / Burp Suite).
// ---------------------------------------------------------------------------------------------
function pesanValidasi(input) {
    input.setCustomValidity("");
    const nilai = (input.value || "").trim();

    // Aturan tambahan yang tidak punya padanan atribut HTML standar
    if (nilai && input.dataset.pola) {
        const dicek = input.dataset.polaTanpaSpasi !== undefined ? nilai.replace(/[\s-]/g, "") : nilai;
        if (!new RegExp(input.dataset.pola).test(dicek)) {
            input.setCustomValidity(input.dataset.polaPesan || "Format tidak valid.");
        }
    }
    if (input.dataset.samaDengan) {
        const asal = input.form.elements.namedItem(input.dataset.samaDengan);
        if (asal && input.value && input.value !== asal.value) {
            input.setCustomValidity(input.dataset.samaPesan || "Isian tidak cocok.");
        }
    }
    if (input.type === "file" && input.dataset.maksByte && input.files.length) {
        if (input.files[0].size > parseInt(input.dataset.maksByte, 10)) {
            input.setCustomValidity("Ukuran file terlalu besar (maksimal 2 MB).");
        }
    }

    const v = input.validity;
    if (v.valid) {
        return "";
    }
    if (v.valueMissing) {
        if (input.type === "checkbox") { return "Bagian ini wajib dicentang."; }
        if (input.type === "radio") { return "Pilih salah satu."; }
        if (input.type === "file") { return "Pilih file terlebih dahulu."; }
        return "Kolom ini wajib diisi.";
    }
    if (v.customError) { return input.validationMessage; }
    if (v.typeMismatch) { return "Format email tidak valid."; }
    if (v.tooShort) { return "Minimal " + input.minLength + " karakter (sekarang " + input.value.length + ")."; }
    if (v.tooLong) { return "Maksimal " + input.maxLength + " karakter."; }
    if (v.badInput) { return "Harus berupa angka."; }
    if (v.rangeUnderflow) { return "Nilai minimal " + input.min + "."; }
    if (v.rangeOverflow) { return "Nilai maksimal " + input.max + "."; }
    return "Isian tidak valid.";
}

function tampilkanPesanKlien(input, pesan) {
    // Radio: satu pesan per grup, ditaruh di akhir kelompok pilihan
    const jangkar = input.type === "radio"
        ? (input.closest("label") || input).parentElement
        : (input.closest(".relative") || input.closest("label") || input);
    const lama = jangkar.parentElement.querySelector('[data-galat-klien="' + input.name + '"]');
    if (lama) { lama.remove(); }
    input.toggleAttribute("aria-invalid", Boolean(pesan));
    input.classList.toggle("border-coral", Boolean(pesan));
    if (!pesan) { return; }
    const span = document.createElement("span");
    span.className = "text-coral text-xs block mt-1.5";
    span.dataset.galatKlien = input.name;
    span.textContent = pesan;
    if (input.type === "radio") { jangkar.appendChild(span); } else { jangkar.after(span); }
}

function kolomYangDicek(form) {
    return Array.from(form.elements).filter(function (el) {
        return el.name && !el.disabled && el.willValidate && el.type !== "hidden"
            // Kolom di bagian yang disembunyikan (mis. alamat saat memilih "ambil di toko") tidak dicek
            && !el.closest(".hidden, [hidden]");
    });
}

function validasiForm(form) {
    let pertama = null;
    const sudah = new Set();
    kolomYangDicek(form).forEach(function (el) {
        if (el.type === "radio" && sudah.has(el.name)) { return; }
        sudah.add(el.name);
        const pesan = pesanValidasi(el);
        tampilkanPesanKlien(el, pesan);
        if (pesan && !pertama) { pertama = el; }
    });
    return pertama;
}

// Fase capture: berjalan sebelum listener submit lain (konfirmasi, kunci tombol kirim)
document.addEventListener("submit", function (event) {
    const form = event.target;
    if (event.submitter && event.submitter.formNoValidate) { return; }
    const salah = validasiForm(form);
    if (salah) {
        event.preventDefault();
        event.stopPropagation();
        salah.focus();
    }
}, true);

// Setelah pesan muncul, pesan diperbarui langsung saat pengguna memperbaiki isiannya
["input", "change"].forEach(function (jenis) {
    document.addEventListener(jenis, function (event) {
        const el = event.target;
        if (!el.form || !el.name) { return; }
        const ada = el.form.querySelector('[data-galat-klien="' + el.name + '"]');
        if (ada) { tampilkanPesanKlien(el, pesanValidasi(el)); }
        // Kolom konfirmasi ikut dicek ulang saat kata sandi aslinya diubah
        el.form.querySelectorAll('[data-sama-dengan="' + el.name + '"]').forEach(function (k) {
            if (el.form.querySelector('[data-galat-klien="' + k.name + '"]')) {
                tampilkanPesanKlien(k, pesanValidasi(k));
            }
        });
    });
});

// Konfirmasi sebelum submit form yang memiliki atribut data-confirm (mis. hapus produk).
document.addEventListener("submit", function (event) {
    const form = event.target;
    const message = form.getAttribute("data-confirm");
    if (message && !window.confirm(message)) {
        event.preventDefault();
        return;
    }
    // Form penting (buat pesanan, unggah bukti) dikunci setelah dikirim agar tidak terkirim dua kali.
    // Server tetap menolak pengiriman ganda; ini hanya mencegah klik ganda yang tidak disengaja.
    if (form.hasAttribute("data-kirim-sekali")) {
        setTimeout(function () {
            form.querySelectorAll('button[type="submit"], input[type="submit"]').forEach(function (b) {
                b.disabled = true;
            });
        }, 0);
    }
});

// Tombol - / + untuk mengubah jumlah barang (tetap di antara batas min & max input).
document.addEventListener("click", function (event) {
    const button = event.target.closest("[data-qty-step]");
    if (!button) {
        return;
    }
    const input = button.closest("[data-qty]").querySelector('input[type="number"]');
    const min = parseInt(input.min || "1", 10);
    const max = parseInt(input.max || "99", 10);
    const next = (parseInt(input.value, 10) || min) + parseInt(button.dataset.qtyStep, 10);
    input.value = Math.min(max, Math.max(min, next));
});

// Tombol mata untuk menampilkan / menyembunyikan isi kolom kata sandi.
document.addEventListener("click", function (event) {
    const button = event.target.closest("[data-toggle-password]");
    if (!button) {
        return;
    }
    const input = button.parentElement.querySelector("input");
    const show = input.type === "password";
    input.type = show ? "text" : "password";
    button.setAttribute("aria-label", show ? "Sembunyikan kata sandi" : "Tampilkan kata sandi");
    button.querySelector('[data-icon="show"]').classList.toggle("hidden", show);
    button.querySelector('[data-icon="hide"]').classList.toggle("hidden", !show);
});

// Konfirmasi untuk tombol tertentu di form yang punya beberapa tombol (mis. batalkan pesanan).
document.addEventListener("click", function (event) {
    const button = event.target.closest("[data-confirm-click]");
    if (button && !window.confirm(button.dataset.confirmClick)) {
        event.preventDefault();
    }
});

// Tombol salin (nomor pesanan / nomor rekening).
document.addEventListener("click", function (event) {
    const button = event.target.closest("[data-copy]");
    if (!button || !navigator.clipboard) {
        return;
    }
    navigator.clipboard.writeText(button.dataset.copy).then(function () {
        const label = button.querySelector("[data-copy-label]");
        if (label) {
            const awal = label.textContent;
            label.textContent = "Tersalin";
            setTimeout(function () { label.textContent = awal; }, 1500);
        }
    });
});

// Checkout: tampilkan form alamat / info toko dan ongkir sesuai metode pengiriman yang dipilih.
// Total di layar hanya informasi; harga final tetap dihitung ulang di server.
document.addEventListener("change", function (event) {
    if (event.target.name !== "metode_pengiriman") {
        return;
    }
    const metode = event.target.value;
    document.querySelectorAll("[data-show-for]").forEach(function (el) {
        el.classList.toggle("hidden", el.dataset.showFor !== metode);
    });
    document.querySelectorAll("[data-kurir][data-ambil]").forEach(function (el) {
        el.textContent = el.dataset[metode];
    });
});

// Carousel beranda: geser manual (jari / tombol panah / titik) dan putar otomatis tiap 3 detik.
// Berhenti hanya jika dijeda lewat tombol, saat pengguna keyboard sedang menekan Tab di dalam carousel,
// atau saat tab browser tidak terlihat. Klik panah/titik hanya mengulang hitungan 3 detik.
// Perpindahan slide dianimasikan sendiri (bukan scrollTo smooth) agar selalu terlihat bergeser,
// karena sebagian browser langsung melompat jika animasi sistem dimatikan.
const JEDA_CAROUSEL_MS = 3000;
const DURASI_GESER_MS = 600;
let pakaiKeyboard = false;  // true setelah tombol Tab ditekan, false lagi setelah klik/sentuh
document.addEventListener("keydown", function (e) { if (e.key === "Tab") { pakaiKeyboard = true; } });
document.addEventListener("pointerdown", function () { pakaiKeyboard = false; });
document.querySelectorAll("[data-carousel]").forEach(function (carousel) {
    const track = carousel.querySelector("[data-carousel-track]");
    if (!track) {
        return;
    }
    const dots = carousel.querySelectorAll("[data-carousel-dot]");
    const posisi = function () { return Math.round(track.scrollLeft / track.clientWidth); };
    let indeks = 0;       // slide tujuan (dipakai selama animasi, saat scrollLeft masih di tengah jalan)
    let animasi = null;   // id timer animasi yang sedang berjalan
    const hentikanAnimasi = function () {
        clearTimeout(animasi);
        animasi = null;
        track.style.scrollSnapType = "";
    };
    const ke = function (i) {
        const jumlah = track.children.length;
        indeks = (i + jumlah) % jumlah;
        const awal = track.scrollLeft;
        const jarak = indeks * track.clientWidth - awal;
        const mulaiPada = performance.now();
        clearTimeout(animasi);
        track.style.scrollSnapType = "none";  // snap dimatikan sementara agar tidak melawan animasi
        const langkah = function () {
            const p = Math.min((performance.now() - mulaiPada) / DURASI_GESER_MS, 1);
            const halus = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;  // ease-in-out
            track.scrollLeft = awal + jarak * halus;
            if (p < 1) {
                animasi = setTimeout(langkah, 16);  // +-60 langkah per detik
            } else {
                hentikanAnimasi();
            }
        };
        langkah();
    };

    const tombolJeda = carousel.querySelector("[data-carousel-jeda]");
    let dijeda = false;           // dijeda pengguna lewat tombol
    let difokus = false;          // sementara: fokus keyboard (Tab) ada di dalam carousel
    let timer = null;
    const mulai = function () {
        clearInterval(timer);
        timer = null;
        if (!dijeda && !difokus && track.children.length > 1) {
            timer = setInterval(function () { if (!document.hidden) { ke(indeks + 1); } }, JEDA_CAROUSEL_MS);
        }
    };
    const tampilkanJeda = function () {
        if (!tombolJeda) { return; }
        tombolJeda.setAttribute("aria-label", dijeda ? "Putar otomatis" : "Jeda putar otomatis");
        tombolJeda.querySelector("[data-ikon-jeda]").classList.toggle("hidden", dijeda);
        tombolJeda.querySelector("[data-ikon-putar]").classList.toggle("hidden", !dijeda);
    };
    if (tombolJeda) {
        tombolJeda.addEventListener("click", function () { dijeda = !dijeda; tampilkanJeda(); mulai(); });
    }
    // Hanya fokus dari Tab yang menahan; klik mouse pada tombol tidak membuat carousel berhenti
    carousel.addEventListener("focusin", function () { difokus = pakaiKeyboard; mulai(); });
    carousel.addEventListener("focusout", function (e) {
        if (!carousel.contains(e.relatedTarget)) { difokus = false; mulai(); }
    });
    track.addEventListener("touchstart", function () {  // jari menyentuh: animasi berhenti, geser manual ambil alih
        hentikanAnimasi();
    }, { passive: true });
    track.addEventListener("touchend", mulai, { passive: true });  // setelah digeser jari, hitung ulang 3 detik

    const prev = carousel.querySelector("[data-carousel-prev]");
    const next = carousel.querySelector("[data-carousel-next]");
    if (prev) { prev.addEventListener("click", function () { ke(indeks - 1); mulai(); }); }
    if (next) { next.addEventListener("click", function () { ke(indeks + 1); mulai(); }); }
    dots.forEach(function (dot) {
        dot.addEventListener("click", function () { ke(parseInt(dot.dataset.carouselDot, 10)); mulai(); });
    });
    tampilkanJeda();
    mulai();
    track.addEventListener("scroll", function () {
        const aktif = posisi();
        if (animasi === null) { indeks = aktif; }  // ikut posisi setelah digeser jari
        dots.forEach(function (dot, i) {
            dot.querySelector("span").toggleAttribute("data-aktif", i === aktif);
        });
    }, { passive: true });
});

// Tab informasi produk (Deskripsi / Spesifikasi / Pengiriman). Tanpa JavaScript semua panel tampil
// berurutan; di sini daftar tab dimunculkan dan hanya panel aktif yang terlihat. Pola keyboard ARIA:
// panah kiri/kanan pindah tab, Home/End ke tab pertama/terakhir.
document.querySelectorAll("[data-tabs]").forEach(function (wadah) {
    const daftar = wadah.querySelector("[data-tablist]");
    const tabs = Array.from(daftar.querySelectorAll('[role="tab"]'));
    const panels = tabs.map(function (tab) { return document.getElementById(tab.getAttribute("aria-controls")); });
    const pilih = function (i, fokus) {
        tabs.forEach(function (tab, j) {
            tab.setAttribute("aria-selected", String(i === j));
            tab.tabIndex = i === j ? 0 : -1;
            panels[j].hidden = i !== j;
        });
        if (fokus) { tabs[i].focus(); }
    };
    daftar.classList.replace("hidden", "flex");
    panels.forEach(function (panel) {
        panel.classList.remove("mt-8");
        panel.querySelector("[data-tab-judul]").classList.add("sr-only");
    });
    tabs.forEach(function (tab, i) {
        tab.addEventListener("click", function () { pilih(i, false); });
        tab.addEventListener("keydown", function (e) {
            const tujuan = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
            if (tujuan === undefined) { return; }
            e.preventDefault();
            pilih((tujuan + tabs.length) % tabs.length, true);
        });
    });
    pilih(0, false);
});

// Dropdown Kategori di navbar desktop (hover & klik, tutup dengan Escape / klik luar)
document.querySelectorAll("[data-nav-dropdown-wrap]").forEach(function (wrap) {
    const btn = wrap.querySelector("[data-nav-dropdown]");
    const menu = wrap.querySelector("[data-nav-dropdown-menu]");
    if (!btn || !menu) {
        return;
    }
    const chevron = btn.querySelector("svg");
    let open = false;
    let pinned = false;

    const setOpen = function (state) {
        open = state;
        menu.classList.toggle("hidden", !state);
        btn.setAttribute("aria-expanded", String(state));
        if (chevron) {
            chevron.classList.toggle("rotate-180", state);
        }
    };

    wrap.addEventListener("mouseenter", function () {
        setOpen(true);
    });
    wrap.addEventListener("mouseleave", function () {
        if (!pinned) {
            setOpen(false);
        }
    });
    btn.addEventListener("click", function (e) {
        e.stopPropagation();
        if (pinned) {
            pinned = false;
            setOpen(false);
        } else {
            pinned = true;
            setOpen(true);
        }
    });
    menu.querySelectorAll("a").forEach(function (link) {
        link.addEventListener("click", function () {
            pinned = false;
            setOpen(false);
        });
    });
    document.addEventListener("click", function (e) {
        if (open && !wrap.contains(e.target)) {
            pinned = false;
            setOpen(false);
        }
    });
    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && open) {
            const restoreFocus = wrap.contains(document.activeElement);
            pinned = false;
            setOpen(false);
            if (restoreFocus) {
                btn.focus();
            }
        }
    });
});

// Menu navigasi seluler (mobile hamburger toggle)
(function () {
    const toggle = document.querySelector("[data-mobile-menu-toggle]");
    const panel = document.getElementById("navMobileMenu");
    if (!toggle || !panel) {
        return;
    }
    const iconOpen = toggle.querySelector('[data-menu-icon="open"]');
    const iconClose = toggle.querySelector('[data-menu-icon="close"]');

    const setMenu = function (show) {
        panel.classList.toggle("hidden", !show);
        toggle.setAttribute("aria-expanded", String(show));
        toggle.setAttribute("aria-label", show ? "Tutup menu navigasi" : "Buka menu navigasi");
        if (iconOpen) { iconOpen.classList.toggle("hidden", show); }
        if (iconClose) { iconClose.classList.toggle("hidden", !show); }
    };

    toggle.addEventListener("click", function () {
        setMenu(panel.classList.contains("hidden"));
    });
    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && !panel.classList.contains("hidden")) {
            setMenu(false);
            toggle.focus();
        }
    });
    panel.querySelectorAll("a").forEach(function (link) {
        link.addEventListener("click", function () {
            setMenu(false);
        });
    });
})();

// Kartu produk: auto-switch angle 0.5 detik saat hover & ganti varian warna interaktif
(function () {
    const AUTO_SWITCH_MS = 500;
    const preloaded = new Set();

    function preloadUrls(urls) {
        urls.forEach(function (url) {
            if (!url || preloaded.has(url)) {
                return;
            }
            preloaded.add(url);
            const img = new Image();
            img.src = url;
        });
    }

    function parseGallery(raw) {
        if (!raw) {
            return [];
        }
        try {
            const parsed = JSON.parse(raw);
            return Array.isArray(parsed) ? parsed : [];
        } catch (err) {
            return [];
        }
    }

    function renderDots(media, count, activeIdx) {
        let wrap = media.querySelector("[data-card-dots]");
        if (count <= 1) {
            if (wrap) {
                wrap.remove();
            }
            return;
        }
        if (!wrap) {
            wrap = document.createElement("div");
            wrap.className = "absolute bottom-2 inset-x-0 flex items-center justify-center gap-1 pointer-events-none z-10";
            wrap.setAttribute("data-card-dots", "");
            wrap.setAttribute("aria-hidden", "true");
            media.appendChild(wrap);
        }
        const existing = wrap.querySelectorAll("[data-card-dot]");
        if (existing.length !== count) {
            wrap.textContent = "";
            for (let i = 0; i < count; i += 1) {
                const dot = document.createElement("span");
                dot.setAttribute("data-card-dot", "");
                dot.className = "h-1.5 rounded-full transition-all duration-200 " +
                    (i === activeIdx ? "w-3.5 bg-dark" : "w-1.5 bg-slate-300");
                wrap.appendChild(dot);
            }
        } else {
            existing.forEach(function (dot, i) {
                const aktif = i === activeIdx;
                dot.classList.toggle("w-3.5", aktif);
                dot.classList.toggle("bg-dark", aktif);
                dot.classList.toggle("w-1.5", !aktif);
                dot.classList.toggle("bg-slate-300", !aktif);
            });
        }
    }

    function updateCardAngle(media, idx) {
        const items = parseGallery(media.dataset.cardGallery);
        if (!items.length) {
            return;
        }
        const nextIdx = ((idx % items.length) + items.length) % items.length;
        const item = items[nextIdx];
        const img = media.querySelector("[data-card-img]") || media.querySelector("img");
        const card = media.closest("[data-product-card]");
        const cardName = (card && card.dataset.productName) || "Produk";

        media.dataset.angleIdx = String(nextIdx);
        if (img && item && item.src) {
            img.src = item.src;
            img.alt = item.label ? cardName + " - " + item.label : cardName;
        }
        renderDots(media, items.length, nextIdx);
    }

    document.querySelectorAll("[data-card-media]").forEach(function (media) {
        let hoverTimer = null;

        function stopHover() {
            if (hoverTimer) {
                window.clearInterval(hoverTimer);
                hoverTimer = null;
            }
        }

        media.addEventListener("mouseenter", function () {
            const items = parseGallery(media.dataset.cardGallery);
            if (items.length <= 1) {
                return;
            }
            preloadUrls(items.map(function (it) { return it && it.src; }));
            stopHover();
            hoverTimer = window.setInterval(function () {
                if (document.hidden) {
                    return;
                }
                const current = parseInt(media.dataset.angleIdx || "0", 10) || 0;
                updateCardAngle(media, current + 1);
            }, AUTO_SWITCH_MS);
        });

        media.addEventListener("mouseleave", function () {
            stopHover();
            updateCardAngle(media, 0);
        });
    });

    document.querySelectorAll("[data-swatch-row]").forEach(function (row) {
        row.addEventListener("click", function (event) {
            const btn = event.target.closest("[data-card-swatch]");
            if (!btn) {
                return;
            }
            event.preventDefault();
            event.stopPropagation();

            row.querySelectorAll("[data-card-swatch]").forEach(function (s) {
                const aktif = s === btn;
                s.setAttribute("aria-pressed", String(aktif));
                s.classList.toggle("border-brand", aktif);
                s.classList.toggle("ring-2", aktif);
                s.classList.toggle("ring-brand", aktif);
                s.classList.toggle("ring-offset-1", aktif);
                s.classList.toggle("border-slate-300", !aktif);
                s.classList.toggle("hover:border-slate-500", !aktif);
            });

            const card = row.closest("[data-product-card]");
            if (!card) {
                return;
            }
            const media = card.querySelector("[data-card-media]");
            if (!media) {
                return;
            }

            const gallery = parseGallery(btn.dataset.gallery);
            if (gallery.length) {
                media.dataset.cardGallery = JSON.stringify(gallery);
                preloadUrls(gallery.map(function (it) { return it && it.src; }));
                const keepIdx = parseInt(media.dataset.angleIdx || "0", 10) || 0;
                updateCardAngle(media, Math.min(keepIdx, gallery.length - 1));
            } else if (btn.dataset.image) {
                const single = [{ src: btn.dataset.image, label: btn.dataset.colorName || "" }];
                media.dataset.cardGallery = JSON.stringify(single);
                preloadUrls([btn.dataset.image]);
                updateCardAngle(media, 0);
            }
        });
    });
})();

// Pencarian FAQ & simulasi form dukungan di halaman /bantuan
(function () {
    const faqInput = document.getElementById("faqSearchInput");
    if (faqInput) {
        const items = Array.from(document.querySelectorAll("[data-faq-item]"));
        const emptyEl = document.getElementById("faqEmptyState");
        faqInput.addEventListener("input", function () {
            const q = faqInput.value.toLowerCase().trim();
            let visible = 0;
            items.forEach(function (item) {
                const match = !q || item.textContent.toLowerCase().includes(q);
                item.classList.toggle("hidden", !match);
                if (match) {
                    visible += 1;
                }
            });
            if (emptyEl) {
                emptyEl.classList.toggle("hidden", visible > 0);
            }
        });
    }

    const demoForm = document.querySelector("[data-support-demo-form]");
    if (demoForm) {
        demoForm.addEventListener("submit", function (event) {
            event.preventDefault();
            const notice = demoForm.querySelector("[data-support-demo-notice]");
            if (notice) {
                notice.textContent = "Terima kasih! Ini adalah toko demo sehingga pesan tidak dikirim ke server.";
                notice.classList.remove("hidden");
            }
            demoForm.reset();
        });
    }
})();

// Auto-submit form unggah foto profil (tanpa inline onchange agar patuh CSP)
document.addEventListener("change", function (event) {
    const target = event.target;
    const formId = target && target.dataset ? target.dataset.autoSubmit : "";
    if (!formId) {
        return;
    }
    const form = document.getElementById(formId);
    if (form && target.files && target.files.length) {
        form.submit();
    }
});

// Search bar overlay pada navbar RKSWATCH (buka/tutup + Escape)
(function () {
    const toggle = document.getElementById("searchToggleBtn");
    const overlay = document.getElementById("searchOverlay");
    if (!toggle || !overlay) {
        return;
    }
    const input = overlay.querySelector('input[type="search"]');

    function setOpen(show) {
        overlay.classList.toggle("hidden", !show);
        toggle.setAttribute("aria-expanded", String(show));
        if (show && input) {
            input.focus();
        }
    }

    toggle.addEventListener("click", function () {
        setOpen(overlay.classList.contains("hidden"));
    });
    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && !overlay.classList.contains("hidden")) {
            setOpen(false);
            toggle.focus();
        }
    });
})();

// Auto-submit form saat dropdown Urutkan berubah (CSP-safe)
document.addEventListener("change", function (event) {
    const target = event.target;
    const formId = target && target.dataset ? target.dataset.autoSubmitForm : "";
    if (!formId) {
        return;
    }
    const form = document.getElementById(formId);
    if (form) {
        form.submit();
    }
});

// Simulasi form informasi/newsletter di footer RKSWATCH
document.querySelectorAll("[data-newsletter-demo-form]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
        event.preventDefault();
        const notice = form.parentElement.querySelector("[data-newsletter-demo-notice]");
        if (notice) {
            notice.textContent = "Terima kasih! Email Anda tercatat (simulasi toko demo).";
            notice.classList.remove("hidden");
        }
        form.reset();
    });
});

// Toggle Wishlist AJAX tanpa banner/toast: langsung ubah ikon outline <-> solid merah & badge navbar
(function () {
    function setHeartState(btn, isFav) {
        btn.setAttribute("aria-pressed", String(isFav));
        btn.classList.toggle("bg-red-50", isFav);
        btn.classList.toggle("border-red-200", isFav);
        btn.classList.toggle("text-red-500", isFav);
        btn.classList.toggle("hover:bg-red-100", isFav);
        btn.classList.toggle("bg-white/95", !isFav);
        btn.classList.toggle("border-slate-200", !isFav);
        btn.classList.toggle("text-ink", !isFav);
        btn.classList.toggle("hover:border-red-200", !isFav);
        btn.classList.toggle("hover:text-red-500", !isFav);
        const outline = btn.querySelector("[data-heart-outline]");
        const filled = btn.querySelector("[data-heart-filled]");
        if (outline) { outline.classList.toggle("hidden", isFav); }
        if (filled) { filled.classList.toggle("hidden", !isFav); }
    }

    function updateWishlistBadge(count) {
        document.querySelectorAll("[data-wishlist-count]").forEach(function (badge) {
            const num = parseInt(count, 10) || 0;
            badge.textContent = String(num);
            badge.classList.toggle("hidden", num <= 0);
        });
        const pageCount = document.querySelector("[data-favorit-page-count]");
        if (pageCount && typeof count === "number") {
            pageCount.textContent = count + " item";
        }
    }

    document.addEventListener("submit", function (event) {
        const form = event.target.closest("[data-wishlist-form]");
        if (!form) {
            return;
        }
        event.preventDefault();
        const produkId = form.dataset.produkId;
        const csrfInput = form.querySelector('input[name="csrf_token"]');
        const headers = { "X-Requested-With": "XMLHttpRequest" };
        if (csrfInput && csrfInput.value) {
            headers["X-CSRFToken"] = csrfInput.value;
        }
        fetch(form.action, {
            method: "POST",
            headers: headers,
            body: new FormData(form),
            credentials: "same-origin",
        })
            .then(function (res) {
                if (!res.ok) {
                    throw new Error("wishlist request failed");
                }
                return res.json();
            })
            .then(function (data) {
                if (!data || !data.success) {
                    return;
                }
                const isFav = Boolean(data.favorit);
                document.querySelectorAll('[data-wishlist-btn][data-produk-id="' + produkId + '"]').forEach(function (btn) {
                    setHeartState(btn, isFav);
                });
                updateWishlistBadge(data.count);
            })
            .catch(function () {
                form.submit();
            });
    });
})();

// Keranjang: sinkronisasi checkbox pilih semua & hitung ulang subtotal/total tampilan
(function () {
    const checkAll = document.querySelector("[data-cart-check-all]");
    const itemRows = Array.from(document.querySelectorAll("[data-cart-item-row]"));
    if (!itemRows.length) {
        return;
    }
    const formatRupiah = function (num) {
        return "Rp\u00a0" + Math.round(num).toLocaleString("id-ID");
    };
    const recalc = function () {
        let total = 0;
        let qtySum = 0;
        let checkedCount = 0;
        let enabledCount = 0;
        itemRows.forEach(function (row) {
            const cb = row.querySelector("[data-cart-check]");
            if (!cb || cb.disabled) {
                return;
            }
            enabledCount += 1;
            if (cb.checked) {
                checkedCount += 1;
                const price = parseFloat(row.dataset.unitPrice || "0") || 0;
                const qty = parseInt(row.dataset.qty || "0", 10) || 0;
                total += price * qty;
                qtySum += qty;
            }
        });
        if (checkAll) {
            checkAll.checked = enabledCount > 0 && checkedCount === enabledCount;
            checkAll.indeterminate = checkedCount > 0 && checkedCount < enabledCount;
        }
        document.querySelectorAll("[data-cart-selected-count], [data-cart-subtotal-count]").forEach(function (el) {
            el.textContent = String(qtySum);
        });
        document.querySelectorAll("[data-cart-total-display], [data-cart-subtotal-display]").forEach(function (el) {
            el.textContent = formatRupiah(total);
        });
    };

    if (checkAll) {
        checkAll.addEventListener("change", function () {
            itemRows.forEach(function (row) {
                const cb = row.querySelector("[data-cart-check]");
                if (cb && !cb.disabled) {
                    cb.checked = checkAll.checked;
                }
            });
            recalc();
        });
    }
    itemRows.forEach(function (row) {
        const cb = row.querySelector("[data-cart-check]");
        if (cb) {
            cb.addEventListener("change", recalc);
        }
    });
})();

// Konfirmasi pembayaran: tampilkan nama file bukti transfer yang dipilih
document.addEventListener("change", function (event) {
    const input = event.target.closest("[data-bukti-input]");
    if (!input) {
        return;
    }
    const label = input.closest("label");
    const preview = label && label.querySelector("[data-bukti-filename]");
    if (!preview) {
        return;
    }
    if (input.files && input.files.length) {
        preview.textContent = "File dipilih: " + input.files[0].name;
        preview.classList.remove("hidden");
    } else {
        preview.textContent = "";
        preview.classList.add("hidden");
    }
});

// Form ulasan: label rating interaktif & quick-tag pilihan cepat (CSP-safe)
document.querySelectorAll("[data-review-form]").forEach(function (form) {
    const labels = {
        "1": "1 / 5 Kurang Puas",
        "2": "2 / 5 Cukup",
        "3": "3 / 5 Lumayan",
        "4": "4 / 5 Puas",
        "5": "5 / 5 Sangat Puas",
    };
    const ratingEl = form.querySelector("[data-rating-label]");
    const textarea = form.querySelector('textarea[name="komentar"]');
    const syncRating = function () {
        const checked = form.querySelector('input[name="rating"]:checked');
        if (ratingEl) {
            ratingEl.textContent = checked ? (labels[checked.value] || (checked.value + " / 5")) : "Pilih bintang";
        }
    };
    form.addEventListener("change", function (event) {
        if (event.target.name === "rating") {
            syncRating();
        }
    });
    syncRating();

    form.querySelectorAll("[data-review-tag]").forEach(function (btn) {
        btn.addEventListener("click", function () {
            const active = btn.getAttribute("aria-pressed") === "true";
            btn.setAttribute("aria-pressed", String(!active));
            btn.classList.toggle("border-brand", !active);
            btn.classList.toggle("text-brand", !active);
            btn.classList.toggle("bg-brand-soft", !active);
            btn.classList.toggle("border-slate-200", active);
            btn.classList.toggle("text-slate-700", active);
            btn.classList.toggle("bg-white", active);
            if (!textarea) {
                return;
            }
            const tag = btn.dataset.reviewTag;
            const current = textarea.value.trim();
            if (!active) {
                if (!current.toLowerCase().includes(tag.toLowerCase())) {
                    textarea.value = current ? current + ", " + tag : tag;
                }
            } else {
                const parts = current.split(",").map(function (s) { return s.trim(); }).filter(function (s) {
                    return s && s.toLowerCase() !== tag.toLowerCase();
                });
                textarea.value = parts.join(", ");
            }
        });
    });
});
