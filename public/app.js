const $ = id => document.getElementById(id);

let userId = localStorage.getItem("ai_user_id");

if (!userId) {
    userId = crypto.randomUUID();
    localStorage.setItem("ai_user_id", userId);
}


// API isteği ve güvenli JSON kontrolü

async function post(url, data) {

    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "Accept": "application/json"
        },
        body: JSON.stringify(data)
    });

    const contentType = response.headers.get("content-type") || "";
    const text = await response.text();

    if (!contentType.includes("application/json")) {
        throw new Error(
            `Sunucu JSON yerine HTML/metin döndürdü. HTTP ${response.status}: ` +
            text.slice(0, 250)
        );
    }

    let result;

    try {
        result = JSON.parse(text);
    } catch {
        throw new Error("Sunucudan geçersiz JSON geldi.");
    }

    if (!response.ok) {
        throw new Error(result.error || `HTTP ${response.status}`);
    }

    return result;
}


// Mesaj ekleme

function addMessage(text, type) {

    const element = document.createElement("div");

    element.className = "message " + type;
    element.textContent = text;

    $("messages").appendChild(element);

    $("messages").scrollTop =
        $("messages").scrollHeight;

    return element;
}


// Sekmeler

document.querySelectorAll(".tab").forEach(button => {

    button.addEventListener("click", () => {

        document.querySelectorAll(".tab, .panel")
            .forEach(element => {
                element.classList.remove("active");
            });

        button.classList.add("active");

        const panel = $(button.dataset.tab);

        if (panel) {
            panel.classList.add("active");
        }

    });

});


// Sohbet

$("chatForm").addEventListener("submit", async event => {

    event.preventDefault();

    const message = $("message").value.trim();

    if (!message) return;

    $("message").value = "";

    addMessage(message, "user");

    const waiting = addMessage(
        "Cevap hazırlanıyor...",
        "bot"
    );

    try {

        const result = await post("/api/chat", {
            message: message,
            user_id: userId,
            search: $("forceSearch").checked
        });

        waiting.textContent =
            result.answer || "Boş cevap alındı.";

    } catch (error) {

        waiting.textContent = "Hata: " + error.message;

    }

});


// İnternet araştırması

$("searchForm").addEventListener("submit", async event => {

    event.preventDefault();

    $("searchResults").textContent = "Araştırılıyor...";

    try {

        const result = await post("/api/search", {
            query: $("query").value
        });

        $("searchResults").textContent =
            (result.answer || "") +
            "\n\n" +
            (result.results || []).map(item =>
                (item.title || "") + "\n" +
                (item.content || "") + "\n" +
                (item.url || "")
            ).join("\n\n");

    } catch (error) {

        $("searchResults").textContent =
            "Hata: " + error.message;

    }

});


// Görsel üretme

$("imageForm").addEventListener("submit", async event => {

    event.preventDefault();

    $("imageResult").textContent = "Görsel üretiliyor...";

    try {

        const result = await post("/api/image", {
            prompt: $("prompt").value
        });

        const url = result.result;

        $("imageResult").textContent = "";

        if (
            typeof url === "string" &&
            (url.startsWith("https://") ||
             url.startsWith("http://"))
        ) {

            const img = document.createElement("img");

            img.src = url;
            img.alt = "Üretilen görsel";

            $("imageResult").appendChild(img);

        } else {

            $("imageResult").textContent =
                url || "Görsel adresi alınamadı.";

        }

    } catch (error) {

        $("imageResult").textContent =
            "Hata: " + error.message;

    }

});


// Sistem kontrolü

async function checkHealth() {

    try {

        const response = await fetch("/api/health", {
            headers: {
                "Accept": "application/json"
            }
        });

        const contentType =
            response.headers.get("content-type") || "";

        if (!contentType.includes("application/json")) {
            throw new Error("API JSON yerine HTML döndürdü.");
        }

        const data = await response.json();

        $("status").textContent =
            data.ok ? "Sistem çevrimiçi" : "Kontrol gerekli";

    } catch (error) {

        $("status").textContent =
            "Bağlantı hatası: " + error.message;

    }

}

checkHealth();
