// RKSWATCH Editorial Split-Circle Hero Carousel (external script for CSP compliance)
(function () {
    const heroCarousel = document.getElementById("heroCarousel");
    if (!heroCarousel) {
        return;
    }

    const pageBtns = Array.from(heroCarousel.querySelectorAll("[data-hero-slide]"));
    const archLayers = Array.from(heroCarousel.querySelectorAll(".hero-arch-layer"));
    const productSlides = Array.from(heroCarousel.querySelectorAll(".hero-product-slide"));
    const copySlides = Array.from(heroCarousel.querySelectorAll(".hero-copy-slide"));
    const scrollBtn = heroCarousel.querySelector("[data-hero-scroll]");
    if (!pageBtns.length) {
        return;
    }

    let activeSlide = 0;
    let heroTimer = null;
    let isHovered = false;
    let wheelLock = false;
    let wheelAccum = 0;
    let wheelResetTimer = null;
    const HERO_INTERVAL_MS = 5500;
    const HERO_HOVER_INTERVAL_MS = 1000;
    const WHEEL_COOLDOWN_MS = 650;
    const WHEEL_THRESHOLD = 28;

    function setHeroSlide(idx) {
        activeSlide = ((idx % pageBtns.length) + pageBtns.length) % pageBtns.length;
        const btn = pageBtns[activeSlide];

        heroCarousel.style.setProperty("--hero-accent", btn.dataset.accent || "#28C7D9");
        heroCarousel.style.setProperty("--arch-top", btn.dataset.archTop || "#E3ECF3");
        heroCarousel.style.setProperty("--arch-bottom", btn.dataset.archBottom || "#B9CBD9");
        heroCarousel.style.setProperty("--arch-edge", btn.dataset.archEdge || "#DCE6EF");

        pageBtns.forEach(function (b, i) {
            const isActive = i === activeSlide;
            b.classList.toggle("active", isActive);
            b.setAttribute("aria-pressed", String(isActive));
        });
        archLayers.forEach(function (layer, i) {
            layer.classList.toggle("active", i === activeSlide);
        });
        productSlides.forEach(function (s, i) {
            const isActive = i === activeSlide;
            s.classList.toggle("active", isActive);
            s.setAttribute("aria-hidden", String(!isActive));
            s.setAttribute("tabindex", isActive ? "0" : "-1");
        });
        copySlides.forEach(function (s, i) {
            const isActive = i === activeSlide;
            s.classList.toggle("active", isActive);
            s.setAttribute("aria-hidden", String(!isActive));
            s.querySelectorAll("a, button").forEach(function (el) {
                el.setAttribute("tabindex", isActive ? "0" : "-1");
            });
        });
    }

    function stopHeroAuto() {
        if (heroTimer) {
            window.clearInterval(heroTimer);
            heroTimer = null;
        }
    }

    function startHeroAuto() {
        stopHeroAuto();
        if (pageBtns.length <= 1) {
            return;
        }
        const delay = isHovered ? HERO_HOVER_INTERVAL_MS : HERO_INTERVAL_MS;
        heroTimer = window.setInterval(function () {
            if (!document.hidden) {
                setHeroSlide(activeSlide + 1);
            }
        }, delay);
    }

    function lockWheel() {
        wheelLock = true;
        window.setTimeout(function () {
            wheelLock = false;
        }, WHEEL_COOLDOWN_MS);
    }

    pageBtns.forEach(function (btn, i) {
        btn.addEventListener("click", function () {
            setHeroSlide(i);
            startHeroAuto();
        });
    });

    window.addEventListener("wheel", function (e) {
        if (window.innerWidth <= 900 || pageBtns.length <= 1) {
            return;
        }
        if (Math.abs(e.deltaY) < 1) {
            return;
        }

        const atTop = window.scrollY <= 80;
        const goingDown = e.deltaY > 0;
        const goingUp = e.deltaY < 0;
        const atStart = activeSlide === 0;
        const atEnd = activeSlide === pageBtns.length - 1;

        if (!atTop) {
            return;
        }

        if (wheelLock && ((goingDown && !atStart) || (goingUp && !atEnd))) {
            e.preventDefault();
            return;
        }

        if ((goingDown && !atEnd) || (goingUp && !atStart)) {
            e.preventDefault();
            if (wheelLock) {
                return;
            }
            if (window.scrollY > 0) {
                window.scrollTo({ top: 0, behavior: "instant" });
            }
            wheelAccum += e.deltaY;
            window.clearTimeout(wheelResetTimer);
            wheelResetTimer = window.setTimeout(function () {
                wheelAccum = 0;
            }, 200);
            if (Math.abs(wheelAccum) >= WHEEL_THRESHOLD) {
                wheelAccum = 0;
                lockWheel();
                setHeroSlide(goingDown ? activeSlide + 1 : activeSlide - 1);
                startHeroAuto();
            }
        }
    }, { passive: false });

    heroCarousel.addEventListener("mouseenter", function () {
        isHovered = true;
        startHeroAuto();
    });
    heroCarousel.addEventListener("mouseleave", function () {
        isHovered = false;
        startHeroAuto();
    });
    heroCarousel.addEventListener("keydown", function (e) {
        if (e.key === "ArrowDown" || e.key === "ArrowRight") {
            e.preventDefault();
            setHeroSlide(activeSlide + 1);
            startHeroAuto();
        } else if (e.key === "ArrowUp" || e.key === "ArrowLeft") {
            e.preventDefault();
            setHeroSlide(activeSlide - 1);
            startHeroAuto();
        }
    });

    if (scrollBtn) {
        scrollBtn.addEventListener("click", function () {
            if (activeSlide < pageBtns.length - 1) {
                setHeroSlide(activeSlide + 1);
                startHeroAuto();
            } else {
                const target = document.getElementById("kategori");
                if (target) {
                    target.scrollIntoView({ behavior: "smooth" });
                }
            }
        });
    }

    setHeroSlide(0);
    startHeroAuto();
})();
