"use strict";

// ================================================
// ELEMENTS
// ================================================

const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const sendButton = document.getElementById("sendButton");
const messages = document.getElementById("messages");
const welcome = document.getElementById("welcome");

const searchToggle = document.getElementById("searchToggle");

const imageForm = document.getElementById("imageForm");
const imageInput = document.getElementById("imageInput");
const imageButton = document.getElementById("imageButton");
const imageStatus = document.getElementById("imageStatus");
const generatedImage = document.getElementById("generatedImage");

const systemStatus = document.getElementById("systemStatus");
const newChatButton = document.getElementById("newChat");
const menuButton = document.getElementById("menuButton");
const sidebar = document.querySelector(".sidebar");

// ================================================
// API HELPER
// ================================================

async function apiRequest(url, data) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    });

    let result;

    try {
        result = await response.json();
    } catch {
        throw new Error("Sunucudan geçersiz cevap geldi.");
    }

    if (!response.ok || !result.success) {
        throw new Error(
            result.error || "İstek başarısız oldu."
        );
    }

    return result;
}

// ================================================
// MESSAGE DISPLAY
// ================================================

function addMessage(role, content, sources = []) {
    const message = document.createElement("div");
    message.className = `message ${role}`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = role === "user" ? "S" : "AI";

    const body = document.createElement("div");
    body.className = "message-body";

    const name = document.createElement("div");
    name.className = "message-name";
    name.textContent = role === "user" ? "Sen" : "AI";

    const text = document.createElement("div");
    text.textContent = content;

    body.appendChild(name);
    body.appendChild(text);

    if (sources.length > 0) {
        const sourceBox = document.createElement("div");
        sourceBox.className = "sources";

        const title = document.createElement("strong");
        title.textContent = "Kaynaklar";
        sourceBox.appendChild(title);

        sources.forEach(source => {
            if (!source.url) return;

            try {
                const url = new URL(source.url);

                if (!["http:", "https:"].includes(url.protocol)) {
                    return;
                }

                const link = document.createElement("a");
                link.href = url.href;
                link.target = "_blank";
                link.rel = "noopener noreferrer";
                link.textContent = source.title || url.hostname;

                sourceBox.appendChild(link);
            } catch {
                // Geçersiz kaynak adresini gösterme.
            }
        });

        if (sourceBox.children.length > 1) {
            body.appendChild(sourceBox);
        }
    }

    message.appendChild(avatar);
    message.appendChild(body);

    messages.appendChild(message);

    welcome.style.display = "none";

    window.scrollTo({
        top: document.body.scrollHeight,
        behavior: "smooth"
    });

    return message;
}

// ================================================
// CHAT
// ================================================

chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message) return;

    addMessage("user", message);

    messageInput.value = "";
    sendButton.disabled = true;

    const loadingMessage = addMessage(
        "assistant",
        "AI cevap hazırlıyor..."
    );

    try {
        const result = await apiRequest("/api/chat", {
            message: message,
            search: searchToggle.checked
        });

        const body = loadingMessage.querySelector(".message-body");

        body.replaceChildren();

        const name = document.createElement("div");
        name.className = "message-name";
        name.textContent = "AI";

        const answer = document.createElement("div");
        answer.textContent = result.answer || "Cevap oluşturulamadı.";

        body.appendChild(name);
        body.appendChild(answer);

        if (result.sources && result.sources.length) {
            const sourceBox = document.createElement("div");
            sourceBox.className = "sources";

            const title = document.createElement("strong");
            title.textContent = "Kaynaklar";
            sourceBox.appendChild(title);

            result.sources.forEach(source => {
                try {
                    const url = new URL(source.url);

                    if (!["http:", "https:"].includes(url.protocol)) {
                        return;
                    }

                    const link = document.createElement("a");
                    link.href = url.href;
                    link.target = "_blank";
                    link.rel = "noopener noreferrer";
                    link.textContent = source.title || url.hostname;

                    sourceBox.appendChild(link);
                } catch {
                    // Geçersiz URL.
                }
            });

            if (sourceBox.children.length > 1) {
                body.appendChild(sourceBox);
            }
        }

    } catch (error) {
        loadingMessage.classList.add("error");

        const body = loadingMessage.querySelector(".message-body");
        body.textContent = "AI: " + error.message;
    } finally {
        sendButton.disabled = false;
        messageInput.focus();
    }
});

// ================================================
// ENTER TO SEND
// ================================================

messageInput.addEventListener("keydown", (event) => {
    if (
        event.key === "Enter" &&
        !event.shiftKey &&
        !event.isComposing
    ) {
        event.preventDefault();
        chatForm.requestSubmit();
    }
});

// ================================================
// SUGGESTIONS
// ================================================

document.querySelectorAll(".suggestion").forEach(button => {
    button.addEventListener("click", () => {
        messageInput.value = button.dataset.prompt || "";
        chatForm.requestSubmit();
    });
});

// ================================================
// NEW CHAT
// ================================================

newChatButton.addEventListener("click", () => {
    messages.replaceChildren();

    welcome.style.display = "block";
    messageInput.value = "";

    showPanel("chatPanel");
});

// ================================================
// PANEL NAVIGATION
// ================================================

function showPanel(panelId) {
    document.querySelectorAll(".panel").forEach(panel => {
        panel.classList.toggle("active", panel.id === panelId);
    });

    document.querySelectorAll(".nav-item").forEach(button => {
        button.classList.toggle(
            "active",
            button.dataset.panel === panelId
        );
    });

    sidebar.classList.remove("open");
}

document.querySelectorAll(".nav-item").forEach(button => {
    button.addEventListener("click", () => {
        showPanel(button.dataset.panel);
    });
});

// ================================================
// MOBILE MENU
// ================================================

menuButton.addEventListener("click", () => {
    sidebar.classList.toggle("open");
});

// ================================================
// IMAGE GENERATION
// ================================================

imageForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const prompt = imageInput.value.trim();

    if (!prompt) return;

    imageButton.disabled = true;
    imageStatus.textContent = "Görsel hazırlanıyor...";
    generatedImage.style.display = "none";

    try {
        const result = await apiRequest("/api/image", {
            prompt: prompt
        });

        if (!result.image_url) {
            throw new Error("Görsel adresi alınamadı.");
        }

        generatedImage.onload = () => {
            generatedImage.style.display = "block";
            imageStatus.textContent = "Görsel oluşturuldu!";
        };

        generatedImage.onerror = () => {
            imageStatus.textContent =
                "Görsel yüklenemedi. Sunucu dosyasını kontrol et.";

            generatedImage.style.display = "none";
        };

        generatedImage.src = result.image_url;

    } catch (error) {
        imageStatus.textContent = error.message;
    } finally {
        imageButton.disabled = false;
    }
});

// ================================================
// SERVER STATUS
// ================================================

async function checkServer() {
    try {
        const response = await fetch("/api/health");
        const result = await response.json();

        if (response.ok && result.success) {
            systemStatus.textContent = "Çevrimiçi";
        } else {
            systemStatus.textContent = "Hata";
        }
    } catch {
        systemStatus.textContent = "Bağlantı yok";
    }
}

checkServer();
