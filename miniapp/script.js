const tg = window.Telegram?.WebApp || null;

// Підлаштовуємо кольори сторінки під тему Telegram
function applyTelegramTheme() {
    if (tg?.themeParams) {
        const theme = tg.themeParams;

        document.documentElement.style.setProperty('--bg-color', theme.bg_color || '#1f1b2e');
        document.documentElement.style.setProperty('--text-color', theme.text_color || '#ffffff');
        document.documentElement.style.setProperty('--hint-color', theme.hint_color || '#aaa3bd');
        document.documentElement.style.setProperty('--link-color', theme.link_color || '#7c5cff');
        document.documentElement.style.setProperty('--button-color', theme.button_color || '#7c5cff');
        document.documentElement.style.setProperty('--button-text-color', theme.button_text_color || '#ffffff');
        document.documentElement.style.setProperty('--secondary-bg-color', theme.secondary_bg_color || '#2d2745');
        document.documentElement.style.setProperty('--card-bg', theme.secondary_bg_color || '#2d2745');
    }

    // Шапка та фон вікна Telegram — в колір сторінки
    if (tg?.setHeaderColor && tg.themeParams?.bg_color) {
        try {
            tg.setHeaderColor(tg.themeParams.bg_color);
            tg.setBackgroundColor(tg.themeParams.bg_color);
        } catch (e) { /* старі версії клієнта */ }
    }
}

if (tg) {
    tg.ready();
    tg.expand();
    applyTelegramTheme();
    tg.onEvent('themeChanged', applyTelegramTheme);
}

const QUEST_TASKS = [
    "🗺️ Знайди стару карту, яка веде до загубленого міста.",
    "🐉 Відшукай драконяче яйце у таємничій печері.",
    "🏰 Досліди покинутий замок і знайди скарб.",
    "🌲 Пройди крізь зачарований ліс та знайди магічне дерево.",
    "💎 Знайди кристал, який виконує одне бажання."
];

const INVENTORY_POOL = [
    "⚔️ Срібний меч",
    "🛡️ Магічний щит",
    "💎 Кристал сили",
    "🧪 Зілля здоров'я",
    "🗝️ Золотий ключ",
    "📜 Стародавній сувій"
];

// Варіанти настрою провідника
const MOOD_PHRASES = [
    "Сповнений енергії та готовий підкорювати гори!",
    "Задумливо дивлюся на зоряне небо...",
    "Трохи втомився біля багаття, але чекаю на похід.",
    "Сьогодні чудовий день для нових пригод!",
    "Відчуваю, що на нас чекає щось загадкове..."
];

// Лічильник дій та вибрані дані
let clickCount = 0;
let currentTask = "";
let currentInventory = [];
let currentDataType = "";

// Знаходимо елементи сторінки
const questButton = document.getElementById("quest-button");
const inventoryButton = document.getElementById("inventory-button");
const moodButton = document.getElementById("mood-button");

const questText = document.getElementById("quest-text");
const inventoryList = document.getElementById("inventory-list");
const moodText = document.getElementById("mood-text");

const questTimestamp = document.getElementById("quest-timestamp");
const inventoryTimestamp = document.getElementById("inventory-timestamp");
const moodTimestamp = document.getElementById("mood-timestamp");
const clickCountText = document.getElementById("click-count");
const questHint = document.getElementById("quest-hint");
const inventoryHint = document.getElementById("inventory-hint");

// Оновлюємо час картки та збільшуємо загальний лічильник
function registerAction(timestampElement) {
    const currentTime = new Date().toLocaleTimeString("uk-UA", {
        hour12: false
    });

    timestampElement.textContent = `Оновлено о ${currentTime}`;

    clickCount++;
    clickCountText.textContent = clickCount;
}

// Генеруємо нове завдання
questButton.addEventListener("click", function() {
    const randomIndex = Math.floor(Math.random() * QUEST_TASKS.length);

    currentTask = QUEST_TASKS[randomIndex];
    currentInventory = [];
    currentDataType = "quest";

    questText.textContent = currentTask;
    questHint.hidden = false;
    inventoryHint.hidden = true;

    if (tg) {
        tg.MainButton.setText("Надіслати завдання в чат 🚀");
        tg.MainButton.show();
    }

    registerAction(questTimestamp);
});

// Генеруємо вміст наплічника
inventoryButton.addEventListener("click", function() {
    const availableItems = [...INVENTORY_POOL];

    inventoryList.innerHTML = "";
    currentInventory = [];
    currentTask = "";
    currentDataType = "inventory";

    for (let i = 0; i < 3; i++) {
        const randomIndex = Math.floor(Math.random() * availableItems.length);
        const item = availableItems[randomIndex];

        currentInventory.push(item);

        const listItem = document.createElement("li");
        listItem.textContent = item;
        inventoryList.appendChild(listItem);

        availableItems.splice(randomIndex, 1);
    }

    questHint.hidden = true;
    inventoryHint.hidden = false;

    if (tg) {
        tg.MainButton.setText("Надіслати спорядження в чат 🎒");
        tg.MainButton.show();
    }

    registerAction(inventoryTimestamp);
});

// Надсилаємо вибрані дані в Telegram
if (tg) {
    tg.MainButton.onClick(function() {
        if (currentDataType === "quest" && currentTask) {
            tg.sendData(JSON.stringify({
                type: "quest",
                task: currentTask
            }));
        } else if (currentDataType === "inventory" && currentInventory.length > 0) {
            tg.sendData(JSON.stringify({
                type: "inventory",
                items: currentInventory
            }));
        }
    });
}

// Випадково обираємо настрій провідника
moodButton.addEventListener("click", function() {
    const randomIndex = Math.floor(Math.random() * MOOD_PHRASES.length);
    moodText.textContent = MOOD_PHRASES[randomIndex];

    registerAction(moodTimestamp);
});
