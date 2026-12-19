const $ = id => document.getElementById(id);

let userId = localStorage.getItem("ai_user_id");

if (!userId) {
    userId = crypto.randomUUID();
    localStorage.setItem("ai_user_id", userId);
}

async function post(url, data) {

    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error || "İstek başarısız.");
    }

    return result;
}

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

        $(button.dataset.tab).classList.add("active");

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

        waiting.textContent = result.answer;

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
                item.title + "\n" +
                item.content + "\n" +
                item.url
            ).join("\n\n");

    } catch (error) {

        $("searchResults").textContent = error.message;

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

        if (url.startsWith("https://") || url.startsWith("http://")) {

            const img = document.createElement("img");

            img.src = url;
            img.alt = "Üretilen görsel";

            $("imageResult").appendChild(img);

        } else {

            $("imageResult").textContent = url;

        }

    } catch (error) {

        $("imageResult").textContent = error.message;

    }

});


// Sistem kontrolü

fetch("/api/health")
    .then(response => response.json())
    .then(data => {

        $("status").textContent =
            data.ok ? "Sistem çevrimiçi" : "Kontrol gerekli";

    })
    .catch(() => {

        $("status").textContent = "Bağlantı hatası";

    });
