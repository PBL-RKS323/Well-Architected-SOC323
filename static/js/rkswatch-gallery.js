(function () {
    const root = document.querySelector("[data-gallery-root]");
    if (!root) {
        return;
    }
    const mainImg = root.querySelector("#pdpMainImage");
    const thumbs = Array.from(root.querySelectorAll("[data-gallery-thumb]"));
    const prevBtn = root.querySelector("[data-gallery-prev]");
    const nextBtn = root.querySelector("[data-gallery-next]");
    const counter = root.querySelector("[data-gallery-counter]");
    if (!mainImg || thumbs.length < 2) {
        return;
    }

    let current = 0;

    function show(index) {
        current = (index + thumbs.length) % thumbs.length;
        const target = thumbs[current];
        const src = target.dataset.src;
        if (src) {
            mainImg.src = src;
        }
        thumbs.forEach(function (btn, i) {
            const active = i === current;
            btn.classList.toggle("border-brand", active);
            btn.classList.toggle("ring-2", active);
            btn.classList.toggle("ring-brand/15", active);
            btn.classList.toggle("border-slate-200", !active);
        });
        if (counter) {
            counter.textContent = (current + 1) + " / " + thumbs.length;
        }
    }

    thumbs.forEach(function (btn, i) {
        btn.addEventListener("click", function () {
            show(i);
        });
    });
    if (prevBtn) {
        prevBtn.addEventListener("click", function () {
            show(current - 1);
        });
    }
    if (nextBtn) {
        nextBtn.addEventListener("click", function () {
            show(current + 1);
        });
    }
})();
